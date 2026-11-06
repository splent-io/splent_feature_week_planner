"""Cuentas de la semana de la agenda: funciones puras sobre fechas."""

import calendar
from datetime import timedelta

DIAS = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
INICIALES = ["L", "M", "X", "J", "V", "S", "D"]
MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto",
         "Septiembre", "Octubre", "Noviembre", "Diciembre"]
# Años que se pueden mostrar (como en la vista de calendario)
ANIO_MIN, ANIO_MAX = 1900, 2200


def lunes_de(dia):
    return dia - timedelta(days=dia.weekday())


def dias_de_la_semana(lunes):
    return [lunes + timedelta(days=n) for n in range(7)]


def en_rango(dia):
    return ANIO_MIN <= dia.year <= ANIO_MAX


def titulo_semana(lunes):
    """(meses, año) de la cabecera: una semana puede caer en dos meses, e incluso en dos años."""
    domingo = lunes + timedelta(days=6)
    if lunes.month == domingo.month:
        return MESES[lunes.month - 1], str(lunes.year)
    anio = str(lunes.year) if lunes.year == domingo.year else f"{lunes.year} – {domingo.year}"
    return f"{MESES[lunes.month - 1]} – {MESES[domingo.month - 1]}", anio


def numero_semana(lunes):
    """Número de la semana en el año (ISO: la primera es la que tiene el primer jueves)."""
    return lunes.isocalendar().week


def rango_semana(lunes):
    """«2–8 de noviembre» o, si la semana cae en dos meses, «26 oct – 1 nov»."""
    domingo = lunes + timedelta(days=6)
    if lunes.month == domingo.month:
        return f"{lunes.day}–{domingo.day} de {MESES[lunes.month - 1].lower()}"
    return f"{lunes.day} {MESES[lunes.month - 1][:3].lower()} – {domingo.day} {MESES[domingo.month - 1][:3].lower()}"


def semanas_del_mes(anio, mes):
    """Las semanas que se ven en el calendario de un mes: listas de siete días, de lunes a domingo."""
    return calendar.Calendar(firstweekday=0).monthdatescalendar(anio, mes)


def leer_mes(texto):
    """«2026-12» → (2026, 12), o None si no es un mes que se pueda mostrar."""
    try:
        anio, mes = (int(x) for x in (texto or "").split("-"))
    except ValueError:
        return None
    return (anio, mes) if 1 <= mes <= 12 and ANIO_MIN <= anio <= ANIO_MAX else None


def mes_vecino(anio, mes, salto):
    """(año, mes) a «salto» meses de distancia, o None si se sale de los años posibles."""
    anio, mes = divmod(anio * 12 + mes - 1 + salto, 12)
    return (anio, mes + 1) if ANIO_MIN <= anio <= ANIO_MAX else None
