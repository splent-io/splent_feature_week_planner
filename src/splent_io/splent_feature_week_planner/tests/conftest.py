from splent_framework.fixtures.fixtures import *  # noqa: F401,F403
import pytest

from splent_framework.db import db
from splent_io.splent_feature_auth.models import User


@pytest.fixture(scope="function")
def cliente(test_client):
    """Ana y Luis (base de datos limpia en cada test)."""
    with test_client.application.app_context():
        for email in ("ana@example.com", "luis@example.com"):
            u = User(email=email, active=True)
            u.set_password("test1234")
            db.session.add(u)
        db.session.commit()
    yield test_client


def usuario(email):
    return User.query.filter_by(email=email).first()
