# EM_TZ

Backend-приложение с собственной системой аутентификации и авторизации на `Django + DRF + PostgreSQL`.

## Что реализовано

- Регистрация, login, logout, просмотр и редактирование профиля, мягкое удаление аккаунта.
- JWT-аутентификация с серверной сессией: токен хранится в `AuthSession`, logout и смена критичных данных инвалидируют текущую сессию.
- Собственная схема авторизации `RBAC + direct permissions`.
- Роли `admin` и `user`.
- Поддержка прав двух уровней:
  - `global` для доступа ко всем объектам ресурса;
  - `own` для доступа только к собственным объектам.
- Административное API для управления ролями, permissions и назначениями пользователям.
- Mock-бизнес ресурсы: `documents` и `projects`.
- Audit log изменений.

## Архитектура доступа

Основные сущности:

- `User` — пользователь системы.
- `AuthSession` — активная JWT-сессия пользователя.
- `Permission` — право в формате `resource + action + scope`.
- `Role` — набор permissions.
- `UserRole` — связь пользователя с ролью.
- `UserPermission` — прямое назначение permission пользователю.
- `RolePermission` — связь роли и permission.
- `AuditLog` — журнал действий безопасности и администрирования.
- `Document`, `Project` — демонстрационные ресурсы.

Примеры permissions:

- `document:read:own`
- `document:update:own`
- `project:delete:global`

## API

### Аутентификация

- `POST /api/auth/register/`
- `POST /api/auth/login/`
- `POST /api/auth/logout/`
- `GET /api/auth/profile/`
- `PATCH /api/auth/profile/`
- `DELETE /api/auth/profile/`

### Управление доступом

- `GET/POST /api/access/permissions/`
- `GET/PATCH/DELETE /api/access/permissions/{id}/`
- `GET/POST /api/access/roles/`
- `GET/PATCH/DELETE /api/access/roles/{id}/`
- `GET /api/access/users/`
- `GET /api/access/users/{id}/`
- `GET/PATCH /api/access/users/{id}/assignments/`

### Бизнес-ресурсы

- `GET/POST /api/documents/`
- `GET/PATCH/DELETE /api/documents/{id}/`
- `GET/POST /api/projects/`
- `GET/PATCH/DELETE /api/projects/{id}/`

## Правила 401/403

- `401 Unauthorized` — пользователь не аутентифицирован или токен инвалидирован.
- `403 Forbidden` — пользователь аутентифицирован, но не имеет нужной роли/permissions.

## Локальный запуск без Docker

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo_data
python manage.py runserver
```

По умолчанию локально используется `SQLite`, чтобы можно было быстро запустить тесты без внешней БД.

## Запуск через Docker

```bash
docker compose up --build
```

Приложение будет доступно на `http://localhost:8000`.

## Тестовые пользователи

- `admin@example.com / Admin123!`
- `user1@example.com / User1234!`
- `user2@example.com / User1234!`
- `user3@example.com / User1234!`
- `user4@example.com / User1234!`

## Примеры запросов

### Login

```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"admin@example.com\",\"password\":\"Admin123!\"}"
```

### Получение профиля

```bash
curl http://localhost:8000/api/auth/profile/ \
  -H "Authorization: Bearer <TOKEN>"
```

### Создание документа

```bash
curl -X POST http://localhost:8000/api/documents/ \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d "{\"title\":\"Quarter Report\",\"description\":\"Demo\",\"category\":\"reports\"}"
```

### Назначение ролей и permissions пользователю

```bash
curl -X PATCH http://localhost:8000/api/access/users/2/assignments/ \
  -H "Authorization: Bearer <ADMIN_TOKEN>" \
  -H "Content-Type: application/json" \
  -d "{\"role_ids\":[2],\"permission_ids\":[1,2]}"
```

## Тесты

```bash
python manage.py test
```
