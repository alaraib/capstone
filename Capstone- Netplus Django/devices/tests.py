from io import StringIO

from django.contrib import admin
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from .admin import DeviceAdmin
from .models import Device


class DeviceModelTests(TestCase):
	def make_device(self, **overrides):
		fields = {
			'device_id': 'NP-001',
			'device_name': 'Core router',
			'device_type': Device.DeviceType.ROUTER,
			'ip_address': '192.0.2.1',
			'location': 'Main office',
		}
		fields.update(overrides)
		return Device.objects.create(**fields)

	def test_status_defaults_to_online_and_created_at_is_set(self):
		device = self.make_device()

		self.assertEqual(device.status, Device.Status.ONLINE)
		self.assertIsNotNone(device.created_at)

	def test_device_id_must_be_unique(self):
		self.make_device()

		with self.assertRaises(IntegrityError):
			with transaction.atomic():
				self.make_device(device_name='Duplicate ID')

	def test_string_representation_includes_id_and_name(self):
		device = self.make_device()

		self.assertEqual(str(device), 'NP-001 - Core router')


class DeviceAdminTests(TestCase):
	def test_device_is_registered_with_expected_admin_options(self):
		self.assertIsInstance(admin.site._registry[Device], DeviceAdmin)
		device_admin = admin.site._registry[Device]
		self.assertEqual(
			device_admin.list_display,
			('device_id', 'device_name', 'device_type', 'ip_address', 'status', 'location'),
		)
		self.assertEqual(device_admin.search_fields, ('device_id', 'device_name', 'ip_address'))
		self.assertEqual(device_admin.list_filter, ('device_type', 'status'))
		self.assertEqual(device_admin.ordering, ('device_id',))


class DeviceAdminInteractionTests(TestCase):
	def setUp(self):
		admin_user = get_user_model().objects.create_user(
			username='inventory-test-admin',
			is_staff=True,
			is_superuser=True,
		)
		self.client.force_login(admin_user)
		Device.objects.create(
			device_id='NP-ADM-R01',
			device_name='Admin Search Router',
			device_type=Device.DeviceType.ROUTER,
			ip_address='10.1.0.1',
			status=Device.Status.ONLINE,
			location='Chennai',
		)
		Device.objects.create(
			device_id='NP-ADM-S01',
			device_name='Admin Filter Switch',
			device_type=Device.DeviceType.SWITCH,
			ip_address='10.1.0.2',
			status=Device.Status.OFFLINE,
			location='Mumbai',
		)

	def test_admin_search_matches_device_id_name_and_ip(self):
		changelist_url = reverse('admin:devices_device_changelist')

		for query in ('NP-ADM-R01', 'Admin Search Router', '10.1.0.1'):
			with self.subTest(query=query):
				response = self.client.get(changelist_url, {'q': query})
				self.assertEqual(response.status_code, 200)
				self.assertEqual(response.context['cl'].queryset.count(), 1)
				self.assertContains(response, 'Admin Search Router')

	def test_admin_filters_by_device_type_and_status(self):
		changelist_url = reverse('admin:devices_device_changelist')
		cases = (
			({'device_type__exact': 'Router'}, ['NP-ADM-R01']),
			({'status__exact': 'Offline'}, ['NP-ADM-S01']),
		)

		for params, expected_ids in cases:
			with self.subTest(params=params):
				response = self.client.get(changelist_url, params)
				self.assertEqual(response.status_code, 200)
				self.assertEqual(
					list(response.context['cl'].queryset.values_list('device_id', flat=True)),
					expected_ids,
				)

	def test_admin_device_add_route_is_available(self):
		response = self.client.get(reverse('admin:devices_device_add'))

		self.assertEqual(response.status_code, 200)


class DevicePageTests(TestCase):
	def make_device(
		self,
		device_id,
		device_name,
		device_type=Device.DeviceType.ROUTER,
		status=Device.Status.ONLINE,
		ip_address='192.0.2.1',
		location='Main office',
	):
		return Device.objects.create(
			device_id=device_id,
			device_name=device_name,
			device_type=device_type,
			status=status,
			ip_address=ip_address,
			location=location,
		)

	def test_dashboard_shows_orm_device_and_location_counts(self):
		self.make_device('NP-001', 'Core router')
		self.make_device(
			'NP-002',
			'Backup router',
			status=Device.Status.OFFLINE,
			ip_address='192.0.2.2',
		)
		self.make_device(
			'NP-003',
			'File server',
			device_type=Device.DeviceType.SERVER,
			status=Device.Status.OFFLINE,
			ip_address='192.0.2.3',
			location='Branch office',
		)

		response = self.client.get(reverse('devices:dashboard'))

		self.assertEqual(response.status_code, 200)
		self.assertEqual(response.context['total_devices'], 3)
		self.assertEqual(response.context['online_devices'], 1)
		self.assertEqual(response.context['offline_devices'], 2)
		self.assertEqual(response.context['location_count'], 2)

	def test_inventory_displays_device_fields_and_creation_date(self):
		device = self.make_device('NP-010', 'Edge router', ip_address='192.0.2.10')

		response = self.client.get(reverse('devices:inventory'))

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, 'NP-010')
		self.assertContains(response, 'Edge router')
		self.assertContains(response, 'Router')
		self.assertContains(response, '192.0.2.10')
		self.assertContains(response, 'Online')
		self.assertContains(response, 'Main office')
		self.assertContains(response, device.created_at.strftime('%b'))

	def test_search_matches_name_id_ip_and_location(self):
		self.make_device(
			'NP-020',
			'Aggregation router',
			ip_address='198.51.100.20',
			location='North campus',
		)

		for query in ('Aggregation', 'NP-020', '198.51.100.20', 'North campus'):
			with self.subTest(query=query):
				response = self.client.get(reverse('devices:inventory'), {'q': query})
				self.assertEqual(response.context['devices'].count(), 1)
				self.assertEqual(response.context['devices'][0].device_id, 'NP-020')
				self.assertEqual(response.context['search_query'], query)

	def test_inventory_filters_by_type_and_status(self):
		self.make_device('NP-030', 'Core router', status=Device.Status.ONLINE)
		self.make_device(
			'NP-031',
			'Offline router',
			status=Device.Status.OFFLINE,
			ip_address='192.0.2.31',
		)
		self.make_device(
			'NP-032',
			'Offline switch',
			device_type=Device.DeviceType.SWITCH,
			status=Device.Status.OFFLINE,
			ip_address='192.0.2.32',
		)

		cases = (
			({'device_type': 'Router'}, ['NP-030', 'NP-031']),
			({'status': 'Offline'}, ['NP-031', 'NP-032']),
			({'device_type': 'Router', 'status': 'Offline'}, ['NP-031']),
		)
		for params, expected_ids in cases:
			with self.subTest(params=params):
				response = self.client.get(reverse('devices:inventory'), params)
				self.assertEqual(
					list(response.context['devices'].values_list('device_id', flat=True)),
					expected_ids,
				)
				self.assertEqual(response.context['selected_device_type'], params.get('device_type', ''))
				self.assertEqual(response.context['selected_status'], params.get('status', ''))

	def test_inventory_has_empty_state_without_devices(self):
		response = self.client.get(reverse('devices:inventory'))

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, 'No devices yet')
		self.assertContains(response, 'Your inventory is empty')

	def test_pages_link_to_reversed_admin_device_add_route(self):
		add_device_url = reverse('admin:devices_device_add')

		for page in ('devices:dashboard', 'devices:inventory'):
			with self.subTest(page=page):
				response = self.client.get(reverse(page))
				self.assertContains(response, f'href="{add_device_url}"')


class SeedDevicesCommandTests(TestCase):
	def run_seed_command(self):
		output = StringIO()
		call_command('seed_devices', stdout=output)
		return output.getvalue()

	def test_seed_creates_expected_devices_and_filter_counts(self):
		output = self.run_seed_command()

		self.assertEqual(Device.objects.count(), 15)
		self.assertEqual(Device.objects.filter(status=Device.Status.ONLINE).count(), 11)
		self.assertEqual(Device.objects.filter(status=Device.Status.OFFLINE).count(), 4)
		self.assertEqual(Device.objects.filter(device_type=Device.DeviceType.ROUTER).count(), 5)
		self.assertEqual(Device.objects.filter(device_type=Device.DeviceType.SWITCH).count(), 5)
		self.assertEqual(Device.objects.filter(device_type=Device.DeviceType.SERVER).count(), 5)
		self.assertEqual(
			Device.objects.values('location').distinct().count(),
			5,
		)
		self.assertEqual(Device.objects.filter(location='Chennai').count(), 3)
		self.assertEqual(Device.objects.filter(device_name__icontains='server').count(), 5)
		self.assertIn('Created: 15', output)
		self.assertIn('Existing: 0', output)
		self.assertIn('Total devices: 15', output)

	def test_seed_command_is_idempotent(self):
		self.run_seed_command()
		output = self.run_seed_command()

		self.assertEqual(Device.objects.count(), 15)
		self.assertIn('Created: 0', output)
		self.assertIn('Existing: 15', output)
		self.assertIn('Total devices: 15', output)

	def test_seed_preserves_existing_device_with_matching_id(self):
		existing = Device.objects.create(
			device_id='NP-SEED-CHN-R01',
			device_name='Learner-defined Chennai router',
			device_type=Device.DeviceType.ROUTER,
			ip_address='192.168.10.10',
			status=Device.Status.OFFLINE,
			location='Learner lab',
		)

		output = self.run_seed_command()
		existing.refresh_from_db()

		self.assertEqual(existing.device_name, 'Learner-defined Chennai router')
		self.assertEqual(existing.ip_address, '192.168.10.10')
		self.assertEqual(existing.status, Device.Status.OFFLINE)
		self.assertEqual(existing.location, 'Learner lab')
		self.assertEqual(Device.objects.count(), 15)
		self.assertIn('Created: 14', output)
		self.assertIn('Existing: 1', output)
		self.assertIn('Total devices: 15', output)
