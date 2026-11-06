"""Enlace «Agenda» en la barra superior."""

from flask import render_template
from splent_framework.hooks.template_hooks import register_template_hook


def nav_semana():
    return render_template("hooks/nav_semana.html")


register_template_hook("calendars.nav", nav_semana, order=25)  # Tareas · Calendario · Agenda · Notas · Mis calendarios
