# Kurnool Chefs Family Restaurant
Original Django source retained; static GitHub Pages website is in `docs/`.

## Enable GitHub Pages
Repository Settings → Pages → Deploy from a branch → `main` → `/docs` → Save.

Live URL: https://surendramulinti.github.io/kurnool_chefs_restaurent/

Static pages: `docs/index.html`, `docs/menu.html`, `docs/cart.html`.
Menu data is exported from the supplied SQLite database and limited to dishes with verified matching images. GitHub Pages cannot run Django, admin, database-backed checkout, feedback, loyalty or customer accounts. Cart orders are handed off through WhatsApp for confirmation.

The `.env`, Git history and `db.sqlite3` are intentionally excluded from this public-ready ZIP because they may contain secrets, account credentials and customer/order information. Set up a fresh local database for Django development. Rotate any credentials that may already have been published.
