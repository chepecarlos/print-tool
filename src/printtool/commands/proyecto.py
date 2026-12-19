"""Comandos de un proyecto PrintTool sin interfaz gráfica: ver su información y costo, o recalcularlo y guardarlo.

Pensados también para otras herramientas (ej. CapaTaz 3D): la salida es JSON y `info` nunca escribe nada,
así que sirve sobre carpetas de solo lectura como el catálogo en el NAS.
"""

import json
import os
from pathlib import Path

import typer

from printtool.printtool import printtool

HELP_SETTINGS = {"help_option_names": ["-h", "-help", "--help"]}

app = typer.Typer(no_args_is_help=True, context_settings=HELP_SETTINGS)

SUFIJOS = (".gcode", ".bgcode")


def _redondear(valor, decimales=2):
    return round(float(valor), decimales) if valor is not None else None


def _gcodeEnSubcarpetas(folder: str) -> list[str]:
    """G-code de las subcarpetas que no son otro proyecto (ej. una por máquina). No entran en el total."""
    encontrados = []
    for carpeta, subcarpetas, archivos in os.walk(folder):
        if carpeta != folder and printtool.esProyecto(carpeta):
            subcarpetas[:] = []
            continue
        subcarpetas[:] = [d for d in subcarpetas if not d.startswith((".", "@", "#"))]
        if carpeta == folder:
            continue
        encontrados += [os.path.relpath(os.path.join(carpeta, a), folder) for a in sorted(archivos) if a.endswith(SUFIJOS)]
    return encontrados


def _cargar(folder: Path, soloLectura: bool) -> printtool:
    # absoluta: MiLibrerias busca las rutas relativas dentro de ~/.config/printtool
    folder = folder.resolve()
    if not printtool.esProyecto(str(folder)):
        raise typer.BadParameter(f"{folder} no es un proyecto de PrintTool (falta .printtool/info.md)")
    proyecto = printtool()
    proyecto.soloLectura = soloLectura
    proyecto.folderProyecto = str(folder)
    proyecto.iniciarSistema()
    return proyecto


def _resumen(proyecto: printtool, archivos: bool) -> dict:
    datos = {
        "ruta": str(proyecto.folderProyecto),
        "nombre": proyecto.nombreModelo,
        "propiedad": proyecto.propiedadModelo or None,
        "sku": proyecto.skuModelo or None,
        "tipo": proyecto.tipoModelo,
        "id_producto_dolibarr": int(proyecto.idProductoDolibarr) or None,
        "inventario": proyecto.inventario,
        "total_gramos": _redondear(proyecto.totalGramos),
        "total_horas": _redondear(proyecto.totalHoras),
        "colores": proyecto.coloresTotales,
        "costo_unidad": _redondear(proyecto.costoUnidad),
        "costo_impresion": _redondear(proyecto.costoTotalImpresion),
        "costo_extras": _redondear(proyecto.costoExtras),
        "costo_ensamblado": _redondear(proyecto.costoEnsamblado),
        "precio_referencia": _redondear(proyecto.precioVentaReferencia),
        "precio_venta": _redondear(proyecto.precioVentaFinal),
        "ganancia_porcentaje": _redondear(getattr(proyecto, "porcentajeGananciaFinal", 0), 1),
    }
    if archivos:
        datos["archivos"] = [
            {
                "archivo": g.nombre,
                "gramos": _redondear(g.material),
                "horas": _redondear(g.tiempo, 3),
                "piezas": g.cantidad,
                "copias": g.copias,
                "costo_por_pieza": _redondear(g.costo),
                "colores": [{"color": c, "gramos": _redondear(gr)} for c, gr in g.colores],
            }
            for g in proyecto.archivosGcode
        ]
        datos["gcode_en_subcarpetas"] = _gcodeEnSubcarpetas(str(proyecto.folderProyecto))
    return datos


@app.command("info")
def info(
    ruta: Path = typer.Argument(Path.cwd(), help="Carpeta del proyecto."),
    recalcular: bool = typer.Option(
        False, "--recalcular", "-r", help="Leer los G-code de la carpeta en vez de usar los totales guardados."
    ),
) -> None:
    """🔎  Información y costo de un proyecto (JSON). Nunca escribe en la carpeta."""
    proyecto = _cargar(ruta, soloLectura=True)
    proyecto.calcularCostoUnidad(recalcular)
    print(json.dumps(_resumen(proyecto, recalcular), ensure_ascii=False, indent=2))


@app.command("actualizar")
def actualizar(
    ruta: Path = typer.Argument(Path.cwd(), help="Carpeta del proyecto."),
    simular: bool = typer.Option(False, "--simular", "-s", help="Calcular y mostrar sin guardar nada."),
) -> None:
    """🔄  Relee los G-code y guarda en info.md los gramos, horas y colores totales, como el botón de la app."""
    try:
        proyecto = _cargar(ruta, soloLectura=simular)
        proyecto.calcularCostoUnidad(recalcularGcode=True)
    except PermissionError as e:
        raise typer.BadParameter(f"No se puede escribir en {e.filename}: carpeta de solo lectura (use --simular)")
    datos = _resumen(proyecto, archivos=True)
    datos["guardado"] = not simular and bool(proyecto.archivosGcode)
    print(json.dumps(datos, ensure_ascii=False, indent=2))
