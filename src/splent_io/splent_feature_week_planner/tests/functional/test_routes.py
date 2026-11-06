"""La agenda semanal por HTTP."""

from datetime import date

from splent_framework.helpers.test_helpers_auth import login
from splent_io.splent_feature_week_planner.models import NotaDia, ahora
from splent_io.splent_feature_week_planner.semana import DIAS, MESES, lunes_de


def entrar(cliente, email="ana@example.com"):
    login(cliente, email, "test1234")


def test_requiere_sesion(cliente):
    assert cliente.get("/agenda/").status_code in (302, 401)
    assert cliente.post("/agenda/2026/10/19/guardar/", data={"texto": "x"}).status_code in (302, 401)


def test_la_semana_actual_y_el_enlace_en_el_menu(cliente):
    entrar(cliente)
    html = cliente.get("/agenda/").data.decode()
    hoy = ahora().date()
    assert 'class="semana-hoy"' not in html and "semana-dia semana-hoy" in html
    assert html.count('class="semana-dia') == 7 + html.count('class="semana-dia-')
    assert f'id="dia-{lunes_de(hoy)}"' in html
    assert MESES[lunes_de(hoy).month - 1] in html
    assert all(f'semana-dia-nombre">{d}<' in html for d in DIAS)
    assert '>Agenda</a>' in html and 'href="/agenda/" class="activo"' in html


def test_cualquier_dia_lleva_a_su_semana_con_flechas(cliente):
    entrar(cliente)
    html = cliente.get("/agenda/2026/10/22/").data.decode()  # jueves
    assert 'id="dia-2026-10-19"' in html and 'id="dia-2026-10-25"' in html
    assert 'semana-dia-numero">19<' in html and 'semana-dia-numero">25<' in html
    assert 'class="semana-mes">Octubre <span class="semana-anio">2026</span>' in html
    assert 'href="/agenda/2026/10/12/"' in html and 'href="/agenda/2026/10/26/"' in html
    assert "semana-dia semana-hoy" not in html  # esta semana no es la de hoy
    assert "Octubre – Noviembre" in cliente.get("/agenda/2026/10/26/").data.decode()


def test_guardar_y_ver_y_escapar(cliente):
    entrar(cliente)
    r = cliente.post("/agenda/2026/10/19/guardar/", data={"texto": "<script>x()</script> & cosas"},
                     headers={"X-Autoguardado": "1"})
    assert r.status_code == 204
    html = cliente.get("/agenda/2026/10/21/").data.decode()
    assert "&lt;script&gt;x()&lt;/script&gt; &amp; cosas</textarea>" in html
    assert "<script>x()" not in html
    # sin JavaScript vuelve a la semana
    r = cliente.post("/agenda/2026/10/20/guardar/", data={"texto": "Sin JS"})
    assert r.status_code == 302 and r.headers["Location"].endswith("/agenda/2026/10/20/")
    assert "Sin JS</textarea>" in cliente.get("/agenda/2026/10/19/").data.decode()
    # vaciar
    cliente.post("/agenda/2026/10/20/guardar/", data={"texto": ""}, headers={"X-Autoguardado": "1"})
    with cliente.application.app_context():
        assert NotaDia.query.filter_by(dia=date(2026, 10, 20)).count() == 0


def test_lo_de_cada_uno_es_privado(cliente):
    entrar(cliente)
    cliente.post("/agenda/2026/10/19/guardar/", data={"texto": "Secreto de Ana"})
    cliente.get("/logout")
    entrar(cliente, "luis@example.com")
    assert "Secreto de Ana" not in cliente.get("/agenda/2026/10/19/").data.decode()
    cliente.post("/agenda/2026/10/19/guardar/", data={"texto": "De Luis"})
    with cliente.application.app_context():
        assert NotaDia.query.filter_by(dia=date(2026, 10, 19)).count() == 2


def test_fechas_que_no_valen(cliente):
    entrar(cliente)
    for url in ("/agenda/2026/2/31/", "/agenda/2026/13/1/", "/agenda/1800/1/1/", "/agenda/9999/1/1/"):
        r = cliente.get(url)
        assert r.status_code == 302 and r.headers["Location"].endswith("/agenda/"), url
    assert cliente.post("/agenda/2026/2/31/guardar/", data={"texto": "x"}).status_code == 404
    assert cliente.post("/agenda/1800/1/1/guardar/", data={"texto": "x"}).status_code == 404
    with cliente.application.app_context():
        assert NotaDia.query.count() == 0


def test_los_extremos_no_tienen_flecha_que_se_salga(cliente):
    entrar(cliente)
    assert 'aria-label="Semana anterior"' not in cliente.get("/agenda/1900/1/3/").data.decode()
    assert 'aria-label="Semana siguiente"' not in cliente.get("/agenda/2200/12/31/").data.decode()


def test_boton_de_la_semana_con_numero_y_dias(cliente):
    entrar(cliente)
    html = cliente.get("/agenda/2026/11/4/").data.decode()
    assert "Semana 45 · 2–8 de noviembre" in html
    assert "Semana 44 · 26 oct – 1 nov" in cliente.get("/agenda/2026/10/26/").data.decode()


def test_desplegable_de_la_semana(cliente):
    entrar(cliente)
    html = cliente.get("/agenda/2026/11/4/").data.decode()
    assert "<strong>Noviembre 2026</strong>" in html
    assert 'class="panel-fila actual" href="/agenda/2026/11/2/" aria-label="Semana 45"' in html
    assert 'href="/agenda/2026/11/9/" aria-label="Semana 46"' in html
    assert 'href="?ver=2026-10"' in html and 'href="?ver=2026-12"' in html
    assert 'class="desplegable" >' in html  # cerrado
    html = cliente.get("/agenda/2026/11/4/?ver=2027-01").data.decode()
    assert "<strong>Enero 2027</strong>" in html and 'href="/agenda/2027/1/4/" aria-label="Semana 1"' in html
    assert 'id="dia-2026-11-02"' in html  # los días siguen siendo los de la semana que se ve
    assert 'class="desplegable" open>' in html
    assert 'href="?ver=' in cliente.get("/agenda/2026/11/4/?ver=basura").data.decode()
    assert 'aria-label="Mes anterior"' not in cliente.get("/agenda/2026/11/4/?ver=1900-01").data.decode()


def test_el_mes_es_solo_un_titulo(cliente):
    entrar(cliente)
    html = cliente.get("/agenda/2026/11/4/").data.decode()
    assert '<h1 class="semana-mes">Noviembre <span class="semana-anio">2026</span></h1>' in html
    assert html.count("<details") == 1 and "panel-meses" not in html and "?anio=" not in html
    assert "<strong>Noviembre 2026</strong>" in cliente.get("/agenda/2026/11/4/?anio=2030").data.decode()
