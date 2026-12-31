# SmartCart — Interview Explanation (read this, then explain in your own words)

**30-second pitch:** "SmartCart is a full-stack e-commerce app I built with Django and SQL.
Users can register, browse and search products, add items to a cart, check out, and see
their order history. It also exposes JSON API endpoints for products."

**How it flows:** Browser → `store/urls.py` routes the URL → a view in `store/views.py`
queries models (`Product`, `CartItem`, `Order`, `OrderItem`) through the Django ORM (SQL)
→ renders an HTML template with CSS/JS, or returns JSON for `/api/products/`.

**Key decisions to mention:**
- Cart is stored per-user in the database (`unique_together` on user+product), not in cookies.
- Checkout runs inside `transaction.atomic()` so order creation, stock reduction and cart
  clearing either all succeed or all roll back — no half-placed orders.
- `unit_price` is copied onto `OrderItem` so old orders keep the price paid even if the
  product price changes later.
- Login is required for cart/checkout (`@login_required`); CSRF tokens protect POST forms.
- Payment is mocked; in production I'd integrate Razorpay/Stripe and verify webhooks
  before marking an order paid.

**Frontend talking points:**
- No frontend framework or CDN: semantic HTML templates extending one `base.html`,
  a single hand-written stylesheet (CSS variables, grid/flex layouts, responsive
  breakpoints, `prefers-reduced-motion`) and vanilla JavaScript.
- Product images are local SVGs mapped by slug (`Product.image_path`) with an
  `onerror` fallback to a generic illustration — nothing is hotlinked, so the
  storefront works fully offline.
- Display values like list price (MRP), discount %, demo rating and highlights are
  model *properties*, not database columns — the UI got richer without a migration.
  Ratings are deterministic per slug and labelled "demo" until a reviews table exists.
- A context processor supplies the cart count, so the header badge is correct on
  every page without each view passing it manually.
- Search works twice: server-side (`?q=` with `Q` objects across name/description/
  category) for shareable URLs, plus instant client-side filtering of the cards
  already on the page.
- Accessibility basics: skip link, labelled controls, visible focus states,
  `aria-live` toasts for Django messages, and a mobile menu with `aria-expanded`.

**Likely questions:** What is the ORM? (Maps Python classes to SQL tables.)
Why SQLite locally? (Zero setup; same code runs on MySQL/PostgreSQL by changing settings.)
How do you prevent overselling? (Stock is checked at add-to-cart and again at checkout.)
Why no React? (Django templates + progressive-enhancement JS keep it fast and simple;
the JSON API is there if a SPA frontend is ever needed.)
