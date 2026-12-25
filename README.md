# print-tool
Herramientas para ayudar con emprendimiento impresión 3d


# TODO

[ ] Calcular Precios 
    [ ] Cantidad de Filamento
    [ ] Ensamblaje
    [ ] Costos de Electricidad
    [ ] Recuperación de inversion
    [ ] Costos Extras
[ ] Llevar información de modelos
    [ ] Nombre
    [ ] Tipo
    [ ] Tamaño
    [ ] Link
[ ] Sincronizar con Notion
[ ] Llevar inventario de Modelos
[ ] Mostrar todos los productos en un DashBoard
[ ] Crear folder de proyecto
[ ] Inventario de filamento
    [ ] Cantidad
    [ ] Color
    [ ] Fabricante
    [ ] Precio
    [ ] Fecha de Compra
    [ ] tag_RFID
    [ ] Cantidad gramos

# Info

https://pywebview.flowrl.com/guide/installation.html

## Versiones por carpeta

Los G-code de **una misma carpeta se suman** (son las partes de una unidad), aunque se laminen para máquinas
distintas: ej. la cabeza en la Snapmaker U1 y la base en la COREONE. Cada **subcarpeta** (que no sea otro proyecto)
es otra **versión** del producto, ej. `u1/` con todo laminado para la U1. Las versiones son alternativas: **nunca se
suman entre sí**. El total y el costo del producto son los de la **versión más cara** (`version_costo`), e `info.md`
guarda los datos de cada una en `versiones`, con sus máquinas (`printer_model` del G-code). Los G-code de la carpeta
del proyecto forman la versión "carpeta principal".

## Uso sin interfaz (CLI)

Todo lo que calcula la app también se puede pedir desde la terminal, en JSON (sirve para scripts y para
otras herramientas como [CapaTaz 3D](https://github.com/chepecarlos/capataz-3d)):

```bash
printtool proyecto info [CARPETA] [-r]       # información y costo; -r relee los G-code. Nunca escribe
printtool proyecto actualizar [CARPETA] [-s] # relee los G-code y guarda totales en info.md; -s solo simula
printtool productos listar [CARPETA]         # todos los proyectos con id de Dolibarr (solo lectura)
```

### API para otras herramientas

```bash
printtool servidor [CATALOGO] [--host 127.0.0.1] [--puerto 8790]
```

API JSON de **solo lectura** (no escribe nunca en los proyectos), sin autenticación: publicarla solo en
localhost o en una red interna de Docker.

| Ruta | |
|---|---|
| `GET /api/salud` | Catálogo legible y si hay configuración de costos |
| `GET /api/proyectos?texto=&con_dolibarr=` | Todos los proyectos con sus totales guardados y su costo |
| `GET /api/proyecto?ruta=<relativa>&recalcular=` | Un proyecto; con `recalcular` (por defecto) los datos de cada G-code |

`info` y `listar` funcionan sobre carpetas de solo lectura (ej. el NAS montado así). Los costos usan la
configuración de `~/.config/printtool/costos.md`; sin ella salen en 0.

## Lectura de información en titulo del archivo

- Piezas: {n}pc     Cuantas piezas o repeticiones hay dentro del modelo
- Tiempo: {n}h{n}m  Tiempo de impresión
- Gramos: {n}g      Gramos que la impresión
- Copias: {n}cc     Cuantas veces hay que imprimir el archivo
- Color: -{color}-  
- Punta: {n}p

Ejemplo: modelo_32g_5pc_2h10m.gcode
- 32 Gramos
- 5 Piezas
- 2 Horas 10 Minutos

## Para Cura Ultimaker

https://marketplace.ultimaker.com/app/cura/plugins/rgomezjnr/GcodeFilenameFormatPlus

https://github.com/rgomezjnr/GcodeFilenameFormatPlus

---

## Calculadora de Purga MMU3 (`/purga`)

La página `/purga` calcula cuántos mm³ de filamento hay que purgar al cambiar de un color a otro en una impresora con sistema multi-material (MMU3 de Prusa).

### ¿Qué es la purga?

Cuando la MMU cambia de color, queda filamento del color anterior en el hotend. Para evitar contaminación hay que extruir material de "limpieza" antes de imprimir con el nuevo color. La cantidad necesaria depende de la combinación:

- Cambiar de **negro → blanco** requiere mucha purga (el negro mancha mucho).
- Cambiar de **blanco → negro** requiere muy poca (el negro cubre bien).

Esa cantidad se guarda en una **matriz 5×5**: fila = color origen, columna = color destino, valor = mm³ de purga.

---

### Integración con Spoolman

PrintTool guarda la matriz de purga directamente en cada filamento de Spoolman usando un **campo personalizado** llamado `pruga`.

#### Crear el campo en Spoolman (solo la primera vez)

1. Abrir Spoolman → **Settings → Custom Fields → Filament**
2. Crear un campo de tipo **Text** con la clave exacta: `pruga`
3. Guardar. PrintTool lo llenará automáticamente al guardar la configuración.

#### Formato del campo `pruga`

Cada filamento almacena **su propia fila** de la matriz en formato compacto:

```
{id_filamento_destino}-{mm3},{id_filamento_destino}-{mm3},...
```

Ejemplo: el filamento con ID 52 necesita 120 mm³ para limpiar hacia el filamento 138, 80 mm³ hacia el 58 y 150 mm³ hacia el 129:

```
138-120,58-80,129-150
```

> El número antes del guión es el **ID numérico del filamento en Spoolman** (visible en la URL al editar el filamento, o como `#N` en la interfaz). **No es el número de slot** (Color 1, Color 2…).

#### Cómo lo lee PrintTool

Al cargar la página `/purga` con los 5 slots asignados:

1. Lee el campo `pruga` de cada filamento desde `filament.extra.pruga`.
2. Cada filamento aporta **su fila** de la matriz: busca los IDs destino en los otros slots y coloca el mm³ en la celda `[origen][destino]`.
3. Si un filamento no tiene el campo `pruga` o no reconoce el ID destino, esa celda queda vacía.

#### Cómo lo escribe PrintTool

Al presionar **"Guardar en proyecto"** o **"Guardar global"**:

1. Lee los valores de la matriz desde la UI.
2. Para cada slot origen, extrae los valores hacia los otros 4 slots.
3. Serializa en el formato compacto y hace un `PATCH /api/v1/filament/{id}` a Spoolman con:

```json
{ "extra": { "pruga": "\"138-120,58-80,129-150\"" } }
```

> El valor viaja como **string JSON-serializado** (con comillas escapadas) porque Spoolman valida los campos `extra` como JSON individual.

#### Flujo completo de uso

```
1. Asignar filamentos a Color 1..5 (desde Spoolman o OctoPrint)
2. Llenar la matriz de purga (valores en mm³)
3. Guardar → PrintTool actualiza el campo `pruga` en cada filamento de Spoolman
4. La próxima vez que abras el proyecto, la matriz se recarga desde Spoolman automáticamente
```

#### Fuentes de filamentos soportadas

| Fuente                   | Descripción                                                                   |
| ------------------------ | ----------------------------------------------------------------------------- |
| **Spoolman**             | Consulta `/api/v1/spool` y lee filamentos con color, material y campo `pruga` |
| **OctoPrint + Spoolman** | Lee `selectedSpoolIds` de `/api/settings` y consulta cada bobina en Spoolman  |
| **Catálogo manual**      | Lista local de filamentos sin conexión a servicios externos                   |