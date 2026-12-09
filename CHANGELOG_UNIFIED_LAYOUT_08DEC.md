# PureVeggies unified storefront layout — 8 Dec 2026

- Removed the narrow 1180px content constraint from the shared storefront canvas and header; all routes now use the same responsive, near-full-width page gutters.
- Standardised Fresh Vegetables and Ready to Cook hero banners to the homepage hero's green palette, rounded corners, border, shadow, typography, height, padding and image treatment.
- Standardised compact secondary-page hero banners (including subscriptions, updates and about) so they use the same visual component language instead of a visibly different banner treatment.
- Aligned catalogue heading/search and product grid to the shared page canvas.
- Kept existing Flask routes, catalogue data, cart, subscription and admin logic unchanged.

Validation: `python -m py_compile app.py` and `node --check` on the inline storefront JavaScript passed. Full interactive browser QA was not available in this build environment.
