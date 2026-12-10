# Visible Interactive Delivery Map — 10 Dec 2026

- Fixed the missing delivery-map modal styling that left the Leaflet map without a visible modal backdrop and an explicit map height.
- Added a full-screen mobile map experience and a large desktop map dialog.
- Added a visible "Live interactive map" label and a "Find my location" control inside the map.
- Kept Leaflet/OpenStreetMap street tiles, zoom controls, tap-to-place pin, draggable marker, GPS accuracy circle, and explicit confirmation.
- Added repeated Leaflet size invalidation after the hidden modal becomes visible so tiles render at the correct dimensions.
- Added a retry/fallback message for unavailable map libraries or blocked map tiles.
- Preserved existing checkout/subscription coordinate fields and the saved Google Maps link workflow.

Note: The map is an interactive street map, not live vehicle tracking or a live traffic feed. Map tiles require an internet connection and access to the OpenStreetMap tile service.
