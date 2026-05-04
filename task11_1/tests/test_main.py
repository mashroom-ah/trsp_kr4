
class TestCreateUser:
    """Тесты для эндпоинта POST /users (создание пользователя)"""

    def test_create_user_success(self, client):
        """
        ПОЗИТИВНЫЙ ТЕСТ: Проверяем успешное создание пользователя.
        Логика: Отправляем валидные данные, ожидаем код 201 и созданного пользователя с ID.
        """
        response = client.post("/users", json={"username": "john_doe", "age": 30})

        # Проверяем код статуса
        assert response.status_code == 201

        # Проверяем структуру ответа (должны быть все поля)
        data = response.json()
        assert "id" in data
        assert data["username"] == "john_doe"
        assert data["age"] == 30
        assert isinstance(data["id"], int)

    def test_create_user_with_various_data(self, client):
        """
        ПОЗИТИВНЫЙ ТЕСТ: Проверяем создание с разными валидными данными.
        Логика: Тестируем граничные случаи (разные имена, возраста).
        """
        test_cases = [
            {"username": "alice", "age": 18},
            {"username": "bob_smith", "age": 99},
            {"username": "c", "age": 1},
        ]

        for user_data in test_cases:
            response = client.post("/users", json=user_data)
            assert response.status_code == 201
            assert response.json()["username"] == user_data["username"]
            assert response.json()["age"] == user_data["age"]

    def test_create_user_invalid_missing_field(self, client):
        """
        НЕГАТИВНЫЙ ТЕСТ: Проверяем валидацию - отсутствие обязательного поля.
        Логика: Отправляем данные без поля "username", ожидаем 422 (ошибка валидации).
        """
        response = client.post("/users", json={"age": 25})

        assert response.status_code == 422
        assert "detail" in response.json()  # FastAPI возвращает детали ошибок

    def test_create_user_invalid_age_type(self, client):
        """
        НЕГАТИВНЫЙ ТЕСТ: Проверяем валидацию типов - age должен быть int.
        Логика: Отправляем строку вместо int для age, ожидаем 422.
        """
        response = client.post("/users", json={"username": "test", "age": "not_a_number"})

        assert response.status_code == 422

    def test_create_user_empty_username(self, client):
        """
        ГРАНИЧНЫЙ ТЕСТ: Проверяем поведение с пустым именем.
        Логика: Pydantic позволит пустую строку, но это граничный случай.
        """
        response = client.post("/users", json={"username": "", "age": 25})

        assert response.status_code == 201
        assert response.json()["username"] == ""


class TestGetUser:
    """Тесты для эндпоинта GET /users/{user_id} (получение пользователя)"""

    def test_get_user_success(self, client):
        """
        ПОЗИТИВНЫЙ ТЕСТ: Получение существующего пользователя.
        Логика: Сначала создаём пользователя, затем получаем его по ID.
        Проверяем, что вернулись те же данные.
        """
        # Шаг 1: Создаём пользователя
        create_response = client.post("/users", json={"username": "john", "age": 30})
        user_id = create_response.json()["id"]

        # Шаг 2: Получаем этого пользователя
        get_response = client.get(f"/users/{user_id}")

        # Проверяем код статуса
        assert get_response.status_code == 200

        # Проверяем, что получили те же данные
        data = get_response.json()
        assert data["id"] == user_id
        assert data["username"] == "john"
        assert data["age"] == 30

    def test_get_multiple_users_different_ids(self, client):
        """
        ПОЗИТИВНЫЙ ТЕСТ: Проверяем, что разные пользователи имеют разные ID.
        Логика: Создаём двух пользователей, получаем их и проверяем, что ID разные.
        """
        # Создаём первого пользователя
        response1 = client.post("/users", json={"username": "user1", "age": 20})
        user_id_1 = response1.json()["id"]

        # Создаём второго пользователя
        response2 = client.post("/users", json={"username": "user2", "age": 25})
        user_id_2 = response2.json()["id"]

        # Проверяем, что ID разные
        assert user_id_1 != user_id_2

        # Проверяем, что данные не смешались
        get_response_1 = client.get(f"/users/{user_id_1}")
        get_response_2 = client.get(f"/users/{user_id_2}")

        assert get_response_1.json()["username"] == "user1"
        assert get_response_2.json()["username"] == "user2"

    def test_get_user_not_found(self, client):
        """
        НЕГАТИВНЫЙ ТЕСТ: Получение несуществующего пользователя.
        Логика: Запрашиваем пользователя с ID, который точно не существует.
        Ожидаем 404 и сообщение об ошибке.
        """
        response = client.get("/users/99999")

        assert response.status_code == 404
        assert "User not found" in response.json()["detail"]

    def test_get_user_invalid_id_type(self, client):
        """
        ГРАНИЧНЫЙ ТЕСТ: Попытка получить пользователя с невалидным ID.
        Логика: Передаём строку вместо int - FastAPI должен валидировать параметр пути.
        """
        response = client.get("/users/abc")

        assert response.status_code == 422


class TestDeleteUser:
    """Тесты для эндпоинта DELETE /users/{user_id} (удаление пользователя)"""

    def test_delete_user_success(self, client):
        """
        ПОЗИТИВНЫЙ ТЕСТ: Успешное удаление пользователя.
        Логика: Создаём пользователя, удаляем его, проверяем код 204 (успешно удалено).
        """
        # Шаг 1: Создаём пользователя
        create_response = client.post("/users", json={"username": "john", "age": 30})
        user_id = create_response.json()["id"]

        # Шаг 2: Удаляем пользователя
        delete_response = client.delete(f"/users/{user_id}")

        # Проверяем код статуса (204 = успешно удалено, нет контента)
        assert delete_response.status_code == 204

    def test_delete_user_then_not_found(self, client):
        """
        ПОЗИТИВНЫЙ ТЕСТ: Проверяем, что пользователь действительно удалён из БД.
        Логика: Создаём, удаляем, потом пытаемся получить - должен быть 404.
        """
        # Создаём пользователя
        create_response = client.post("/users", json={"username": "alice", "age": 25})
        user_id = create_response.json()["id"]

        # Удаляем пользователя
        client.delete(f"/users/{user_id}")

        # Пытаемся получить удалённого пользователя
        get_response = client.get(f"/users/{user_id}")

        # Проверяем, что пользователя нет
        assert get_response.status_code == 404

    def test_delete_user_not_found(self, client):
        """
        НЕГАТИВНЫЙ ТЕСТ: Попытка удалить несуществующего пользователя.
        Логика: Удаляем несуществующий ID, ожидаем 404 и сообщение об ошибке.
        """
        response = client.delete("/users/99999")

        assert response.status_code == 404
        assert "User not found" in response.json()["detail"]

    def test_delete_user_twice(self, client):
        """
        ГРАНИЧНЫЙ ТЕСТ: Попытка удалить пользователя дважды.
        Логика: Удаляем пользователя, потом пытаемся удалить его же снова.
        Второе удаление должно вернуть 404.
        """
        # Создаём пользователя
        create_response = client.post("/users", json={"username": "bob", "age": 35})
        user_id = create_response.json()["id"]

        # Первое удаление - должно быть успешно
        delete_response_1 = client.delete(f"/users/{user_id}")
        assert delete_response_1.status_code == 204

        # Второе удаление - должно быть 404
        delete_response_2 = client.delete(f"/users/{user_id}")
        assert delete_response_2.status_code == 404


class TestIntegration:
    """Интеграционные тесты - проверяем работу нескольких эндпоинтов вместе"""

    def test_full_user_lifecycle(self, client):
        """
        ИНТЕГРАЦИОННЫЙ ТЕСТ: Полный цикл жизни пользователя.
        Логика: Создаём -> получаем -> обновляем не могу (нет PUT), удаляем -> не находим.
        """
        # 1. Создание
        create_response = client.post("/users", json={"username": "lifecycle_test", "age": 40})
        assert create_response.status_code == 201
        user_id = create_response.json()["id"]

        # 2. Получение (проверяем что создалось)
        get_response = client.get(f"/users/{user_id}")
        assert get_response.status_code == 200
        assert get_response.json()["username"] == "lifecycle_test"

        # 3. Удаление
        delete_response = client.delete(f"/users/{user_id}")
        assert delete_response.status_code == 204

        # 4. Проверка что удалилось (не находим)
        get_deleted = client.get(f"/users/{user_id}")
        assert get_deleted.status_code == 404

    def test_multiple_users_coexist(self, client):
        """
        ИНТЕГРАЦИОННЫЙ ТЕСТ: Несколько пользователей независимо существуют.
        Логика: Создаём нескольких, удаляем одного, остальные остаются.
        """
        # Создаём трёх пользователей
        ids = []
        for i in range(3):
            response = client.post("/users", json={"username": f"user{i}", "age": 20 + i})
            ids.append(response.json()["id"])

        # Удаляем второго
        delete_response = client.delete(f"/users/{ids[1]}")
        assert delete_response.status_code == 204

        # Проверяем первого и третьего - они ещё есть
        assert client.get(f"/users/{ids[0]}").status_code == 200
        assert client.get(f"/users/{ids[2]}").status_code == 200

        # Проверяем второго - его нет
        assert client.get(f"/users/{ids[1]}").status_code == 404
