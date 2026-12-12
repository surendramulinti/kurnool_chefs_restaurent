# Kurnool Chefs Django project — updated build

## What changed
- Reworked the home page to show the restaurant brand, dish categories, item highlights, a specials carousel, a location map and directions.
- Reworked the full menu so every dish is shown as an individual card with a food photograph selected by category (the supplied menu-card photographs are not used as dish photos).
- Kept the supplied menu prices already stored in the included SQLite database. Items whose handwritten prices could not be confidently read remain flagged for confirmation and are not enabled for cart ordering until an admin confirms the price.
- Added a WhatsApp delivery action that sends the selected cart lines and total to the restaurant WhatsApp number for confirmation.
- Kept the existing Django models, migrations, admin registrations and database records. No schema migration was added and the included `db.sqlite3` was not modified by the website-template changes.

## Run locally (Windows PowerShell)
```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open `http://127.0.0.1:8000/` and the admin at `http://127.0.0.1:8000/admin/`.

## Manage the menu and offers
- Menu item names, prices, availability, category and popularity: Admin → Menu items.
- Special slider cards: Admin → Daily specials. Add a name, description, regular price, optional offer price, image, start/end dates and active status. The home page displays active specials within their date window.
- Restaurant address and WhatsApp number: Admin → Restaurant settings.

The menu seed command is idempotent and preserves existing records:
```powershell
python manage.py seed_restaurant_menu
```
Do not use `flush`, delete `db.sqlite3`, or replace the database with an empty database when updating an existing installation. Back up the live database before deploying changes.
