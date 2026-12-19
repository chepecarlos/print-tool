from printtool.printtool import formatearGramos, formatearHoras, nombreLegible, tiempoDesdeNombre, alturaDesdeNombre


def test_formatear_horas():
    assert formatearHoras(0.5) == "0 h 30 m"
    assert formatearHoras(23.99) == "23 h 59 m"
    assert formatearHoras(24) == "1 d 0 h 0 m"
    assert formatearHoras(176.1) == "7 d 8 h 6 m"


def test_formatear_gramos():
    assert formatearGramos(999.5) == "999.50 g"
    assert formatearGramos(1000) == "1.00 kg"
    assert formatearGramos(5880.29) == "5.88 kg"


def test_nombre_legible():
    assert nombreLegible("Link_Cabeza_2pc_PLA_8h41m") == "Link Cabeza"
    assert nombreLegible("Link_Espada_2pc_PLA_46m31s") == "Link Espada"
    assert nombreLegible("Cubone_Skull_0.4n_0.2mm_PLA_MK4S_11h45m") == "Cubone Skull"
    assert nombreLegible("mm3-core-one-holder_0.4n_0.2mm_PETG_COREONEMMU3_2h53m") == "mm3 core one holder"
    assert nombreLegible("snm_hanger_ver_0.4n_0.2mm_5pc_MK4SMMU3_10h53m") == "snm hanger ver"
    assert nombreLegible("Comango") == "Comango"
    assert nombreLegible("10mm_0.4n_0.2mm_PLA_MK4SMMU3_13m") == "10mm 0.4n 0.2mm PLA MK4SMMU3 13m"
    assert nombreLegible("Llavero_mini_PLA_1h") == "Llavero mini"
    assert nombreLegible("Link_Cabeza_7cm_2pc_PLA") == "Link Cabeza"


def test_tiempo_desde_nombre():
    assert tiempoDesdeNombre("Link_Cabeza_0.4n_0.2mm_2pc_PLA_8h41m") == 8 + 41 / 60  # no toma el 2m de 0.2mm
    assert tiempoDesdeNombre("Link_Espada_2pc_PLA_46m31s") == 46 / 60
    assert tiempoDesdeNombre("Llavero_mini_PLA_1h") == 1
    assert tiempoDesdeNombre("10mm_0.4n_0.2mm_PLA") == 0


def test_altura_desde_nombre():
    assert alturaDesdeNombre("Link_Cabeza_7cm_0.2mm_2pc_PLA_8h41m") == 7
    assert alturaDesdeNombre("Vaso-12.5cm-PETG") == 12.5
    assert alturaDesdeNombre("Link_0.4n_0.2mm_PLA") == 0
    assert alturaDesdeNombre("Atom7cmx_PLA") == 0  # solo como etiqueta suelta
