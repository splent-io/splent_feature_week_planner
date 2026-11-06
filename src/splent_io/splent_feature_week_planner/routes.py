from datetime import date, timedelta

from flask import abort, redirect, render_template, request, url_for
from flask_login import current_user
from splent_framework.services.service_locator import service_proxy
from splent_io.splent_feature_auth.decorators import login_required

from splent_io.splent_feature_week_planner import week_planner_bp
from splent_io.splent_feature_week_planner.models import ahora
from splent_io.splent_feature_week_planner.semana import (
    DIAS,
    INICIALES,
    MESES,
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
from splent_io.splent_feature_week_planner.services import MAXIMO_TEXTO

notas_dia = service_proxy("NotaDiaService")


def _fecha(anio, mes, dia):
    """La fecha de la dirección, o None si no existe o se sale de los años posibles."""
    try:
        fecha = date(anio, mes, dia)
    except ValueError:
        return None
    return fecha if en_rango(fecha) else None


def _url_semana(dia):
    return url_for("week_planner.semana", anio=dia.year, mes=dia.month, dia=dia.day)


def _selector_de_semana(lunes, hoy):
    """Calendario del desplegable de la semana: el mes de la semana que se ve o el de ?ver=2026-12
    (sus flechas), con una fila por semana."""
    elegido = leer_mes(request.args.get("ver"))
    anio, mes = elegido or (lunes.year, lunes.month)
    anterior, siguiente = mes_vecino(anio, mes, -1), mes_vecino(anio, mes, 1)
    return {
        "abierto": elegido is not None, "titulo": f"{MESES[mes - 1]} {anio}", "iniciales": INICIALES,
        "anterior": f"?ver={anterior[0]}-{anterior[1]:02d}" if anterior else None,
        "siguiente": f"?ver={siguiente[0]}-{siguiente[1]:02d}" if siguiente else None,
        "filas": [{"numero": numero_semana(s[0]), "url": _url_semana(s[0]), "actual": s[0] == lunes,
                   "dias": [{"numero": d.day, "otro_mes": d.month != mes, "hoy": d == hoy} for d in s]}
                  for s in semanas_del_mes(anio, mes)],
    }


@week_planner_bp.route("/agenda/", methods=["GET"])
@week_planner_bp.route("/agenda/<int:anio>/<int:mes>/<int:dia>/", methods=["GET"])
@login_required
def semana(anio=None, mes=None, dia=None):
    """Agenda de la semana de un día (por defecto, la actual): un cuadro de texto por día."""
    hoy = ahora().date()
    fecha = hoy if anio is None else _fecha(anio, mes, dia)
    if fecha is None:
        return redirect(url_for("week_planner.semana"))
    lunes = lunes_de(fecha)
    dias = dias_de_la_semana(lunes)
    textos = notas_dia.textos(current_user, dias)
    meses, anio_semana = titulo_semana(lunes)
    anterior, siguiente = lunes - timedelta(days=7), lunes + timedelta(days=7)
    return render_template("week_planner/semana.html", meses=meses, anio_semana=anio_semana, maximo=MAXIMO_TEXTO,
                           numero=numero_semana(lunes), rango=rango_semana(lunes),
                           sel_semana=_selector_de_semana(lunes, hoy),
                           columnas=[{"fecha": d, "nombre": DIAS[d.weekday()], "hoy": d == hoy,
                                      "texto": textos.get(d, ""),
                                      "guardar": url_for("week_planner.guardar", anio=d.year, mes=d.month, dia=d.day)}
                                     for d in dias],
                           anterior=_url_semana(anterior) if en_rango(anterior) else None,
                           siguiente=_url_semana(siguiente) if en_rango(siguiente) else None)


@week_planner_bp.route("/agenda/<int:anio>/<int:mes>/<int:dia>/guardar/", methods=["POST"])
@login_required
def guardar(anio, mes, dia):
    """Guarda el texto de un día: solo al dejar de escribir (semana.js) o, sin JavaScript, con su botón."""
    fecha = _fecha(anio, mes, dia)
    if fecha is None:
        abort(404)
    notas_dia.guardar(current_user, fecha, request.form.get("texto"))
    if request.headers.get("X-Autoguardado"):
        return "", 204
    return redirect(_url_semana(fecha))
