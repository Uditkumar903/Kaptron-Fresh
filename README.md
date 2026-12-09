# Kaptron Fresh Full-Stack Storefront

## Run on Windows
1. Extract the ZIP.
2. Open the `pureveggies_fullstack` folder.
3. Double-click `run_windows.bat`.
4. Keep the black Command Prompt window open.
5. Open http://127.0.0.1:5000 in your browser.

Admin: http://127.0.0.1:5000/admin/login  
Local demo password: `change-me-now` (change this before real use by setting `ADMIN_PASSWORD`).

## Included customer features
- Fresh vegetable shop with working + / − cart controls.
- **Three clear shopping sections:** Vegetables, Ready to Cook, and Subscription & Save.
- **Subscription standard baskets:** Main Essentials (potato, onion and tomato), Fresh Salad (salad vegetables), and Everyday Mix (potato, onion, tomato, two additional vegetables and cucumber for salad).
- **Custom subscription basket:** customers build a fresh-vegetable basket from their preferred products and quantities. Ready-to-cook products remain in their own separate section and are not included in subscriptions in this version.
- **Ready-to-cook catalogue preview:** peeled garlic, peeled onion, diced onion, grated ginger, mixed chopped vegetables and chopped capsicum.
- **Subscriptions:** choose a standard or custom basket and request daily (28 deliveries), weekly (4 deliveries) or twice-weekly (8 deliveries) delivery over four weeks.
- Subscription plan discounts in this demo: weekly 0%, twice weekly 5%, daily 10%. These are example settings and should be reviewed against actual margins.
- **Transparent price estimator:** basket selection, delivery frequency, 4-week subtotal, discount amount, final 4-week total and savings update immediately, before the customer enters personal details. Prices are sample estimates.
- Subscription requests include preferred start date, delivery day(s), recipient details and address.
- Checkout with customer details, delivery address, PIN code and payment method.
- Optional current-location sharing, plus a Google Maps delivery-pin workflow for ordering for someone at a different address.
- Admin dashboard lists orders and subscription requests. Admin can update subscription status (Pending, Confirmed, Active, Paused, Completed, Cancelled) and payment status.
- Order-specific UPI QR (manual payment verification) and COD.

## Important demo pricing and subscription behaviour
All vegetable, ready-to-cook and standard-basket prices in this starter are **sample testing prices**, not validated selling prices. Update them in `app.py` after calculating procurement, wastage, labour, packaging, cold-chain, delivery and margin costs.

A subscription is currently a **four-week request for manual confirmation**. The displayed monthly estimate is calculated as a 28-day/four-week cycle (weekly 4 deliveries, twice weekly 8, daily 28). It does not automatically debit a customer, charge a recurring payment, or automatically create and dispatch each future delivery. The admin must confirm the dates, collect/verify payment and manage fulfilment. Pause status is available to the admin; a customer self-service pause/skip portal and automated delivery generation are not yet included.

The ready-to-cook section is a catalogue preview only. Do not accept orders for peeled/chopped products until the processing area, hygiene controls, food-grade packaging, refrigeration/cold chain, shelf-life validation and applicable food-safety requirements are ready.

## Choosing a delivery location on Google Maps
1. Enter the recipient's delivery/home address in the address field.
2. Click **Open Google Maps to choose delivery point**.
3. In Google Maps, select the exact home/building pin, use **Share → Copy link**.
4. Return to checkout, paste the link into **Paste the Google Maps Share link for the delivery location**, then click **Use this map link**.
5. Place the order. The selected coordinates are stored and shown in the admin order row.

If the Google Maps share URL is a short link, the server attempts to resolve it when the order is submitted. This requires an internet connection. Keep the typed address as well. If a link cannot be resolved, the order can still be placed with the typed address, but the route planner may need to geocode it.

## Temporary dispatch depot for route testing
The Settings page is prefilled with:

`Kaptron Plastics And Metals, Bhagwan Pur, opposite Hansa Industrial Park, Dera Bassi, Punjab 140507, India`

If depot latitude/longitude are blank, the route planner attempts to geocode this address on the first route request and saves the coordinates. Verify the resulting pin in Google Maps before relying on it. If geocoding cannot find it, enter the exact coordinates manually in Admin → Settings.

## Route planner limitations
- Supports up to 10 selected orders per route.
- Uses an OSRM road-time matrix when the public demo service is available. If unavailable, it clearly labels the straight-line fallback as approximate.
- Builds an initial nearest-next-stop route and improves it with 2-opt. This is a practical heuristic, not a guarantee of the globally best route.
- Current estimate runs from the depot through the selected stops and does not include a return to the depot.
- No live traffic, driver capacity, delivery time windows, parking, or building access constraints are modelled. Review the route in Google Maps before dispatch.

## Before launch
- Change the admin password and Flask secret key.
- Set your actual UPI ID and verify the dispatch depot pin in Admin → Settings.
- Replace sample product and basket prices in `app.py`.
- This is a local development server, not a public production deployment. Use HTTPS, a production WSGI server, secure secrets, backups and proper hosting before accepting public orders.
- UPI QR only starts a payment; the store must verify receipt manually. Automatic confirmation requires a payment gateway and secure webhook integration.

## Visitor analytics and customer leads (added 6 Dec 2026)
- Public pages show an optional analytics consent banner. Anonymous page and shopping events are recorded only after the visitor accepts analytics.
- Events include page views, positive add-to-cart clicks, checkout starts, subscription-page views, lead submissions and completed orders.
- Analytics use a random first-party browser ID after consent. The app does not perform fingerprinting, collect IP addresses for visitor identification, or silently request precise location.
- The homepage includes a voluntary callback/enquiry form. Name and phone are stored only when submitted with the required permission to be contacted about that enquiry. Promotional offers are a separate, optional unchecked choice.
- Admin → Visitor insights & leads shows opted-in anonymous analytics and submitted leads. Lead status can be changed to New, Contacted, Converted or Do not contact.
- `/privacy` contains a starter privacy summary and controls to enable/disable analytics. Replace the starter text with your complete business privacy notice and actual contact/grievance details before public launch.
- Analytics and lead data are stored in the same SQLite database (`pureveggies.db`). Back it up securely and restrict access to the admin dashboard.

Important: anonymous analytics cannot reveal the real name, phone number or home address of someone who only browses. A visitor becomes an identifiable lead only when they voluntarily submit their details. Do not use analytics events as a substitute for a clear privacy notice, valid consent, a retention policy or secure production hosting.

## Prototype storefront update (7 Dec 2026)
- Added dedicated navigation destinations for Vegetables, Ready to Cook, Subscription & Save, About Us, Updates & Launch Offers, and Admin Dashboard.
- Added a first-visit ₹50 welcome-offer phone capture. In this prototype it is not OTP-verified; the offer is applied at checkout only when the same phone number is used and that number has no previous order.
- The admin dashboard, analytics, order/subscription updates, settings and route planner are protected by the admin login. Admin form submissions include CSRF tokens. The local launcher uses demo credentials; replace them before deployment.
- Dashboard gross-profit figures are illustrative only: the prototype assumes 65% produce cost / 35% gross margin. It excludes labour, packaging, rent, fuel, wastage, taxes and other overheads. Replace with actual item-level purchase costs before relying on profitability figures.
- Checkout retains full name, phone, address, optional PIN, GPS sharing, and custom Google Maps delivery-pin link. No location is collected until the customer chooses to share it.
- Customer phone login uses OTP verification. The Windows local launcher enables a visible demo OTP for development only; configure Twilio credentials and set `OTP_DEMO_MODE=0` before public launch.

## Cart reliability and storefront refinement (7 Dec 2026)
- Product cards now use an explicit **Add to cart** action and quantity stepper.
- Cart state is stored under `pureveggies_cart_v1` in browser local storage and is shared between product pages and the dedicated `/cart` page on the same browser.
- Existing cart data under the legacy `pureveggies_cart` key is migrated on read where possible.
- Cart badge and product quantity controls refresh after cart updates.
- Product cards, navigation, and cart styling have been refined for a more premium grocery-store presentation.
- This is still a local prototype: browser-local carts are not synced between devices or browsers. Configure real product costs, delivery settings, security, and privacy details before public launch.


Cart page hotfix (7 Dec 2026): the cart page now receives its product catalogue as valid JSON generated by the Flask route. This corrects the malformed JavaScript product-data object that prevented saved cart items from rendering.


## 8 December 2026 — premium storefront visual refresh
- Refined the storefront navigation, catalogue banners, typography, spacing, product cards and responsive layouts to match the supplied Kaptron Fresh reference.
- Added original locally generated studio-style vegetable render assets under `static/render-*.webp` and a locally generated produce-crate hero image at `static/pureveggies-hero-studio.webp`.
- No external image URLs are used for these new assets.
- The product data, prices, cart, checkout, subscriptions and admin routes remain in the existing Flask application.

## Premium storefront refresh (8 Dec 2026)
- Reworked the storefront styling around the supplied Kaptron Fresh reference: cleaner white navigation, a wide produce-crate hero, compact category tiles, clearer product cards and consistent green accents.
- Updated the homepage headline, calls to action and delivery/quality benefit row.
- Uses the locally bundled original PureVeggies vegetable renders and prepared-vegetable imagery; no external image URLs are required for the storefront artwork.
- Responsive layouts adapt the category and product grids for tablets and phones. Existing Flask routes, cart JavaScript, checkout and subscription workflows are retained.


## Engineering hardening pass (8 Dec 2026)
- Fixed the homepage product-render context so the homepage can resolve its product image list.
- Protected the admin dashboard, analytics, order/subscription updates, settings and route planning behind the admin login.
- Added session cookie security defaults and CSRF tokens to browser form submissions.
- Added a short OTP resend cooldown and made demo OTP opt-in by environment variable; the local Windows launcher enables demo mode for development only.
- Validated Indian mobile numbers, optional PIN codes, and delivery-coordinate pairs at checkout and subscription submission.
- Kept ready-to-cook items out of custom subscription baskets.
- Added missing Capsicum and Broccoli catalogue entries to match homepage shortcuts; all listed prices remain sample values.
- Made product save-for-later hearts functional using browser-local storage.

This remains a development build, not a production-certified deployment. Install dependencies and run the app on the target Windows machine, then complete the manual acceptance checklist before launch. For production, configure a unique `SECRET_KEY`, strong `ADMIN_PASSWORD`, Twilio OTP, HTTPS (`COOKIE_SECURE=1`), persistent database backups, payment gateway webhooks, privacy/legal details and actual product/operating costs.


## Local admin access
The Windows launcher sets a development-only local admin password if `ADMIN_PASSWORD` is not already set. Change it for your own local use. Never deploy with the local launcher password, demo OTP mode, placeholder secret key, or non-HTTPS cookies.

## Engineering review
See `PRE_LAUNCH_CHECKLIST.md` for customer-journey tests, operations checks, production requirements, and the hardening changes applied. The project still requires live browser acceptance testing and production configuration before taking public orders.


## Gemini HTML storefront integration (8 Dec 2026)
- The supplied `pureveggies_zirakpur_complete_3d_storefront_admin_preview.html` is installed as `templates/gemini_storefront.html` and served at the Flask homepage (`/`).
- The Gemini storefront's product quantity controls now persist to the same `pureveggies_cart_v1` browser key used by the Flask cart page.
- Store navigation hands off to the existing Flask routes for catalogue, cart/checkout, subscriptions, updates/leads, privacy and admin. Orders, subscription requests, leads and admin actions continue to use the Flask application/database, rather than the HTML preview's in-memory sample records.
- The prototype's browser-only order/subscription/lead submission handlers and automatic welcome-offer popup were disabled as submission paths; customers are directed to the real Flask flows. The ₹50 offer must be claimed through the verified Flask account flow.
- The Gemini preview's own admin screens are not used as an authentication or data source. Use the protected Flask `/admin` routes.
- The HTML still includes illustrative sample product/basket data and preview-only UI elements. Flask prices and server-side validation are authoritative at checkout. Review product prices, legal/privacy content, ready-to-cook compliance and payment configuration before public launch.
