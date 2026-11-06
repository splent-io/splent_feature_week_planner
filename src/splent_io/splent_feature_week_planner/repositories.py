from splent_framework.repositories.BaseRepository import BaseRepository

from splent_io.splent_feature_week_planner.models import NotaDia


class NotaDiaRepository(BaseRepository):
    def __init__(self):
        super().__init__(NotaDia)

    def de_usuario_y_dia(self, user_id, dia):
        return NotaDia.query.filter_by(user_id=user_id, dia=dia).first()

    def entre(self, user_id, desde, hasta):
        return NotaDia.query.filter(NotaDia.user_id == user_id, NotaDia.dia >= desde, NotaDia.dia <= hasta).all()
