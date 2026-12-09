# Kaptron Fresh image rendering fix — 09 Dec 2026

- Rebuilt the cut-cauliflower image on the same near-white (#fafbf8) studio background used by the other catalogue renders.
- Reduced and centered the cauliflower bowl so it sits fully within its product-image frame.
- Updated the homepage top-five cauliflower card to use the same clean render asset and display the full label below the image.
- Reworked the shelled-peas image to show a larger bowl of individual matar dane, without whole pea pods as the product subject.
- Explicitly mapped the Ready to Cook peas SKU to `/static/render-peas.webp` rather than the crop-image fallback; added cache-busting to catalogue and homepage image URLs.
- Added fixed image-frame sizing and containment rules to prevent product images from overlapping their names.
