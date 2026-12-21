# BookShare

## Run with Docker
    cp .env.example .env    # change SECRET_KEY and POSTGRES_PASSWORD
    docker compose up --build
    docker compose exec web python manage.py createsuperuser
    docker compose exec web python manage.py test core

- Site: http://localhost:8000
- API docs: http://localhost:8000/api/docs/
- Admin: http://localhost:8000/admin/
- Password reset: http://localhost:8000/accounts/password_reset/ (the email prints in the web log)

Initial migrations are generated on first start; commit `core/migrations/`.
This setup is for development. Production needs Gunicorn, static/media serving, HTTPS and SMTP.

## Exchange API (send `Authorization: Bearer <access token>`)
1. `POST /api/exchanges/` with `requested_book` and `offered_book`
2. Owner: `POST /api/exchanges/{id}/accept/` or `reject/`
3. Both: `POST /api/exchanges/{id}/confirm/`
4. Either side can `cancel/` an accepted exchange; the requester can cancel a pending one.

## Not built yet
Chat, wishlist, reviews and reputation, charts and dashboards, and web screens for sign-in,
profiles, book management and exchanges (these work through the API).
