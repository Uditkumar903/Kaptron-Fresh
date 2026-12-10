# Kaptron Fresh – Cart, Location & Reviews Update

## Changes
- Initialize the header cart badge on page load from the saved cart, so a populated cart no longer displays `Cart 0` after navigation or refresh.
- Replace the checkout's placeholder/fixed location coordinates with the browser Geolocation API.
- Add checkout latitude and longitude hidden fields and submit them with the order.
- Generate a Google Maps `q=latitude,longitude` link when GPS is captured; customers can still paste a Maps share link or coordinates manually.
- Add location permission, success, unsupported-browser and failure messages.
- Replace the review rating dropdown with a tap/click 1–5 star control, including a visible rating label and accessible radio semantics.
- Keep reviews and the review form together on the Feedback & Contact page. Public reviews continue to appear there after moderation/approval; pending reviews are not automatically published.

## Validation
- Python source syntax checked with `py_compile`.
- Inline JavaScript syntax checked with `node --check`.
- Confirmed checkout backend accepts latitude/longitude and parses supported Google Maps links without fetching customer-supplied URLs.
- ZIP archive integrity checked.
- A live Flask integration/browser test was not run in this environment because the extracted runtime dependencies (including Werkzeug) are not installed.
