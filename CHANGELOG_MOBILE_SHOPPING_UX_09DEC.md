# Mobile shopping UX refinement — 9 Dec 2026

- Reworked mobile product cards into compact, consistent two-column shopping cards.
- Reduced image viewport height while preserving centered `object-fit: contain` product imagery.
- Rebalanced product name, pack size, price, Add to cart, and quantity controls to prevent overlap.
- Simplified mobile price suffix and compacted quantity steppers for narrow screens.
- Added consistent mobile spacing, typography, panel radii, form grids, cart/checkout stacking, and responsive navigation menu presentation.
- Removed inline image error/fallback injection from the product-card image markup to avoid stray fallback text beside successfully loaded product images.
- Kept desktop styles unchanged; mobile overrides are scoped to screens at or below 760px.
