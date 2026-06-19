# Blog REST API

Простой REST API для блога на Django.

## Установка

```bash
# 1. Клонировать репо
git clone <repo-url>
cd test5

# 2. Виртуальное окружение
python3 -m venv venv
source venv/bin/activate

# 3. Зависимости
pip install -r requirements.txt

# 4. Миграции
python manage.py migrate

# 5. Создать админа
python manage.py createsuperuser

# 6. Запустить
python manage.py runserver
```

API доступен на `http://localhost:8000/api/v1/`

## Эндпоинты

### Аутентификация
- `POST /api/v1/token/` - получить токен
- `POST /api/v1/token/refresh/` - обновить токен

### Посты
- `GET /api/v1/posts/` - список постов (пагинация)
- `POST /api/v1/posts/` - создать пост (только авторизованный)
- `GET /api/v1/posts/{id}/` - подробно о посте
- `PUT /api/v1/posts/{id}/` - обновить пост (только автор)
- `DELETE /api/v1/posts/{id}/` - удалить пост (только автор)

### Комментарии
- `GET /api/v1/posts/{id}/comments/` - список комментариев
- `POST /api/v1/posts/{id}/comments/` - добавить комментарий
- `GET /api/v1/comments/` - все комментарии
- `PUT /api/v1/comments/{id}/` - обновить (только автор)
- `DELETE /api/v1/comments/{id}/` - удалить (только автор)

### Документация
- `GET /api/docs/` - Swagger UI
- `GET /api/redoc/` - ReDoc
- `GET /api/schema/` - OpenAPI схема

## Примеры

### Получить токен
```bash
curl -X POST http://localhost:8000/api/v1/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "pass"}'
```

### Создать пост
```bash
curl -X POST http://localhost:8000/api/v1/posts/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Title", "body": "Content", "is_published": true}'
```

### Получить посты
```bash
curl http://localhost:8000/api/v1/posts/
```

### Добавить комментарий к посту
```bash
curl -X POST http://localhost:8000/api/v1/posts/1/comments/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"body": "Great post!"}'
```

### Получить комментарии поста
```bash
curl http://localhost:8000/api/v1/posts/1/comments/
```

## Тесты

```bash
python manage.py test blog
```

## Модели

### Post
- id: AutoField
- author: ForeignKey (User)
- title: CharField
- body: TextField
- created_at: DateTimeField
- updated_at: DateTimeField
- is_published: BooleanField

### Comment
- id: AutoField
- post: ForeignKey (Post)
- author: ForeignKey (User)
- body: TextField
- created_at: DateTimeField
- updated_at: DateTimeField
- is_approved: BooleanField

## Права доступа

- Анонимные пользователи: только чтение опубликованных постов
- Авторизованные: создание постов и комментариев
- Автор: редактирование и удаление своих постов/комментариев

## Стек

- Python 3.13
- Django 4.2
- Django REST Framework 3.14
- JWT Authentication
- SQLite

