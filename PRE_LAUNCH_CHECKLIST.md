# PureVeggies — pre-launch acceptance checklist

This checklist separates what the current Flask project implements from what must be configured or tested on the actual Windows development machine and production host.

## Customer journey
- [ ] Open the home page; confirm hero, product images, navigation and delivery selector render.
- [ ] Open Vegetables and Ready to Cook; search products and check all product images.
- [ ] Add, increment, decrement and remove products; refresh and confirm the browser-local cart remains.
- [ ] Save and unsave a product; refresh and confirm the saved state remains on the same browser.
- [ ] Confirm cart subtotal, delivery fee and free-delivery threshold match Admin → Settings.
- [ ] Try an invalid phone number, missing PIN, invalid PIN and valid order details. Checkout and subscription requests require a valid 6-digit PIN.
- [ ] Test UPI QR generation with a real UPI ID; confirm the amount and payee are correct. Verify receipt manually.
- [ ] Test COD order placement and the order confirmation page.
- [ ] Test subscription estimates for all frequencies and standard/custom fresh baskets; verify two different days for twice-weekly.
- [ ] Confirm Ready to Cook products are not included in custom subscriptions.
- [ ] Verify customer OTP with Twilio test credentials; local demo OTP is only for development.
- [ ] Confirm welcome offer requires the same verified phone and is only applied to that phone's first order.
- [ ] Check the site on a narrow mobile viewport and a desktop viewport.

## Admin and operations
- [ ] Visit `/admin` while signed out; confirm redirect to admin login.
- [ ] Sign in; confirm dashboard, insights, settings and route planner work.
- [ ] Try changing order status/payment and subscription status/payment.
- [ ] Confirm invalid CSRF form submissions are rejected and refreshed forms work. Confirm admin logout uses POST.
- [ ] Enter the real dispatch depot address and verify its map pin before route planning.
- [ ] Test routes with real customer delivery pins; review Google Maps route before dispatch.
- [ ] Replace demo prices and enter actual procurement costs before using profit estimates.
- [ ] Confirm delivery fee, free-delivery threshold, UPI ID and business name.

## Production requirements — do not skip
- [ ] Use a unique, strong `SECRET_KEY` and `ADMIN_PASSWORD`; the local launcher uses a development-only password and must not be used on a public server.
- [ ] Set `OTP_DEMO_MODE=0` and configure a real SMS provider (Twilio credentials) before customer login is exposed publicly.
- [ ] Set `APP_ENV=production`, serve behind HTTPS and set `COOKIE_SECURE=1`; startup now refuses production with a missing/weak secret, default admin password or insecure cookie setting. Set `TRUST_PROXY=1` only when running behind one correctly configured trusted reverse proxy (for example, Nginx); otherwise leave it disabled.
- [ ] Use a production WSGI server and a persistent database with automated backups. The current starter uses SQLite and is not configured for multi-instance scaling.
- [ ] Configure a payment gateway and verified webhooks if automatic payment confirmation is required. Current UPI QR is manual verification only.
- [ ] Add actual stock management, out-of-stock handling and order cut-off/delivery-slot rules before accepting volume.
- [ ] Configure delivery serviceability PIN codes; the current saved delivery selector is a customer preference, not a server-side serviceability check.
- [ ] Complete privacy notice, terms, cancellation/refund policy, business contact details and data retention process.
- [ ] Do not sell ready-to-cook products until preparation hygiene, food-grade packaging, cold chain, shelf-life validation and applicable food-safety compliance are ready.

## Current known limitations
- Customer cart and saved items use browser local storage; they are not synchronized between devices.
- Subscription requests are manually confirmed; recurring billing, automatic future-order generation and customer pause/skip controls are not implemented.
- Route planning uses a public road-matrix service when available, otherwise an approximate straight-line fallback. It does not account for live traffic, vehicle capacity or customer delivery time windows.
- UPI payment status is manually verified by the admin.
- Product prices are sample values. Profit estimates are not reliable until real item-level costs and operating expenses are entered.

## Engineering hardening applied in this review
- OTP requests are throttled by phone number and source IP; verification remains limited to five attempts per code.
- Admin password attempts are rate-limited and temporarily locked after repeated failures.
- Admin logout is a CSRF-protected POST action rather than a state-changing GET link.
- Admin pages are marked no-store and common browser security headers are added.
- Subscription confirmation references use a longer random identifier to make guessing substantially harder.
- Customer-supplied Google Maps URLs are no longer fetched server-side; this avoids unsafe server-side URL fetching. Full coordinate links and browser GPS remain the supported location methods.
- Checkout and subscription requests now require a valid six-digit delivery PIN.
- Today's sales exclude cancelled orders.
