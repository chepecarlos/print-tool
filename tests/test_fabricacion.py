from printtool.dataGcode import dataGcode
from printtool.paginaFabricacion import filasFabricacion


def test_filas_fabricacion_total():
    a = dataGcode(nombre="Link_Cabeza_2pc_PLA_8h41m", material=50, tiempo=8.5, cantidad=2, colores=[("#fff", 30), ("#000", 20)])
    b = dataGcode(nombre="Link_Espada_2cc_PLA_1h", material=10, tiempo=1, copias=2, colores=[("#000", 10)])
    filas = filasFabricacion([a, b])
    assert filas[0]["nombre"] == "Link Cabeza" and filas[0]["tiempo"] == "8 h 30 m"
    total = filas[-1]
    assert total["tiempo"] == "10 h 30 m" and total["material"] == "70.00 g" and total["copias"] == 3
    assert {c["color"]: c["gramos"] for c in total["colores"]} == {"#fff": "30.00 g", "#000": "40.00 g"}
    assert filasFabricacion([]) == []
