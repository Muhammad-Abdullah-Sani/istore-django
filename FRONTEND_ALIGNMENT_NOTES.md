# I Store Django frontend alignment

The PHP project was used as the visual reference. The Django backend remains the source of truth.

## What changed
- Reworked the shared Django base template so page layouts use the same top-level structures as the reference (`.container`, `.hero`, `.checkout`, `.favourite-page`, and `.auth-wrap`) instead of a universal `.page-wrap`.
- Kept Django URL tags, CSRF protection, authentication-aware navigation, messages, and server-rendered data.
- Updated category product cards to include the reference-style Buy and Favourite actions while retaining Django's add-to-cart action.
- Matched checkout markup to the reference stylesheet's selectors and payment option layout, while retaining Django's existing checkout POST fields and validation flow.
- Added the missing `shopping/add_favourite.html` template for the existing Django view.
- Removed the accidental red debug outline from `macbook.css`.
- Retained the Django-specific responsive category grid and full-bleed hero adaptations needed for server-rendered products.

## Backend preservation
No Django models, migrations, views, URL configurations, authentication logic, or database files were intentionally changed.

## Validation
The ZIP was inspected and template/CSS structure was checked. `python manage.py check` could not run in this environment because Django is not installed in the execution runtime (`ModuleNotFoundError: django`). Install the packages from `requirements.txt`, then run:

```bash
python manage.py check
python manage.py test
```
