# PureVeggies homepage and search update — 8 Dec 2026

## Homepage
- Reworked the homepage hero to show the requested headline and supporting line, with the existing PureVeggies produce photograph on the right.
- Kept the two primary calls to action: Shop vegetables and Explore subscriptions.
- Replaced the previous trust-card content with Next-day delivery, Farm-fresh quality and Mandi pricing.
- Added an All vegetables link, followed by six popular vegetable shortcuts, and a Ready to Cook link at the end.
- Disabled the animated Three.js crate overlay on the homepage so it does not cover the selected hero photograph.

## Search
- Added live matching suggestions to the header search field.
- Enter now opens the catalogue filtered by the entered search term.
- Product shortcuts from the homepage open the catalogue filtered to that vegetable.
- Flask catalogue filtering now reads the `q` query parameter and shows a no-results message when nothing matches.
- The catalogue's own search field remains available for in-page filtering.

## Checks
- `python -m py_compile app.py` passed.
- Extracted storefront JavaScript passed `node --check`.
- Automated content/search assertions passed.
- Full Flask request smoke test could not run in this build environment because Flask's Werkzeug dependency is not installed here. Run using the project's `run_windows.bat` after extracting on Windows.
