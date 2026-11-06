"""Cuentas de la semana, sin base de datos."""

from datetime import date

from splent_io.splent_feature_week_planner.semana import (
    dias_de_la_semana,
    en_rango,
    leer_mes,
    lunes_de,
    mes_vecino,
    numero_semana,
    rango_semana,
    semanas_del_mes,
    titulo_semana,
)


def test_el_lunes_de_cualquier_dia():
    assert lunes_de(date(2026, 10, 19)) == date(2026, 10, 19)  # ya es lunes
    assert lunes_de(date(2026, 10, 25)) == date(2026, 10, 19)  # domingo
    assert lunes_de(date(2027, 1, 1)) == date(2026, 12, 28)  # cambia de año


def test_los_siete_dias():
    dias = dias_de_la_semana(date(2026, 10, 26))
    assert len(dias) == 7 and dias[0] == date(2026, 10, 26) and dias[-1] == date(2026, 11, 1)


def test_titulo_con_uno_o_dos_meses():
    assert titulo_semana(date(2026, 10, 19)) == ("Octubre", "2026")
    assert titulo_semana(date(2026, 10, 26)) == ("Octubre – Noviembre", "2026")
    assert titulo_semana(date(2026, 12, 28)) == ("Diciembre – Enero", "2026 – 2027")


def test_rango_de_anios():
    assert en_rango(date(2026, 1, 1)) and not en_rango(date(1899, 12, 31)) and not en_rango(date(2201, 1, 1))


def test_numero_de_semana_y_rango():
    assert numero_semana(date(2026, 11, 2)) == 45
    assert numero_semana(date(2026, 12, 28)) == 53  # 2026 tiene 53 semanas
    assert numero_semana(date(2027, 1, 4)) == 1
    assert rango_semana(date(2026, 11, 2)) == "2–8 de noviembre"
    assert rango_semana(date(2026, 10, 26)) == "26 oct – 1 nov"
    assert rango_semana(date(2026, 12, 28)) == "28 dic – 3 ene"


def test_semanas_del_mes_empiezan_en_lunes():
    semanas = semanas_del_mes(2026, 11)
    assert semanas[0][0] == date(2026, 10, 26) and semanas[-1][-1] == date(2026, 12, 6)
    assert all(s[0].weekday() == 0 and len(s) == 7 for s in semanas)


def test_leer_mes_y_mes_vecino():
    assert leer_mes("2026-12") == (2026, 12)
    assert all(leer_mes(t) is None for t in ("", None, "x", "2026", "2026-13", "1800-01", "1-2-3"))
    assert mes_vecino(2026, 12, 1) == (2027, 1) and mes_vecino(2026, 1, -1) == (2025, 12)
    assert mes_vecino(1900, 1, -1) is None and mes_vecino(2200, 12, 1) is None
