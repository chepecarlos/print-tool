"""Comandos de un proyecto PrintTool sin interfaz gráfica: ver su información y costo, o recalcularlo y guardarlo.

Pensados también para otras herramientas (ej. CapaTaz 3D): la salida es JSON y `info` nunca escribe nada,
así que sirve sobre carpetas de solo lectura como el catálogo en el NAS.
"""

import json
from pathlib import Path

import typer

from printtool.servicio import ProyectoInvalido, cargarProyecto, infoProyecto, resumen

HELP_SETTINGS = {"help_option_names": ["-h", "-help", "--help"]}

app = typer.Typer(no_args_is_help=True, context_settings=HELP_SETTINGS)


@app.command("info")
def info(
    ruta: Path = typer.Argument(Path.cwd(), help="Carpeta del proyecto."),
    recalcular: bool = typer.Option(
        False, "--recalcular", "-r", help="Leer los G-code de la carpeta en vez de usar los totales guardados."
    ),
) -> None:
    """🔎  Información y costo de un proyecto (JSON). Nunca escribe en la carpeta."""
    try:
        datos = infoProyecto(ruta, recalcular)
    except ProyectoInvalido as e:
        raise typer.BadParameter(str(e))
    print(json.dumps(datos, ensure_ascii=False, indent=2))


@app.command("actualizar")
def actualizar(
    ruta: Path = typer.Argument(Path.cwd(), help="Carpeta del proyecto."),
    simular: bool = typer.Option(False, "--simular", "-s", help="Calcular y mostrar sin guardar nada."),
) -> None:
    """🔄  Relee los G-code y guarda en info.md los gramos, horas y colores totales, como el botón de la app."""
    try:
        proyecto = cargarProyecto(ruta, soloLectura=simular)
        proyecto.calcularCostoUnidad(recalcularGcode=True)
    except ProyectoInvalido as e:
        raise typer.BadParameter(str(e))
    except PermissionError as e:
        raise typer.BadParameter(f"No se puede escribir en {e.filename}: carpeta de solo lectura (use --simular)")
    datos = resumen(proyecto, archivos=True)
    datos["guardado"] = not simular and bool(proyecto.archivosGcode)
    print(json.dumps(datos, ensure_ascii=False, indent=2))
