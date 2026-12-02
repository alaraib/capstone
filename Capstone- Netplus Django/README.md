# NetPulse Django

An independent Django backend for the NetPulse network-monitoring scenario. It uses Django's default SQLite database in this project folder and does not connect to another NetPulse application or database.

## Setup

Python 3.12 or newer is recommended.

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, allow locally installed scripts for your user, then activate again:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.venv\Scripts\Activate.ps1
```

On Linux or macOS, activate with `source .venv/bin/activate` instead.

## Device model and Django ORM

`devices.Device` stores a unique device ID, name, device type (Router, Switch, or Server), IP address, status (Online by default, or Offline), location, and creation timestamp.

Once migrations have been applied, use the Django shell to work with records:

```powershell
python manage.py shell
```

```python
from devices.models import Device

Device.objects.create(
    device_id="NP-001",
    device_name="Core router",
    device_type=Device.DeviceType.ROUTER,
    ip_address="192.0.2.1",
    location="Main office",
)
Device.objects.filter(status=Device.Status.ONLINE)
Device.objects.get(device_id="NP-001")
Device.objects.all()
Device.objects.count()
Device.objects.filter(status=Device.Status.OFFLINE)
Device.objects.filter(device_type=Device.DeviceType.ROUTER)
Device.objects.filter(location="Chennai")
Device.objects.filter(device_name__icontains="server")
```

Each expression returns a lazy QuerySet except `count()`, which executes a SQL `COUNT`. `all()` represents a `SELECT` from the device table; `filter(...)` adds SQL `WHERE` conditions. `device_name__icontains` becomes a case-insensitive substring match in SQL. Django's ORM builds parameterized SQL for the configured SQLite database.

## Migrations and checks

Run these commands from the project root with the virtual environment active:

```powershell
python manage.py check
python manage.py makemigrations
python manage.py migrate
python manage.py makemigrations --check --dry-run
python manage.py showmigrations devices
python manage.py test devices
```

After changing a model, create a migration with `python manage.py makemigrations`, then apply it with `python manage.py migrate`.

## Django Admin

Create an administrator interactively; Django will prompt for the username, email, and password. Do not put credentials in source files:

```powershell
python manage.py createsuperuser
```

Start the local development server on port 8085 and open `http://127.0.0.1:8085/admin/`:

```powershell
python manage.py runserver 8085
```

The registered Device admin provides Django's default create, view, edit, and delete operations, with search, filters, and ordering configured for the device inventory.

## Server-rendered frontend

- `/` displays the live dashboard totals for devices, online/offline status, and distinct locations.
- `/devices/` displays the inventory and supports GET search by device name, ID, IP address, or location, plus device type and status filters. Filters can be applied together or cleared.
- `/admin/` remains the Django Admin site. The Add device links reverse to its built-in Device creation page.

The pages use Django templates and plain CSS. GET filters only read from the database; they do not create or update records.

### MTV request flow

Browser request -> URL pattern -> view -> model/ORM -> SQLite -> template -> browser response.

The URL pattern selects a view. The view requests counts or filtered devices through the model's ORM, which reads the project's SQLite database. Django renders the result with a template, then returns HTML to the browser.

## Seed inventory

Run the idempotent management command from the project root:

```powershell
python manage.py seed_devices
```

It defines 15 devices across Chennai, Bengaluru, Hyderabad, Coimbatore, and Mumbai: five Routers, five Switches, five Servers, 11 Online, and four Offline. On a database with no devices, the dashboard will show 15 total, 11 online, four offline, and five locations. With existing records, the dashboard and printed total include those records too. The command uses `get_or_create` with stable IDs; a matching existing ID is counted but its fields are not changed. It never resets or deletes learner records.

## Screenshot checklist

- [ ] Dashboard shows the live totals and distinct location count.
- [ ] Inventory displays all seven columns and its responsive horizontal table behavior.
- [ ] Search works for name, device ID, IP address, and location; type and status filters work individually and together.
- [ ] Django Admin Device list search and type/status filters work, and Add device opens the admin creation form.
- [ ] Capture the dashboard and inventory at desktop width, plus the inventory at a narrow/mobile width.

Run the application checks and tests with:

```powershell
python manage.py check
python manage.py test
```