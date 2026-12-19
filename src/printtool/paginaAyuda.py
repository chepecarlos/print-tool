from __future__ import annotations

from typing import Callable

from nicegui import ui

TEXTO_AYUDA = """
## Cómo funciona

1. **Elegir proyecto** (Menú › Cambiar proyecto): seleccione la carpeta del modelo.
   Se crea `.printtool/` con `info.md` (datos del modelo) y `extras.md` (costos extras).
2. **Agregar G-code**: guarde los `.gcode` / `.bgcode` laminados en esa carpeta.
   De cada archivo se leen los gramos, el tiempo de impresión y los colores.
3. **Pestañas**
   - **Info**: nombre, SKU y datos generales del modelo.
   - **Costos**: filamento, impresora, electricidad y extras (tornillos, pegamento, etc.).
   - **Precio**: precio de venta según el margen; se puede enviar a Dolibarr.
   - **Modelo**: archivos G-code encontrados y su fabricación.
4. **Configurar**: costos de la impresora, electricidad, moneda y URLs de Spoolman, Dolibarr y OctoPrint.
5. **Calculadora de purga MMU**: matriz de purga entre colores para impresoras multimaterial.

## Comodines en el nombre del archivo

Separe las partes del nombre con `_` o `-`. PrintTool reconoce estas etiquetas:

| Comodín | Significado | Ejemplo | Cuándo se usa |
|---|---|---|---|
| `{n}pc` | piezas por placa (*pieces*) | `2pc` | Siempre: divide gramos y tiempo entre las piezas |
| `{n}cc` | copias a fabricar | `3cc` | Siempre: multiplica el total |
| `{n}cm` | altura del modelo | `7cm`, `12.5cm` | Se guarda para usarla después |
| `{n}g` | gramos de filamento | `45g` | Solo si el G-code no trae los gramos |
| `{n}h{n}m` | tiempo de impresión | `8h41m`, `46m`, `1h` | Solo si el G-code no trae el tiempo |
| `0.4n`, `0.2mm`, `PLA`, `MK4SMMU3` | boquilla, capa, material, impresora | | Solo se quitan del nombre mostrado |

**Ejemplo:** `Link_Cabeza_7cm_0.4n_0.2mm_2pc_PLA_MK4SMMU3_8h41m.gcode`
se muestra como **Link Cabeza**, con 7 cm de altura, 2 piezas por placa y 8 h 41 m de impresión.
"""


def registraPaginaAyuda(add_interface: Callable[[bool, str], None], interface: bool) -> None:
    """Registrar la página /ayuda."""

    @ui.page("/ayuda")
    def pagina_ayuda():
        ui.markdown(TEXTO_AYUDA).classes("w-full max-w-3xl mx-auto")
        add_interface(interface, current_page="/ayuda")
