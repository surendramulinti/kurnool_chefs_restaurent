# Kurnool Chefs Family Restaurant – Django Website

A Django restaurant website starter with menu browsing/search/filtering, session-based cart, pickup order requests, WhatsApp follow-up link, lead capture with consent, feedback, loyalty lookup, QR menu endpoint, image gallery model, daily specials, and Django admin management.

## 1. Requirements
- Python 3.10+
- VS Code (or another editor)
- PostgreSQL for production (SQLite is used automatically for local development when `DATABASE_URL` is empty)

## 2. Setup on Windows
```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
# Existing included database admin username is `surendra`.
# If needed, reset its password with: python manage.py changepassword surendra
# For a fresh database only, create an administrator with: python manage.py createsuperuser
python manage.py runserver
```
Open `http://127.0.0.1:8000/` and admin at `http://127.0.0.1:8000/admin/`. The included database has an administrator username `surendra`. If you do not know its password, run `python manage.py changepassword surendra` after installing requirements.

## 3. First-time admin setup
1. Sign in at `/admin/` using the existing administrator account.
2. Review the supplied categories (e.g. Biryani, Roti, Chinese Fried Rice, Veg Starters, Chicken Dry, Chicken Curry, Mutton, Fish, Prawns, Kamju); add or edit categories as needed.
3. Review the seeded menu items. Every one of the 146 supplied menu records is already mapped to its own separately cropped food photograph from the four uploaded menu cards. An admin-uploaded image for an item takes priority over the mapped reference crop.
4. Enter verified prices. For uncertain handwritten prices, leave Price blank and tick `Price needs verification`.
5. Edit the existing Restaurant Settings row to verify phone numbers, WhatsApp number, rating, address and hours.
6. Add Today's Special and gallery images.
7. Create LoyaltyCustomer records only after customer registration/consent and staff verification.

The included `db.sqlite3` now contains the original admin and restaurant-settings records plus the supplied starter catalogue (15 categories and 146 menu items). On a fresh database, run `python manage.py migrate` and then `python manage.py seed_restaurant_menu`. The seed command is idempotent: it adds missing entries without replacing existing menu records or changing restaurant settings. Review every price marked for verification before enabling those items for orders.

## 4. PostgreSQL
Create a PostgreSQL database and set `DATABASE_URL` in `.env`, for example:
`postgresql://dbuser:dbpassword@localhost:5432/kurnool_chefs`
Keep credentials private. Do not commit `.env`.

## 5. Render deployment outline
- Push this folder to a private Git repository.
- Create a PostgreSQL database on your hosting provider.
- Create a Web Service with build command: `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate`
- Start command: `gunicorn config.wsgi:application`
- Set `SECRET_KEY`, `DEBUG=False`, `ALLOWED_HOSTS`, `DATABASE_URL`, `SITE_URL`, and `WHATSAPP_NUMBER`.
- Configure persistent media storage. If all three Cloudinary credentials are supplied, the project automatically uses Cloudinary for uploaded media; otherwise it uses local MEDIA_ROOT storage (not persistent on ephemeral hosts).

## 6. WhatsApp
This project generates an official `wa.me` click-to-chat link. It does not send or confirm orders automatically. The restaurant must confirm each pickup request. Automated campaigns require a separately configured WhatsApp Business Platform provider, approved templates and consent records; no API credentials are included.

## 7. Important verification before launch
- Confirm all contact numbers and WhatsApp number with the restaurant.
- Confirm free delivery, catering, Halal and cooking-oil claims before publishing.
- The supplied Google rating/review count are displayed as editable reference data, not live Google data.
- Menu names and prices should be checked against the supplied menu photographs. All 146 existing menu records have matching food-photo crops; unclear prices remain flagged for verification.
- Do not add invented Google reviews or testimonials.
- The loyalty model stores order counts and reward totals; staff must validate qualifying orders and redemptions. Configure the exact free-meal eligibility policy with the restaurant before enabling rewards.

## 8. Current implementation scope
Working now: core Django site, menu filtering/search, cart UI, server-side price lookup and order request storage, admin CRUD, lead consent capture, unsubscribe, feedback upload, QR image endpoint, daily special model/display, gallery model/admin upload, contact/map links, loyalty profile lookup.

Still requires business credentials/content or additional implementation before production: automated WhatsApp Business API campaigns, payment processing (not included), PDF QR export, customer account login, full loyalty redemption audit trail, exit-intent/10-second popup, Google Business Profile review link verification, and broader end-to-end tests. These are deliberately not represented as completed features.


## 9. Food images and menu management
- The four supplied menu-card images have been used as the image source. Each tile photo was extracted into an individual WebP image under `static/restaurant/food/catalog/`.
- `restaurant/menu_image_map.json` maps all 146 existing database menu items to a distinct numbered crop from the correct reference card. All 146 mappings were checked for a matching image file.
- Admin-uploaded photos still take priority over the mapped reference crop.
- The homepage hero uses a steaming biryani photograph; the small top-left brand logo is retained as requested.
- The fixed bottom cart strip has been removed. The header cart, cart page, add-to-cart and checkout flow remain in place.
- No menu price is inferred from a photograph; verify prices in Admin before making items orderable.

## 10. Production security
Set a unique `SECRET_KEY`, `DEBUG=False`, and a comma-separated `ALLOWED_HOSTS` value before deployment. HTTPS redirects, secure cookies, HSTS and security headers are enabled when `DEBUG=False`; set `SECURE_SSL_REDIRECT=False` only when TLS is terminated elsewhere and the deployment is correctly configured. Configure a persistent media provider before relying on admin-uploaded photos in an ephemeral host.


## Recent visual refresh
- Restaurant branding updated to Kurnool Chefs Family Restaurant.
- Homepage hero image replaced with a steaming biryani photograph; top-left logo retained.
- All 146 existing menu items mapped to their own matching food-photo crop from the four uploaded reference cards.
- Dedicated `/cart/` screen; the fixed bottom cart strip is removed while cart and checkout functions remain.
- Pickup requests remain manual-confirmation only; no online payment is integrated.
- WhatsApp contact: +91 83672 84637.

## Supplied menu-sheet food photos

The menu now uses the individual dish photos extracted from the four supplied menu sheets. The curated mapping is in `restaurant/menu_image_map.json`, and the 155 extracted image files are in `static/restaurant/food/catalog/`. The menu view resolves the dish name against this mapping before considering an older uploaded image, so an old shared upload cannot override the matching catalog photo. All 146 menu items in the bundled database have a distinct mapped catalog image.

After replacing/updating this project, run:

```powershell
python manage.py collectstatic --noinput
python manage.py runserver
```

If you use an existing local copy of this project, replace it with this updated folder (or copy the updated `restaurant/views.py`, `restaurant/tests.py`, `restaurant/menu_image_map.json`, and `static/restaurant/food/catalog/` into it), then hard-refresh the browser with `Ctrl + F5`.
