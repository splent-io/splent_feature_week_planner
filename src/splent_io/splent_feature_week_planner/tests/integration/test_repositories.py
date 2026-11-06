"""El texto de cada día contra la base de datos."""

from datetime import date

from splent_io.splent_feature_week_planner.models import NotaDia
from splent_io.splent_feature_week_planner.semana import dias_de_la_semana
from splent_io.splent_feature_week_planner.services import MAXIMO_TEXTO, NotaDiaService
from splent_io.splent_feature_week_planner.tests.conftest import usuario

DIA = date(2026, 10, 19)


def test_crear_cambiar_y_vaciar(cliente):
    with cliente.application.app_context():
        ana, servicio = usuario("ana@example.com"), NotaDiaService()
        servicio.guardar(ana, DIA, "Primero")
        servicio.guardar(ana, DIA, "Después\ncon dos líneas")
        assert servicio.textos(ana, [DIA]) == {DIA: "Después\ncon dos líneas"}
        assert NotaDia.query.count() == 1
        servicio.guardar(ana, DIA, "   \n ")  # vacío: el día deja de tener fila
        assert NotaDia.query.count() == 0
        servicio.guardar(ana, DIA, "")  # vaciar un día que no tiene nada no falla
        assert NotaDia.query.count() == 0


def test_solo_los_dias_pedidos_y_de_ese_usuario(cliente):
    with cliente.application.app_context():
        ana, luis, servicio = usuario("ana@example.com"), usuario("luis@example.com"), NotaDiaService()
        servicio.guardar(ana, DIA, "De Ana")
        servicio.guardar(ana, date(2026, 10, 26), "Otra semana")
        servicio.guardar(luis, DIA, "De Luis")
        assert servicio.textos(ana, dias_de_la_semana(DIA)) == {DIA: "De Ana"}
        assert servicio.textos(luis, dias_de_la_semana(DIA)) == {DIA: "De Luis"}


def test_longitud_maxima(cliente):
    with cliente.application.app_context():
        ana, servicio = usuario("ana@example.com"), NotaDiaService()
        servicio.guardar(ana, DIA, "x" * (MAXIMO_TEXTO + 10))
        assert len(servicio.textos(ana, [DIA])[DIA]) == MAXIMO_TEXTO
