from sqlalchemy.exc import IntegrityError
from splent_framework.db import db
from splent_framework.services.BaseService import BaseService

from splent_io.splent_feature_week_planner.models import NotaDia
from splent_io.splent_feature_week_planner.repositories import NotaDiaRepository

MAXIMO_TEXTO = 5000


class NotaDiaService(BaseService):
    """El texto de cada día de la agenda semanal (privado: nadie más lo ve)."""

    def __init__(self):
        super().__init__(NotaDiaRepository())

    def textos(self, user, dias):
        """{día: texto} de los días indicados que tienen algo escrito."""
        return {n.dia: n.texto for n in self.repository.entre(user.id, min(dias), max(dias))}

    def guardar(self, user, dia, texto):
        """Guarda el texto del día; si se ha quedado vacío, el día deja de tener nota."""
        texto = (texto or "")[:MAXIMO_TEXTO]
        nota = self.repository.de_usuario_y_dia(user.id, dia)
        if not texto.strip():
            if nota:
                db.session.delete(nota)
                db.session.commit()
            return
        if nota:
            nota.texto = texto
            db.session.commit()
            return
        db.session.add(NotaDia(user_id=user.id, dia=dia, texto=texto))
        try:
            db.session.commit()
        except IntegrityError:  # otra petición lo ha creado a la vez (dos pestañas): se escribe encima
            db.session.rollback()
            self.repository.de_usuario_y_dia(user.id, dia).texto = texto
            db.session.commit()
