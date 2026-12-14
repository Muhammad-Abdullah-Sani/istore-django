# I Store - Django Conversion

## Setup (Windows)
1. Install Python 3.10+
2. Open this folder in VS Code and run:

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations accounts catalog shopping sales
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/ . Admin store dashboard: `/manage/` (custom store admin). Django admin: `/django-admin/`.

## Apps
- accounts: signup, login, profile, role/profile
- catalog: products, categories, product details, reviews, admin product management
- shopping: cart and wishlist
- sales: checkout, orders, order status

## Database
SQLite is configured by default. The provided SQL file contained table definitions but no product/user records, so run migrations to create a fresh SQLite database and add products from the admin dashboard.

## Notes
- Payment options collect transaction references only; this project does not connect to JazzCash/Easypaisa gateways or verify payments automatically.
- Change `SECRET_KEY`, set `DEBUG=False`, configure `ALLOWED_HOSTS`, HTTPS and secure settings before deployment.
