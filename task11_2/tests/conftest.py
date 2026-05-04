
import pytest
from httpx import AsyncClient, ASGITransport
from faker import Faker
from app.main import app, db


@pytest.fixture
def faker():
    return Faker()


@pytest.fixture(autouse=True)
def clear_db():
    """Очистка БД перед и после каждого теста для изоляции состояния"""
    db.clear()
    yield
    db.clear()


@pytest.fixture
async def async_client():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://testserver"
    ) as client:
        yield client
