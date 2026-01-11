from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)

# Существующие пользователи
users = [
    {
        'id': 1,
        'name': 'Ivan Ivanov',
        'email': 'i.i.ivanov@mail.com',
    },
    {
        'id': 2,
        'name': 'Petr Petrov',
        'email': 'p.p.petrov@mail.com',
    }
]

def test_get_existed_user():
    '''Получение существующего пользователя'''
    response = client.get("/api/v1/user", params={'email': users[0]['email']})
    assert response.status_code == 200
    assert response.json() == users[0]

def test_get_unexisted_user():
    '''Получение несуществующего пользователя'''
    # Пытаемся получить пользователя с несуществующим email
    response = client.get("/api/v1/user", params={'email': 'nonexistent@mail.com'})

    # Проверяем, что получили статус 404 Not Found
    assert response.status_code == 404

    # Проверяем структуру сообщения об ошибке
    error_detail = response.json()
    assert 'detail' in error_detail
    assert error_detail['detail'] == 'User not found'

def test_create_user_with_valid_email():
    '''Создание пользователя с уникальной почтой'''
    # Данные для нового пользователя с уникальным email
    new_user_data = {
        'name': 'Sergey Sergeev',
        'email': 's.s.sergeev@mail.com'  # Уникальный email
    }

    # Создаем нового пользователя
    response = client.post("/api/v1/user", json=new_user_data)

    # Проверяем, что пользователь успешно создан (статус 201 Created)
    assert response.status_code == 201

    # Проверяем, что вернулся ID нового пользователя (целое число)
    new_user_id = response.json()
    assert isinstance(new_user_id, int)

    # Проверяем, что пользователь действительно создан - получаем его по email
    response = client.get("/api/v1/user", params={'email': new_user_data['email']})
    assert response.status_code == 200

    # Проверяем данные созданного пользователя
    created_user = response.json()
    assert created_user['id'] == new_user_id
    assert created_user['name'] == new_user_data['name']
    assert created_user['email'] == new_user_data['email']

def test_create_user_with_invalid_email():
    '''Создание пользователя с почтой, которую использует другой пользователь'''
    # Пытаемся создать пользователя с уже существующим email
    duplicate_user_data = {
        'name': 'Duplicate Ivanov',
        'email': users[0]['email']  # email первого пользователя
    }

    # Отправляем запрос на создание
    response = client.post("/api/v1/user", json=duplicate_user_data)

    # Проверяем, что получили статус 409 Conflict
    assert response.status_code == 409

    # Проверяем сообщение об ошибке
    error_detail = response.json()
    assert 'detail' in error_detail
    assert error_detail['detail'] == 'User with this email already exists'

def test_delete_user():
    '''Удаление пользователя'''
    # Удаляем второго пользователя
    response = client.delete("/api/v1/user", params={'email': users[1]['email']})

    # Проверяем успешное удаление (статус 204 No Content)
    assert response.status_code == 204
    assert response.content == b''  # Проверяем, что тело ответа пустое

    # Проверяем, что пользователь действительно удален
    response = client.get("/api/v1/user", params={'email': users[1]['email']})
    assert response.status_code == 404  # Теперь пользователь не найден

    # Проверяем сообщение об ошибке
    error_detail = response.json()
    assert 'detail' in error_detail
    assert error_detail['detail'] == 'User not found'

def test_delete_non_existent_user():
    '''Удаление несуществующего пользователя (опциональный дополнительный тест)'''
    # Пытаемся удалить несуществующего пользователя
    response = client.delete("/api/v1/user", params={'email': 'nonexistent@mail.com'})

    # Проверяем, что все равно получаем 204 No Content
    # (API обычно возвращает 204 даже если пользователя не было)
    assert response.status_code == 204
    assert response.content == b''
