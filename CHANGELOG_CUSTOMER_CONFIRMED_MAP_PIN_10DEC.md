# Customer-confirmed delivery map pin — 10 Dec 2026

- Added Leaflet/OpenStreetMap interactive delivery-location picker to checkout and subscription checkout.
- Current-location action now obtains a high-accuracy browser GPS estimate, displays its accuracy radius, and opens the map for customer verification.
- Customers can drag the marker or tap the map to place the pin at their house entrance or society gate.
- Confirmed coordinates are written to hidden form fields and a Google Maps URL.
- Manual coordinate links can be used to initialize the map when their coordinates are present in the URL.
- Checkout stores confirmed coordinates in the existing orders latitude/longitude columns and labels the geostatus as customer-confirmed.
- Subscription schema now migrates existing databases to add latitude, longitude and geostatus columns; new subscription requests save confirmed coordinates.
- Subscription confirmation and admin subscription table show a Google Maps link when coordinates are available.
- The map uses OpenStreetMap tiles through Leaflet and includes required attribution. No Google Maps API key is required.
