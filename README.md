# Online Voting

Учебный backend-проект на Django REST Framework для системы онлайн-голосования.

## Возможности

- модели `Election`, `Candidate`, `Vote`
- логика `1 пользователь = 1 голос`
- JWT-аутентификация
- API результатов голосования
- Django Admin
- тесты
- Docker + PostgreSQL

## Быстрый запуск

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Для Windows:

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## JWT

Получить токен:

```http
POST /api/token/
```

```json
{
  "username": "user1",
  "password": "testpass123"
}
```

## Основные endpoints

- `GET /api/elections/`
- `GET /api/elections/<id>/`
- `POST /api/votes/`
- `GET /api/results/<id>/`
- `POST /api/token/`
- `POST /api/token/refresh/`

## Docker

```bash
docker compose up --build
```

После запуска:

```bash
docker compose exec web python manage.py createsuperuser
```

## GitHub

```bash
git init
git add .
git commit -m "Initial commit: Online Voting project"
```

Потом создай пустой репозиторий на GitHub и выполни:

```bash
git remote add origin <YOUR_GITHUB_REPO_URL>
git branch -M main
git push -u origin main
```
