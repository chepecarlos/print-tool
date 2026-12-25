from dataclasses import dataclass, field


@dataclass
class dataGcode:
    "Información del archivo gcode"

    nombre: str = ""
    "nombre del archivo gcode"
    material: float = 0
    "Cantidad de material en gramos"
    tiempo: float = 0
    "Tiempo de impresión en horas"
    modelo: str = ""
    "Modelo de impresora para el que se laminó (printer_model del G-code); vacío si no lo trae"
    version: str = ""
    "Carpeta del G-code dentro del proyecto: cada carpeta es una versión"
    tipo: str = "pla"
    "Tipo de material"
    colores: list[tuple[str, float]] = field(default_factory=list)
    "Colores usados como (hex, gramos), solo los extrusores con material > 0"
    cantidad: int = 1
    "Cantidad de veces que se repiten las piezas en el modelo"
    copias: int = 1
    "Cantidad de copias a imprimir"
    altura: float = 0.0
    "Altura del modelo en cm, sacada del nombre (ej. 7cm); 0 si no viene"
    materialPorPieza: float = 0.0
    "Cantidad de material por pieza en gramos"
    tiempoPorPieza: float = 0.0
    "Tiempo de impresión por pieza en horas"
    costo: float = 0.0
    "Costo calculado de la impresión"
