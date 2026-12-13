# SHA Restaurant App

A Django restaurant management system with table QR ordering, online pickup, booking requests, a kitchen queue, ingredient inventory, revenue summaries, printable bills, service calls, and six browser games.

## Run on Windows

Install Python 3.12 or newer, then open PowerShell in this folder.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_restaurant
.\.venv\Scripts\python.exe manage.py seed_indian_menu
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver
```

Open http://127.0.0.1:8000 for ordering and http://127.0.0.1:8000/staff/ for operations. Seed data adds six tables and sample menu items. For a real restaurant, skip the seed command and create your own tables, categories, dishes, ingredients, and recipes in Django admin. Enter opening stock through Inventory so it appears in the stock ledger.

If the local portable runtime is already present, use `.\.runtime\python.exe` in place of the virtual environment Python. The local sample database may already be migrated and seeded.

The regional Indian catalog covers all 28 states and eight union territories, with additional dishes served across India. Customers can combine state or territory, category, and dietary filters with a dish search. The import adds sample INR prices and 20 prepared portions per new dish. For live service, review prices, availability, dietary labels and recipes in Django admin and record the kitchen's actual opening stock in Inventory.

## Website screenshots

Captured from the running Django app with seeded menu items and sample customer, order, and booking data.

### Customer pages

| Screen | Screen |
| --- | --- |
| **Pickup menu and regional filters**<br>![Pickup menu and regional filters](docs/screenshots/pickup-menu.jpg) | **Dine-in menu and table service controls**<br>![Dine-in menu and table service controls](docs/screenshots/table-ordering.jpg) |
| **Table booking form**<br>![Table booking form](docs/screenshots/booking-form.jpg) | **Booking status**<br>![Booking status](docs/screenshots/booking-status.jpg) |
| **Customer order tracking**<br>![Customer order tracking](docs/screenshots/order-tracking.jpg) | **Printable bill**<br>![Printable bill](docs/screenshots/printable-receipt.jpg) |

### Table games

| Screen | Screen |
| --- | --- |
| **Games lobby with Memory Match and Tap the Target**<br>![Games lobby with Memory Match and Tap the Target](docs/screenshots/games.jpg) | **Tic-Tac-Toe room**<br>![Tic-Tac-Toe room](docs/screenshots/tic-tac-toe.jpg) |
| **Four in a Row room**<br>![Four in a Row room](docs/screenshots/four-in-a-row.jpg) | **Five in a Row room**<br>![Five in a Row room](docs/screenshots/five-in-a-row.jpg) |
| **Last Counter room**<br>![Last Counter room](docs/screenshots/last-counter.jpg) |  |

### Staff and administration

| Screen | Screen |
| --- | --- |
| **Staff sign-in**<br>![Staff sign-in](docs/screenshots/staff-sign-in.jpg) | **Staff overview, revenue, and service calls**<br>![Staff overview, revenue, and service calls](docs/screenshots/staff-overview.jpg) |
| **Staff orders and kitchen queue**<br>![Staff orders and kitchen queue](docs/screenshots/staff-orders.jpg) | **Ingredient inventory**<br>![Ingredient inventory](docs/screenshots/staff-inventory.jpg) |
| **Staff booking requests**<br>![Staff booking requests](docs/screenshots/staff-bookings.jpg) | **Table QR list**<br>![Table QR list](docs/screenshots/staff-tables.jpg) |
| **Printable table QR card**<br>![Printable table QR card](docs/screenshots/table-qr.jpg) | **Django administration**<br>![Django administration](docs/screenshots/django-admin.jpg) |

## Table QR and local network

On the restaurant computer, use `ipconfig` to find the Wi-Fi IPv4 address. Replace the example below with that address. Keep the computer and phones on a network where customer devices can reach the server. The firewall must permit the chosen port from the customer network.

```powershell
$env:DJANGO_ALLOWED_HOSTS = "localhost,127.0.0.1,192.168.1.50"
$env:PUBLIC_ORIGIN = "http://192.168.1.50:8000"
.\.venv\Scripts\python.exe manage.py runserver 0.0.0.0:8000
```

Open Staff → Table QR and print one QR card per active table. Test one from a phone before printing the rest. Diners can order, see kitchen status, add another order, call a server, request water or the bill, and play browser games without installing an app. Staff can view and resolve open requests from Overview. The development server is for local evaluation.

To play with a friend, pick Tic-Tac-Toe, Four in a Row, Five in a Row or Last Counter in Games, create a room, and send the invite link to the second device. Both devices need to be able to open the same app address. For restaurant Wi-Fi, open the app using its LAN address before creating the room so the invite link works for the guest. Room links expire after 12 hours. Memory Match and Tap the Target are available for solo play.

## Daily operations

- **Orders** shows dine-in and pickup orders. Move orders through Received, Preparing, Ready, and Completed. Record counter payments after collection. The bill opens in a print layout for the system print dialog.
- **Inventory** tracks ingredient quantities and reorder points. Recipes consume stock when an order is placed. Canceling an eligible order returns the original allocated quantities. Enter purchases, waste, and corrections as signed adjustments.
- **Bookings** lets staff confirm a request by assigning a table with sufficient capacity. The same table cannot host overlapping confirmed 90-minute bookings. Customers can check their booking status from the request confirmation URL.
- **Revenue** sums recorded payments in the configured currency. Today’s revenue follows the restaurant time zone. The dashboard also shows lifetime revenue and seven days of daily totals.
- Set `RESTAURANT_NAME`, `INSTAGRAM_URL`, and `FACEBOOK_URL` for branding and social links. The app links to profiles. Social posting and messaging are managed on those platforms.
- Treat order and booking tracking links as private. Anyone with a tracking link can view that record.

## Online payments and public deployment

Deploy the WSGI application with HTTPS, a stable public hostname and a production WSGI server. Serve collected static files at `/static/`. Set `DJANGO_DEBUG=0`, `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, and an HTTPS `PUBLIC_ORIGIN`. Set `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, and optionally `POSTGRES_HOST` and `POSTGRES_PORT`. Use `manage.py migrate` and `manage.py collectstatic` on deployment. Point the table QR to the same public origin if customers will also make online payments.

Set `STRIPE_SECRET_KEY` and `STRIPE_WEBHOOK_SECRET`. Register an endpoint at `https://YOUR-HOST/payments/webhook/` for `checkout.session.completed` and `checkout.session.expired`. Use Stripe test mode before accepting live payments. Stripe Checkout requires internet access on the customer device. The kitchen queue receives online orders after signed payment confirmation. Stripe handles payment details. Counter payments and LAN games work without configuring Stripe.

The default currency is INR and the default time zone is Asia/Kolkata. Set `RESTAURANT_CURRENCY` to `inr`, `usd`, `eur`, or `gbp`, and `RESTAURANT_TIME_ZONE` to an IANA time zone as needed. Configure prices in the chosen currency. Revenue is gross recorded sales. Refunds, taxes, automated notifications, printer drivers, and delivery dispatch are outside this implementation.

- [Django deployment checklist](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/)
- [Stripe Checkout fulfillment](https://docs.stripe.com/checkout/fulfillment)

## Verify

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe manage.py test
```
