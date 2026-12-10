# Google Maps share-link location selection

- Added a **Select location on Google Maps** button to checkout and subscription address forms.
- The button opens Google Maps in a new tab/app, prefilled with the customer's entered address or GPS coordinates when available.
- Added customer instructions: drop a pin at the house/society entrance, use Share → Copy link, return to Kaptron Fresh and paste the link.
- Kept the existing Google Maps share-link field and order/subscription submission payloads.
- Simplified GPS capture so it records coordinates directly without opening the old embedded map.
- No Google Maps API key, billing setup or map SDK integration is required for this flow.
