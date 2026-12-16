from __future__ import annotations

from typing import TYPE_CHECKING

from nicegui import ui

if TYPE_CHECKING:
    from printtool.dataGcode import dataGcode
    from printtool.printtool import printtool


def filasFabricacion(archivos: list["dataGcode"]) -> list[dict]:
    """Una fila por archivo con el tiempo y colores de una impresión, más un total que cuenta las copias."""
    # import tardío: printtool.py importa este módulo
    from printtool.printtool import formatearGramos, formatearHoras, nombreLegible

    def colores(lista: list[tuple[str, float]]) -> list[dict]:
        return [{"color": c, "gramos": formatearGramos(g)} for c, g in sorted(lista, key=lambda x: -x[1])]

    filas = [
        {
            "archivo": a.nombre,
            "nombre": nombreLegible(a.nombre),
            "piezas": a.cantidad,
            "copias": a.copias,
            "colores": colores(a.colores),
            "material": formatearGramos(a.material),
            "tiempo": formatearHoras(a.tiempo),
        }
        for a in archivos
    ]
    if not filas:
        return filas

    # el total es imprimir cada archivo tantas veces como sus copias (2cc = dos veces)
    totalColores: dict[str, float] = {}
    for a in archivos:
        for c, g in a.colores:
            totalColores[c] = totalColores.get(c, 0) + g * a.copias
    filas.append(
        {
            "archivo": "",
            "nombre": "Total",
            "piezas": "",
            "copias": sum(a.copias for a in archivos),
            "colores": colores(list(totalColores.items())),
            "material": formatearGramos(sum(a.material * a.copias for a in archivos)),
            "tiempo": formatearHoras(sum(a.tiempo * a.copias for a in archivos)),
        }
    )
    return filas


def cargarPaginaFabricacion(tool: "printtool") -> None:
    """Construir la interfaz de la pestaña de fabricación: archivos a imprimir, colores y tiempos."""
    from printtool.printtool import SLOT_COLORES

    with ui.column().classes("w-full max-w-5xl mx-auto px-4 items-center"):
        with ui.button("Leer archivos", icon="refresh", on_click=tool.cargarCostos).classes("w-64"):
            ui.tooltip("Vuelve a leer los G-code del proyecto (igual que Calcular costos).")

        tool.tablaFabricacion = (
            ui.table(
                columns=[
                    {"name": "nombre", "label": "Archivo", "field": "nombre", "align": "left"},
                    {"name": "piezas", "label": "Piezas", "field": "piezas"},
                    {"name": "copias", "label": "Copias", "field": "copias"},
                    {"name": "colores", "label": "Colores", "field": "colores", "align": "left"},
                    {"name": "material", "label": "Filamento", "field": "material"},
                    {"name": "tiempo", "label": "Tiempo", "field": "tiempo"},
                ],
                rows=filasFabricacion(tool.archivosGcode),
                row_key="archivo",
                pagination=0,
            )
            .classes("w-full")
            .props('no-data-label="Presione Leer archivos para ver los G-code del proyecto"')
        )
        tool.tablaFabricacion.add_slot("body-cell-colores", SLOT_COLORES)
