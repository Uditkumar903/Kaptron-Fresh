# PureVeggies basic business updates — 8 Dec 2026

- Free delivery threshold changed to ₹99. A one-time settings migration changes the previous default ₹499 to ₹99 while preserving any later admin-configured threshold.
- Customer-facing delivery promise: next day, 8:00–11:00 AM for orders placed before 5:00 PM; later orders are scheduled for the following available delivery day.
- Delivery preference modal now asks for area/locality, six-digit PIN and nearby landmark, and saves these details in browser local storage.
- Checkout and subscription Step 4 include a nearby-landmark field. Checkout supports the existing Google Maps link/location coordinate workflow; subscription Maps links are retained with the subscription note.
- Standard subscription baskets: Main Essentials ₹149 (2 kg potato, 1 kg onion, 1 kg tomato), Fresh Salad ₹199, Everyday Mix ₹299.
- Subscription frequency plans: weekly (4 deliveries / 0%), twice weekly (8 / 5%), thrice weekly (12 / 10%), daily (28 / 15%). Three-day schedules validate distinct weekdays.
- Custom subscription basket minimum changed to ₹149.
- Added 18 individual product image assets from a generated photorealistic studio-rendered vegetable/prepared-produce sheet; product cards use fitted image assets with fallback icons.
- Flask storefront now injects a session-bound CSRF token into the HTML used by dynamically submitted subscription and lead forms.

Validation: Python compilation, inline JavaScript syntax checks, image asset presence, and ZIP integrity. Full Flask test-client/browser validation could not run in this environment because Werkzeug/Flask dependencies are not installed here.
