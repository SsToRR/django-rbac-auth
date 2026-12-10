# django-rbac-auth

[![tests](https://github.com/SsToRR/django-rbac-auth/actions/workflows/tests.yml/badge.svg)](https://github.com/SsToRR/django-rbac-auth/actions/workflows/tests.yml)
![Django](https://img.shields.io/badge/Django-5.2-092E20?logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/DRF-3.16-A30000)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)

A backend with its own authentication and authorization system, written from scratch on Django + DRF + PostgreSQL. The user model, DRF authentication class and permission system are custom. It uses neither Django's built-in user/permission models nor SimpleJWT. PyJWT is only used to encode and decode tokens.

## Features

- **Accounts:** register, log in, log out, view and edit the profile, soft-delete the account.
- **JWT with server-side sessions.** Each token is tied to an `AuthSession` row, so logging out or changing sensitive data revokes it immediately. Plain stateless JWTs can't do that.
- **RBAC plus direct permissions.** Permissions are `resource:action:scope` (for example `document:update:own` or `project:delete:global`). Users get them through roles or directly.
- **Two scopes:** `own` grants access to the user's own objects only, `global` to every object of the resource.
- **Admin API** for managing roles, permissions and user assignments.
- **Audit log** of security and admin actions.
- **Correct 401 vs 403:** `401` means not authenticated or a revoked token, `403` means authenticated but not allowed.

## Data model

`User` · `AuthSession` · `Permission` · `Role` · `RolePermission` · `UserRole` · `UserPermission` · `AuditLog`, plus the demo resources `Document` and `Project`.

## API

| Area | Endpoints |
|---|---|
| Auth | `POST /api/auth/register/` · `login/` · `logout/` · `GET/PATCH/DELETE /api/auth/profile/` |
| Access control | `/api/access/permissions/` · `/api/access/roles/` · `/api/access/users/{id}/assignments/` |
| Resources | `/api/documents/` · `/api/projects/` (CRUD, filtered by the caller's scope) |

## Run

With Docker (PostgreSQL):

```bash
docker compose up --build   # http://localhost:8000
```

Without Docker (SQLite):

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo_data
python manage.py runserver
```

Demo users: `admin@example.com / Admin123!`, `user1@example.com / User1234!`

```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@example.com","password":"Admin123!"}'
```

## Tests

```bash
python manage.py test
```

---

## На русском

### EM_TZ (тестовое задание)

Backend-приложение с собственной системой аутентификации и авторизации на `Django + DRF + PostgreSQL`.

#### Что реализовано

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

#### Архитектура доступа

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

#### API

##### Аутентификация

- `POST /api/auth/register/`
- `POST /api/auth/login/`
- `POST /api/auth/logout/`
- `GET /api/auth/profile/`
- `PATCH /api/auth/profile/`
- `DELETE /api/auth/profile/`

##### Управление доступом

- `GET/POST /api/access/permissions/`
- `GET/PATCH/DELETE /api/access/permissions/{id}/`
- `GET/POST /api/access/roles/`
- `GET/PATCH/DELETE /api/access/roles/{id}/`
- `GET /api/access/users/`
- `GET /api/access/users/{id}/`
- `GET/PATCH /api/access/users/{id}/assignments/`

##### Бизнес-ресурсы

- `GET/POST /api/documents/`
- `GET/PATCH/DELETE /api/documents/{id}/`
- `GET/POST /api/projects/`
- `GET/PATCH/DELETE /api/projects/{id}/`

#### Правила 401/403

- `401 Unauthorized` — пользователь не аутентифицирован или токен инвалидирован.
- `403 Forbidden` — пользователь аутентифицирован, но не имеет нужной роли/permissions.

#### Локальный запуск без Docker

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo_data
python manage.py runserver
```

По умолчанию локально используется `SQLite`, чтобы можно было быстро запустить тесты без внешней БД.

#### Запуск через Docker

```bash
docker compose up --build
```

Приложение будет доступно на `http://localhost:8000`.

#### Тестовые пользователи

- `admin@example.com / Admin123!`
- `user1@example.com / User1234!`
- `user2@example.com / User1234!`
- `user3@example.com / User1234!`
- `user4@example.com / User1234!`

#### Примеры запросов

##### Login

```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"admin@example.com\",\"password\":\"Admin123!\"}"
```

##### Получение профиля

```bash
curl http://localhost:8000/api/auth/profile/ \
  -H "Authorization: Bearer <TOKEN>"
```

##### Создание документа

```bash
curl -X POST http://localhost:8000/api/documents/ \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d "{\"title\":\"Quarter Report\",\"description\":\"Demo\",\"category\":\"reports\"}"
```

##### Назначение ролей и permissions пользователю

```bash
curl -X PATCH http://localhost:8000/api/access/users/2/assignments/ \
  -H "Authorization: Bearer <ADMIN_TOKEN>" \
  -H "Content-Type: application/json" \
  -d "{\"role_ids\":[2],\"permission_ids\":[1,2]}"
```

#### Тесты

```bash
python manage.py test
```
