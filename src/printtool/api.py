"""API JSON de solo lectura sobre un catálogo de proyectos (`printtool servidor`).

Para otras herramientas de la red local, como CapaTaz 3D. Nunca escribe en los proyectos: sirve sobre el NAS
montado en solo lectura. No tiene autenticación: publicar solo en localhost o en una red interna de Docker.
"""

from pathlib import Path

from fastapi import FastAPI, HTTPException, Query

from printtool.MiLibrerias import ObtenerArchivo
from printtool.printtool import printtool
from printtool.servicio import ProyectoInvalido, infoProyecto


def crearApp(catalogo: Path | str) -> FastAPI:
    raiz = Path(catalogo).resolve()
    app = FastAPI(title="PrintTool API", description="Proyectos de PrintTool en JSON, solo lectura.")

    def costos() -> dict:
        # se lee en cada consulta para que un cambio en costos.md se vea sin reiniciar
        return ObtenerArchivo(printtool.archivoConfig) or {}

    def dentroDelCatalogo(ruta: str) -> Path:
        carpeta = (raiz / ruta).resolve()
        if not carpeta.is_relative_to(raiz):
            raise HTTPException(400, "La ruta queda fuera del catálogo")
        return carpeta

    @app.get("/api/salud")
    def salud():
        return {"ok": raiz.is_dir(), "catalogo": str(raiz), "costos": bool(costos())}

    @app.get("/api/proyectos")
    def proyectos(
        texto: str = Query("", description="Palabras del nombre, propiedad, SKU o ruta"),
        con_dolibarr: bool = Query(False, description="Solo los que tienen id de Dolibarr"),
    ):
        """Todos los proyectos del catálogo con sus totales guardados y su costo (no relee los G-code)."""
        if not raiz.is_dir():
            raise HTTPException(503, f"No se puede leer el catálogo {raiz}: ¿está montado?")
        infoBase = costos()
        palabras = texto.lower().split()
        lista, errores = [], []
        for folder in printtool.buscarProyectos(str(raiz)):
            try:
                datos = infoProyecto(folder, raiz=str(raiz), infoBase=infoBase)
            except Exception as e:  # un info.md dañado no tumba la lista
                errores.append({"ruta": str(Path(folder).relative_to(raiz)), "error": str(e)})
                continue
            if con_dolibarr and not datos["id_producto_dolibarr"]:
                continue
            buscable = " ".join(str(datos[k] or "") for k in ("nombre", "propiedad", "sku", "ruta")).lower()
            if all(p in buscable for p in palabras):
                lista.append(datos)
        lista.sort(key=lambda d: d["ruta"])
        return {"total": len(lista), "proyectos": lista, "errores": errores}

    @app.get("/api/proyecto")
    def proyecto(
        ruta: str = Query(..., description="Carpeta del proyecto, relativa al catálogo"),
        recalcular: bool = Query(True, description="Leer los G-code (datos por archivo) en vez de los totales guardados"),
    ):
        """Un proyecto: información, costo y, con recalcular, los datos de cada G-code. Nunca escribe."""
        try:
            return infoProyecto(dentroDelCatalogo(ruta), recalcular, raiz=str(raiz), infoBase=costos())
        except ProyectoInvalido:
            raise HTTPException(404, f"{ruta} no es un proyecto de PrintTool")

    return app
