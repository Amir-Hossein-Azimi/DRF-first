# DRF-first — Bachelor Project Backend

Django REST Framework backend for the Android user-profile application.

## Features

- User registration with an automatically created profile
- JWT login and token refresh with SimpleJWT
- Authenticated profile retrieval and update (`GET`, `PUT`, `PATCH`)
- Profile fields: phone, bio and avatar
- Django admin registration for profiles
- Automated API tests

## API endpoints

| Method | Endpoint | Authentication | Description |
| --- | --- | --- | --- |
| `GET` | `/` | No | Health check and endpoint list |
| `POST` | `/api/register/` | No | Create a user account and profile |
| `POST` | `/api/login/` | No | Log in and receive access/refresh tokens |
| `POST` | `/api/token/refresh/` | No | Exchange a refresh token for a new access token |
| `GET` | `/api/profile/` | Bearer token | Get the current user's profile |
| `PUT` / `PATCH` | `/api/profile/` | Bearer token | Update the current user's profile |

Example registration body:

```json
{
  "username": "amir",
  "email": "amir@example.com",
  "first_name": "Amir",
  "last_name": "Azimi",
  "password": "StrongPass123!"
}
```

After login, send the access token with profile requests:

```http
Authorization: Bearer <access-token>
```

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## Test

```bash
python manage.py check
python manage.py test
```

## Development note

The committed settings are for local development only. Before any real
deployment, move `SECRET_KEY` to an environment variable, rotate it, set
`DEBUG = False`, and configure `ALLOWED_HOSTS`.
