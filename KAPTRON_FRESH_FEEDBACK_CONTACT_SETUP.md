# Kaptron Fresh — Feedback & Contact setup

## Configure public contact details
1. Start the Flask app and sign in to `/admin`.
2. Open Store Settings.
3. Enter the customer-facing phone number, support email and Google Business Profile "write a review" URL.
4. Save settings. The Feedback & Contact page reads these values from the Flask settings table.

The public contact page deliberately does not invent a phone number, email address or Google review URL. Until configured, the page shows that contact details need to be configured.

## Customer reviews
- Website review submissions are stored in the `customer_reviews` SQLite table with `Pending` status.
- Pending reviews are not displayed publicly.
- Sign in and open `/admin/reviews` to approve or reject submissions.
- Only approved reviews appear in the public customer-review section.
- Customer reviews submitted on the website are not automatically posted to Google. The Google review button opens the business's Google review composer; the customer must submit their review there themselves. Google does not allow a business website to create customer reviews on a customer's behalf.
- Live Google review display / aggregate rating requires a configured Google Business Profile / Places API integration and credentials; it is not represented as live Google data in this build.

## Contact messages
- Contact form submissions are stored in the `contact_messages` SQLite table.
- This build provides the database capture. Add an email/SMS notification provider later if the team needs instant alerts.

## Design system
- Unified Kaptron Forest green, Fresh Green and warm beige/ivory surfaces.
- Larger heading hierarchy and bold green selected states for selectable controls.
- Responsive Feedback & Contact page with review cards, review form, contact details and contact form.
