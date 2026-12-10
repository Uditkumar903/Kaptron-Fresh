# Google Maps share-link only delivery details

- Removed current-location/GPS buttons and capture logic from the customer checkout flow.
- Removed the embedded map/pin-adjustment modal, its Leaflet assets, and map picker CSS/JavaScript.
- Removed the “Select location on Google Maps” launcher. Customers now use Google Maps themselves and paste only the Share link.
- Added one required **Google Maps share link** field to standard checkout (used by fresh vegetables, ready-to-cook items, offer products and bulk-deal products because they share the same cart checkout).
- Added the same required field to subscription checkout.
- Client-side and server-side validation now require the share link.
- Checkout and subscription records retain the submitted Google Maps URL in their order/subscription notes for the fulfilment team.
- Existing address, PIN code, payment, cart and subscription details remain in place.
- No Maps API key or mapping SDK is required.
