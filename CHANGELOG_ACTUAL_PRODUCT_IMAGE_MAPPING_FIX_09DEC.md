# Actual product image mapping fix — 09 Dec 2026

Root causes found in the previous package:
- The peas SKU existed in the catalogue, but `peas` was missing from the `image_ids` allowlist. The template therefore requested `/static/render-peas.webp`, which does not exist. The actual available image is `crop-peas.webp`.
- The product catalogue image URLs had no cache-busting version for crop images, so browsers could continue displaying older images under the same URL.
- The homepage top-five cauliflower preview used a separate image reference rather than the cut-cauliflower catalogue image.

Fixes:
- Added `peas` to the product image allowlist so its card uses `/static/crop-peas.webp`.
- Added a new version query string to product image URLs to force browsers to request the updated files.
- Updated homepage cauliflower preview to use the exact cut-floret asset `/static/crop-cauliflower.webp` with cache-busting.
- Kept the green-only capsicum asset mapped through `/static/crop-capsicum.webp` and versioned the URL too.
