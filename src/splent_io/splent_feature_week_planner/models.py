from datetime import datetime
from zoneinfo import ZoneInfo

from splent_framework.db import db


def ahora():
    """Fecha y hora actuales en Madrid, sin zona."""
    return datetime.now(ZoneInfo("Europe/Madrid")).replace(tzinfo=None)


class NotaDia(db.Model):
    """Lo que un usuario ha escrito en un día de la agenda semanal. Un día sin texto no tiene fila."""

    __tablename__ = "nota_dia"
    __table_args__ = (db.UniqueConstraint("user_id", "dia", name="nota_dia_unica_por_usuario"),)

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="CASCADE"), nullable=False)
    dia = db.Column(db.Date, nullable=False)
    texto = db.Column(db.Text, nullable=False)
    actualizada = db.Column(db.DateTime, nullable=False, default=ahora, onupdate=ahora)

    def __repr__(self):
        return f"NotaDia<{self.user_id} {self.dia}>"
