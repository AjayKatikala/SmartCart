# SmartCart — Django E-commerce

A runnable full-stack e-commerce project by **Katikala Ajay**: product browsing/search,
user registration & login, cart, mock checkout, order history, stock handling, Django Admin,
and JSON REST-style API endpoints. Built with Python, Django, SQL (SQLite locally; the ORM
works unchanged with MySQL/PostgreSQL), HTML, CSS and JavaScript.

## Storefront UI

The frontend is hand-written HTML/CSS/JavaScript — no frameworks, no CDNs, no hotlinked
images. Every product illustration is a local SVG in `static/img/products/` (mapped by
product slug via `Product.image_path`, with a generic fallback image).

- Sticky header with brand, search, cart badge (live item count), orders and auth links;
  collapsible mobile menu
- Hero section with headline, calls to action and store stats, plus a trust-badge row
- Category filter chips and instant client-side search filtering (in addition to the
  server-side `?q=` search)
- Product grid cards with hover lift, discount/stock badges, star ratings (labelled demo),
  price with struck-through list price (MRP) and savings
- Product detail pages with breadcrumbs, highlights, stock states and related products
- Cart with thumbnails, order summary and a free-delivery progress bar
- Checkout with a steps indicator and a clearly labelled **mock payment** panel
- Order history with status pills and a delivery-progress tracker
- Toast notifications for Django messages, scroll-reveal animations, back-to-top button
- Fully responsive (mobile nav/search stacking), accessible labels and focus states,
  and `prefers-reduced-motion` support

> Screenshots: add storefront screenshots here (home, product detail, cart, mobile)
> when publishing — e.g. `docs/screenshots/smartcart-home.png`.

## Run locally
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   |   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```
Open http://127.0.0.1:8000/ — register, add a product to the cart, checkout (mock payment), view orders.
`seed_demo` creates an 8-product demo catalogue (headphones, Python book, smart watch,
laptop stand, mechanical keyboard, wireless mouse, backpack, desk lamp).

Admin (optional): `python manage.py createsuperuser`, then http://127.0.0.1:8000/admin/

## API
- `GET /api/products/` — list products as JSON
- `GET /api/products/<slug>/` — one product as JSON

## Tests
```bash
python manage.py test
python manage.py check
```

## Project structure
- `store/models.py` — Product, CartItem, Order, OrderItem (SQL tables via Django ORM);
  display helpers (`image_path`, `mrp`, `discount_percent`, demo `rating`, `features`)
  are model properties, so no extra tables or migrations are needed
- `store/views.py` — browsing, auth, cart, checkout (atomic transaction), orders, API
- `store/context_processors.py` — cart item count for the header badge
- `templates/` — base layout plus storefront, cart, checkout, orders and auth pages
- `static/css/style.css`, `static/js/app.js` — storefront styling and behaviour
  (mobile nav, live search filter, toasts, scroll reveal, back-to-top)
- `static/img/` — local SVG hero and per-product illustrations
- `store/management/commands/seed_demo.py` — demo catalogue

## Notes / next steps
Checkout is a **mock payment** for demo purposes; ratings, list prices (MRP), delivery
and returns copy are illustrative. Production would integrate a payment gateway
(e.g. Razorpay/Stripe), verify webhooks, add a real reviews table, move secrets to
environment variables, set `DEBUG=False`, and use MySQL/PostgreSQL.
