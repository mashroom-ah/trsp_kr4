import pytest
from app.main import UserOut


class TestUsers:
    """Тесты для эндпоинтов управления пользователями"""

    @pytest.mark.asyncio
    async def test_create_user(self, async_client, faker):
        """создание пользователя (201) и валидация структуры ответа"""
        user_data = {"username": faker.username(), "age": faker.random_int(18, 99)}
        response = await async_client.post("/users", json=user_data)

        assert response.status_code == 201
        user = UserOut(**response.json())

        assert user.username == user_data["username"]
        assert user.age == user_data["age"]
        assert user.id > 0

    @pytest.mark.asyncio
    async def test_get_existing_user(self, async_client, faker):
        """получение существующего пользователя (200)"""
        # Создаем пользователя
        user_data = {"username": faker.username(), "age": faker.random_int(18, 99)}
        create_response = await async_client.post("/users", json=user_data)
        user_id = create_response.json()["id"]

        # Получаем пользователя
        response = await async_client.get(f"/users/{user_id}")

        assert response.status_code == 200
        user = UserOut(**response.json())
        assert user.id == user_id
        assert user.username == user_data["username"]
        assert user.age == user_data["age"]

    @pytest.mark.asyncio
    async def test_get_nonexistent_user(self, async_client):
        """попытка получить несуществующего пользователя (404)"""
        response = await async_client.get("/users/9999")
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_existing_user(self, async_client, faker):
        """удаление существующего пользователя (204)"""
        # Создаем пользователя
        user_data = {"username": faker.username(), "age": faker.random_int(18, 99)}
        create_response = await async_client.post("/users", json=user_data)
        user_id = create_response.json()["id"]

        # Удаляем пользователя
        response = await async_client.delete(f"/users/{user_id}")
        assert response.status_code == 204

        # Проверяем, что пользователя больше нет
        get_response = await async_client.get(f"/users/{user_id}")
        assert get_response.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_nonexistent_user(self, async_client):
        """повторное удаление того же пользователя (404)"""
        response = await async_client.delete("/users/9999")
        assert response.status_code == 404