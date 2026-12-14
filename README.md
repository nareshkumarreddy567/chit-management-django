# Simple Chit Manager (Django)

A simple public read-only dashboard plus a private admin area for two 16-member chit groups.

## Included
- Create a ₹1,00,000 or ₹2,00,000 scheme (16 monthly cycles).
- Add up to 16 members to each scheme.
- Track each member's monthly contribution as Paid / Pending.
- Record one winner and the actual payout for each month.
- Record the organizer's profit/commission allocation for that month.
- Dashboard shows collections, pending amounts, payouts and accumulated profit against the target.
- Public dashboard and public read-only group/month details (no account needed to view).
- Only staff/admin users can access Django Admin, change payment statuses, or export CSV.
- Member phone numbers are hidden from the public month view.

## Important calculation design
The app does **not** assume how auction discount is shared. For each month, the admin enters:
1. Winner
2. Actual amount paid to winner
3. Organizer profit/commission allocated for that month

The app calculates the gross monthly collection, auction discount (gross collection minus payout), and profit still needed to reach the scheme's total target. This avoids silently applying an incorrect chit/auction formula.

Targets are configured as ₹1,00,000 total for the ₹1 lakh scheme and ₹2,00,000 total for the ₹2 lakh scheme across the 16 months.

## Run locally
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python manage.py makemigrations chits
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Open http://127.0.0.1:8000/

## Free hosting warning
This app handles financial records. Free hosting plans can sleep, change limits, or lose data. Render's free web service has an ephemeral filesystem, so SQLite data is not safe there; its free Postgres currently expires after 30 days. Use a persistent database provider and export backups regularly, or choose a low-cost paid database/host before entering real member/payment data. Never rely on a free demo host as the only copy of financial records.

For deployment, connect this folder to a private GitHub repository and deploy the web service. Set `DATABASE_URL` to a persistent PostgreSQL database URL, `SECRET_KEY` to a long random secret, and `ALLOWED_HOSTS` to your deployed hostname. Then run migrations and create a superuser from the host's shell/console if available.

## Security
- Keep the repository private.
- Use a strong admin password and enable HTTPS.
- Do not store Aadhaar, bank account, card, or other unnecessary sensitive data.
- Export CSV backups after each collection cycle and store them securely.


## Access model
- Share the website root URL with members/visitors. They can view the dashboard, groups, month winners, payout summaries, and paid/pending status without logging in.
- Only you (the site admin) should have a staff account. Open `/admin/` and sign in to create/edit groups, members, monthly records, winners, payouts, and payments.
- The public site has no edit controls. Payment toggle and CSV export are staff-only.
- Do not create staff accounts for members. Keep `/admin/` credentials private.
