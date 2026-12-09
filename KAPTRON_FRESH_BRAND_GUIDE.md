# KAPTRON FRESH — Brand Identity & Website Rebrand

## Brand decision
**Consumer brand:** Kaptron Fresh  
**Brand relationship:** A consumer brand by Kaptron  
**Primary tagline:** Freshness, delivered daily.  
**Supporting line:** Carefully selected vegetables. Clear prices. Convenient local delivery.

Kaptron Fresh is the customer-facing retail identity. Kaptron remains the parent/business identity; Kaptron Plastics & Metals should retain its own industrial identity and should not be visually merged with the grocery storefront.

## Positioning
A dependable, modern neighbourhood fresh-produce brand, launching in Zirakpur. The experience should communicate freshness, clarity, convenience and fair value without making unsupported claims about organic certification, farm ownership or sourcing guarantees.

## Logo system
- Primary horizontal lockup: `static/kaptron-fresh-logo.svg`
- Compact browser mark: `static/kaptron-fresh-favicon.svg`
- Use the horizontal lockup on light backgrounds.
- Keep clear space around the mark equal to the height of the leaf symbol.
- Do not stretch, recolour, add shadows, or place it over busy photography.
- The symbol is a two-leaf mark; the wordmark is a bold uppercase KAPTRON with a spaced FRESH descriptor.

## Colour palette
| Token | Hex | Use |
|---|---|---|
| Kaptron Forest | `#123D2B` | Main wordmark, headings, primary navigation, deep backgrounds |
| Fresh Green | `#2F7D4A` | Primary actions, links, selected states |
| Leaf Green | `#78B957` | Small highlights and freshness accents |
| Warm Ivory | `#F7F7F0` | Main page background |
| Soft Sage | `#EDF4E8` | Cards, chips and secondary surfaces |
| Ink | `#1C2B22` | Main body text |
| Muted Sage | `#667168` | Secondary text |
| Border | `#E2E9DD` | Card and input borders |

## Typography
Use the existing system/Inter-style sans-serif stack. Headings are bold with tight tracking; body copy is calm and readable. Product prices should remain prominent and easy to scan. Avoid decorative display fonts.

## Photography
- Use realistic, clean studio produce photography with natural textures.
- Keep product images uncropped (`object-fit: contain`) and consistently framed.
- Prefer warm ivory backgrounds, soft natural shadows and accurate vegetable colours.
- Hero photography should not contain the old PureVeggies name or any embedded pseudo-logo.
- Do not use cartoon vegetables, clip-art, or low-resolution stock collages.

## Voice and copy
- Warm, direct, transparent and locally useful.
- Say what the customer gets, how much it costs and when it arrives.
- Preferred words: fresh, carefully selected, everyday, clear prices, convenient, local delivery.
- Avoid unsupported superlatives such as “India's freshest” or “100% organic”.

## Website implementation
- All customer-facing pages should share one header, footer, logo, palette and typography system.
- Keep existing Flask routes, database, cart storage keys and checkout logic.
- Preserve the existing `pureveggies_*` localStorage keys during the transition so returning customers do not lose saved carts or preferences.
- The database business display setting is migrated from the old default label to Kaptron Fresh only when it still equals the old default; customised values are preserved.
- The old UPI payment handle is deliberately not changed. Confirm the new business UPI ID with the bank/payment provider before changing payment configuration or QR generation.

## Pre-launch brand checks
1. Search and clear the proposed brand name/logo for trademark conflicts in relevant classes and markets.
2. Secure a matching domain and social handles after availability checks.
3. Confirm legal entity name, invoice/GST display requirements and business correspondence details.
4. Confirm the new UPI display name/handle with the payment provider; do not assume the old handle is transferable.
5. Update packaging, delivery labels, WhatsApp templates, email/SMS sender names and printed materials.
6. Replace the privacy notice and terms with approved final versions before public launch.
