"""Información de proyectos sin interfaz, compartida por la CLI (`printtool proyecto`) y la API (`printtool servidor`).

Todo aquí lee en modo solo lectura salvo `cargarProyecto(..., soloLectura=False)`, que usa `proyecto actualizar`.
"""

import os
from pathlib import Path

from printtool.printtool import printtool

SUFIJOS = (".gcode", ".bgcode")


class ProyectoInvalido(ValueError):
    "La carpeta no existe, no es un proyecto o queda fuera del catálogo"


def _redondear(valor, decimales=2):
    return round(float(valor), decimales) if valor is not None else None


def gcodeEnSubcarpetas(folder: str) -> list[str]:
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


def cargarProyecto(folder: Path | str, soloLectura: bool = True, infoBase: dict | None = None) -> printtool:
    """Abre un proyecto. infoBase: costos.md ya leído, para no leerlo una vez por proyecto."""
    # absoluta: MiLibrerias busca las rutas relativas dentro de ~/.config/printtool
    folder = Path(folder).resolve()
    if not printtool.esProyecto(str(folder)):
        raise ProyectoInvalido(f"{folder} no es un proyecto de PrintTool (falta .printtool/info.md)")
    proyecto = printtool()
    proyecto.soloLectura = soloLectura
    proyecto.folderProyecto = str(folder)
    proyecto.iniciarSistema(infoBase)
    return proyecto


def resumen(proyecto: printtool, archivos: bool = False, raiz: str | None = None) -> dict:
    """Los datos de un proyecto ya calculado (calcularCostoUnidad). raiz: muestra la ruta relativa a ella."""
    ruta = str(proyecto.folderProyecto)
    datos = {
        "ruta": os.path.relpath(ruta, raiz) if raiz else ruta,
        "nombre": proyecto.nombreModelo,
        "propiedad": proyecto.propiedadModelo or None,
        "sku": proyecto.skuModelo or None,
        "tipo": proyecto.tipoModelo,
        "id_producto_dolibarr": int(proyecto.idProductoDolibarr) or None,
        "inventario": proyecto.inventario,
        "total_gramos": _redondear(proyecto.totalGramos),
        "total_horas": _redondear(proyecto.totalHoras),
        "colores": proyecto.coloresTotales,
        # alternativas por modelo de impresora; el total y el costo son los de version_costo (la más cara)
        "versiones": getattr(proyecto, "versiones", {}) or {},
        "version_costo": getattr(proyecto, "versionCosto", "") or None,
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
                "maquina": g.modelo or printtool.VERSION_SIN_MODELO,
                "gramos": _redondear(g.material),
                "horas": _redondear(g.tiempo, 3),
                "piezas": g.cantidad,
                "copias": g.copias,
                "costo_por_pieza": _redondear(g.costo),
                "colores": [{"color": c, "gramos": _redondear(gr)} for c, gr in g.colores],
            }
            for g in proyecto.archivosGcode
        ]
        datos["gcode_en_subcarpetas"] = gcodeEnSubcarpetas(ruta)
    return datos


def infoProyecto(folder: Path | str, recalcular: bool = False, raiz: str | None = None, infoBase=None) -> dict:
    """Información y costo de un proyecto, sin escribir nada."""
    proyecto = cargarProyecto(folder, soloLectura=True, infoBase=infoBase)
    proyecto.calcularCostoUnidad(recalcular)
    return resumen(proyecto, archivos=recalcular, raiz=raiz)
