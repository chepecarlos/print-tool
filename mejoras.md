# Mejoras (auditoría de sobre-ingeniería)

Ordenadas por tamaño del recorte. Estimado: -6.600 líneas (~700 de código, ~5.900 de docs generadas), -4 dependencias y el paquete apt `python3-tk`.

- [ ] **Docs generadas en git** — `docs/` es salida de pdoc (~5.900 líneas). Regenerar con `make docs` y añadir `docs/` a `.gitignore` (salvo que GitHub Pages lo sirva desde ahí).
- [ ] **TokenSearchSelect** — componente propio (py + js + css) más `_opcion_filamento`, `_tokens_busqueda` y `_alias_busqueda_material` (búsqueda por typos "ptge", "tup"). Reemplazar por `ui.select(opciones, with_input=True)` usando `_texto_filamento()` como etiqueta (ya contiene id, nombre, material y marca). `utilidades/token_search_select.*`, `paginaPurga.py:204-272`
- [ ] **miOctoprint: rutas adivinadas** — borrar `_valor_path`, `_filamento_desde_item`, `_extraer_lista_filamentos`, `_extraer_slots`, las 12 rutas candidatas y la config `endpoint_filamentos`/`filamentos_path`/`slots_path`. Dejar solo `_extraer_desde_settings_spoolman` (el flujo validado con `plugins.Spoolman.selectedSpoolIds`). Enviar solo `X-Api-Key`, no también `Bearer`. `utilidades/miOctoprint.py:31-114,273-378`
- [ ] **Selector de carpeta con tkinter** — usar el diálogo nativo de pywebview: `await app.native.main_window.create_file_dialog(webview.FOLDER_DIALOG)`. Elimina `extrasGui.py` y el paquete apt `python3-tk`. `printtool.py` (`buscarFolder`)
- [ ] **miSpoolman: `_extraer_campo_extra`** — revisa `extra`, `custom_fields`, `field_values` (dict y lista) y un fallback, más los alias `purga`/`pruga`. Spoolman v1 solo usa `extra`: `_extraer_valor_custom(item.get("extra", {}).get(campo))`. `utilidades/miSpoolman.py:39-85`
- [ ] **`_normalizar_maquinas`** — adivina 6 nombres de clave para el token (incluida la errata `'token"'`) y recorre las claves. Fijar el esquema `{id, nombre, url, token}` y corregir `impresoras.md` una vez. `paginaPurga.py:95-149`
- [ ] **Migración legacy** — `info.md`/`extras.md` en la raíz (`configurarData`, `esProyecto`) y el separador "." en `_parsear_pruga_compacto`. Migrar una vez (script o `mv`) y borrar el código.
- [ ] **Código muerto** — `validar_numero`, `seleccionarFilamento`, el bloque comentado de `filamentosDisponibles`, `_linea_slot`, `self.multiMaterial` (se asigna, nunca se lee), `dataGcode.materialPorPieza/tiempoPorPieza/tipo/color` y las columnas `tipo`/`color` de la tabla (siempre vacías).
- [ ] **Validadores duplicados** — 4 `validar_*` casi idénticos más `_validar_numero_no_negativo_opcional` (copia de `validar_numero_opcional_no_negativo`). Unificar en `validar(value, requerido=True, entero=False)`. `printtool.py`, `paginaPurga.py:430`
- [ ] **`TokenSearchSelect.__init__`** — solo reenvía argumentos a `Select` (27 líneas). Si se conserva el componente, borrar el `__init__`. `token_search_select.py:14-39`
- [ ] **Stdlib en `cargarDataGcode`/`calcularDataArchivos`** — `os.path.splitext(archivo)` en lugar del bucle `for subfijo in sufijoArchivo`; `open(..., errors="ignore")` en lugar de `codecs.open`.
- [ ] **Hex duplicado** — `_normalizar_color_hex` (miSpoolman) duplica `_normalizar_hex` (miOctoprint). Dejar uno.
- [ ] **Guardado en páginas** — en `paginaConfig.py`, juntar los dos dicts y el wrapper `_salvar` en un dict con un solo `for`. En `paginaActualizar.py`, usar `x or ""` en lugar de `x if x is not None else ""`, y crear siempre `textoIdProducto` para quitar el `getattr`/`hasattr`.
- [ ] **Restos varios** — `show()` notifica "You chose None" (usar `on_click=dialog.open`). Los atributos `tabInfo`/`tabCosto`/`tabPrecio`/`tabData` pueden ser variables locales. La clase declara atributos que `__init__` vuelve a declarar.
- [ ] **Dependencias** — quitar `rich` (ya lo trae typer) e `importlib-resources` (usar `importlib.resources.files`, stdlib desde 3.9, en el submódulo). Dejar `pywebview` en una sola línea (`pywebview[gtk]`). `python-telegram-bot` y `paho-mqtt` solo hacen falta porque `MiLibrerias/__init__.py` hace `import *` de módulos que no se usan: quitarlos de ahí.

## Bugs vistos (fuera de la auditoría)

- [ ] `pyyaml` se usa pero no está en `requirements.txt`.
- [ ] `inventario.py:69`: el `:format` muestra el texto literal `{self.símboloMoneda}`.
- [ ] `paginaConfig.py:21`: al `ui.notify` le falta la `f` del f-string.
- [ ] mejorar que instalar submodulos

## Datos para CapaTaz 3D (propuesta, 2026-12-19)

[CapaTaz 3D](https://github.com/chepecarlos/capataz-3d) lee los `.printtool/info.md` del catálogo (NAS, `4.Venta`)
para saber qué producto vendible es cada G-code: el `.printtool` más cercano hacia arriba es el producto (cada tamaño
aparte). Hoy usa `nombre`, `propiedad`, `id_producto_dolibarr`, `sku`, `tipo`, `cantidad` y `precio_venta`.
Con esto sabe *qué archivo cabe en qué máquina*; para saber *qué conviene imprimir ahora* le faltaría:

- [ ] **Receta del producto** (lo más importante): qué partes lleva una unidad y cuántas de cada una, para sugerir
      la parte que falta y no archivos sueltos.
      ```yaml
      partes:
        - archivo: PokebolaAlcansilla_Base_*      # patrón del nombre del G-code
          por_unidad: 1
          piezas_por_impresion: 1
        - archivo: PokebolaAlcansilla_Cinturon_*
          por_unidad: 1
          piezas_por_impresion: 4
      ```
- [ ] **Archivo vigente / activo**: `vigente: <archivo>` o `activo: false` (descontinuado), para no sugerir pruebas
      ni versiones viejas (ej. los Batman de 12 min y 31 min junto al de 6h11m).
- [ ] **Colores por posición de la MMU, por archivo**: print-tool ya los lee del G-code; guardarlos permite comparar
      con lo cargado (OctoPrint/Spoolman) antes de sugerir.
- [ ] **Modelo común a los tamaños**: `modelo: pokebola-alcancia` en los proyectos de 10, 15 y 19 cm, para preguntar
      por el modelo en cualquier tamaño.
- [ ] **Temporada / evento**: `temporada: navidad`, `evento: ...`, para priorizar según la fecha y Notion.
- [ ] **Ordenar lo que ya hay**: una sola clave `id_producto_dolibarr` (4 proyectos usan `idProductoDolibarr`), un
      `version: 1` del formato de `info.md`, y no duplicar proyectos (Batman estilo crochet sale dos veces con el id 26).

No guardar en print-tool (cada dato en su fuente): stock y stock mínimo → Dolibarr; filamento → Spoolman; lo que
de verdad se imprimió y cuánto tardó → historial de FDM Monster.

**¿CapaTaz llamando a print-tool?** CapaTaz monta el NAS en solo lectura a propósito. Para leer/calcular (costo de un
G-code, `printtool productos listar` en JSON) sí podría llamarlo; para *escribir* `info.md` mejor que siga siendo
print-tool (o un MCP propio de print-tool con confirmación), no CapaTaz.

**Desarrollo en la Raspberry Pi (sin pantalla):** `python3 -m venv venv`, instalar `requirements.txt` sin la línea
`pywebview[gtk]` y luego `pip install -e . --no-deps`. La CLI, la interfaz web y las pruebas (`pytest`, 40 ✓)
funcionan; la ventana GTK necesitaría `sudo apt install libcairo2-dev libgirepository1.0-dev`.

## Hecho para CapaTaz (2026-12-19, ramas sin unir a master, falta probar la ventana en la PC)
Cada rama sale de la anterior: `feat/cli-sin-interfaz` → `feat/servidor-api` → `feat/versiones-por-maquina`.
- [x] **Sin interfaz** (`feat/cli-sin-interfaz`): `printtool proyecto info [-r]` (JSON, solo lectura),
      `printtool proyecto actualizar [-s]`; `productos listar` en solo lectura; acepta rutas relativas;
      `idProductoDolibarr` como alias.
- [x] **API** (`feat/servidor-api`): `printtool servidor [CATALOGO] --host 127.0.0.1 --puerto 8790` con
      `/api/salud`, `/api/proyectos?texto=&con_dolibarr=`, `/api/proyecto?ruta=&recalcular=`. No sale del catálogo.
      Con 87 `info.md` reales: 0.14 s, 0 errores.
- [x] **Versiones por carpeta** (`feat/versiones-por-maquina`): lo de una misma carpeta se suma (partes en máquinas
      distintas, ej. Charizard); cada subcarpeta es una versión y las versiones **nunca se suman**; el costo del
      producto es el de la versión más cara (costo, luego horas, luego gramos). `info.md` guarda `versiones` (con
      `maquinas`) y `version_costo`. Columnas Versión y Máquina en la tabla. Lee el modelo de `.bgcode` e ignora
      `compatible_printers_condition`.
- Pruebas: 57 ✓ (probado en la PC: CLI, API y ventana, 2026-12-25).

## Pendientes para CapaTaz
- [ ] Probar las tres ramas en la ventana (PC) y unirlas a master.
- [ ] `printtool proyecto unir [--simular]`: juntar los `.printtool` por subcarpeta de máquina (Pokebola 15cm y
      15cm/MK4S) en uno solo con versiones.
- [ ] Reordenar en el NAS los proyectos con versiones mezcladas en una carpeta (ej. TNT 12cm_nuevo: la tapadera de la
      U1 junto a la de la MK4S se suma) y revisar `Luffy/10cm/test` y el `.printtool` de `14.Displays`.
- [ ] Pestaña Fabricación: su total suma todos los G-code, también los de otras versiones.
- [ ] Importar `tkinter` solo al usarlo, para correr `printtool servidor` en un contenedor sin pantalla.
- [ ] Contenedor `dockers/printtool/` con el NAS en solo lectura y una copia de `costos.md`.
- [ ] Las ideas de la propuesta de arriba (receta, vigente, colores por slot, modelo común, temporada).
