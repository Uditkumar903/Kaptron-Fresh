# Kaptron Fresh — Offers & Bulk Deals

## Customer navigation
- Fresh Vegetables and Ready to Cook are separate header links.
- Offers is a separate landing page at `/offers`.
- Bulk Deals is a separate landing page at `/bulk-deals`.
- `/updates` remains available for the customer updates / callback form.

## Current campaign examples
These are editable launch examples, not supplier-confirmed cost or margin recommendations:

| Campaign | Pack | Regular value | Deal price |
|---|---:|---:|---:|
| Potato stock clearance | 1 kg | ₹25 | ₹10 |
| Potato bulk pack | 5 kg | ₹125 | ₹100 |
| Tomato bulk pack | 5 kg | ₹250 | ₹200 |

Regular values are calculated from the current standard catalogue prices (potato ₹50 / 2 kg; tomato ₹25 / 500 g).

## How to change a campaign
In `templates/gemini_storefront.html`, edit the `DEAL_PRODUCTS` array:
- Set `active: false` to hide a deal from the public page.
- Change `price` to change the advertised sale price.
- Change `normalPrice` to change the crossed-out reference price.
- Change `pack` and the card copy if the pack size changes.

Keep the matching server-side SKU prices in `app.py` under `PM.update()` in sync with the storefront values. The server-side values are authoritative at checkout.

## Important before launch
- Confirm stock availability, supplier cost and gross margin before activating any clearance price.
- Confirm whether the first-order ₹50 offer can be combined with campaign prices; the checkout currently applies the first-order offer according to its existing eligibility logic.
- The ₹200 tomato 5 kg deal is a proposed example price because no exact tomato deal price was specified. Adjust it after checking procurement cost and desired margin.
