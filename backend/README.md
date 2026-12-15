# JMovie Backend

سرویس بک‌اند پلتفرم JMovie با معماری لایه‌ای Django / Django REST Framework.

## ساختار پوشه‌ها

- `config/` — تنظیمات محیطی (`settings/{base,development,production,test}.py`)، مسیریابی `urls.py` و نقاط ورود ASGI/WSGI
- `apps/` — اپ‌های دامنه با الگوی لایه‌ای (`models/`, `selectors/`, `services/`, `api/v1/{serializers,views,permissions,filters,urls}`, `tests/`)
- `core/` — هسته‌ی زیرساختی (Exceptionهای دامنه، Middleware و Request-ID، Pagination، Validatorها، Permissionها، بک‌اند دیتابیس libSQL و پشتیبانی)
- `tests/` — تست‌های Integration و End-to-End در سطح کل سیستم
- `requirements/` — نیازمندی‌های تفکیک‌شده بر اساس محیط (`base`, `development`, `production`, `test`)
- `docker/` و `compose.yaml` — کانتینرسازی توسعه و تولید

## اجرای لوکال

```bash
cd backend
python manage.py migrate
python manage.py runserver
```

## اجرای تست‌ها، Lint و اعتبارسنجی Schema

```bash
cd backend
DJANGO_SETTINGS_MODULE=config.settings.test ./scripts/run_tests.sh
```

یا به‌صورت مجزا:

```bash
cd backend
ruff check .
DJANGO_SETTINGS_MODULE=config.settings.test python manage.py check
DJANGO_SETTINGS_MODULE=config.settings.test python manage.py makemigrations --check --dry-run
DJANGO_SETTINGS_MODULE=config.settings.test python manage.py spectacular --validate --fail-on-warn --file /tmp/schema.yml
DJANGO_SETTINGS_MODULE=config.settings.test coverage run manage.py test
coverage report --skip-empty
```
