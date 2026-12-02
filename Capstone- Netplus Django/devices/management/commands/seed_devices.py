from django.core.management.base import BaseCommand

from devices.models import Device


SEED_DEVICES = (
	{
		'device_id': 'NP-SEED-CHN-R01',
		'device_name': 'Chennai Core Edge Router',
		'device_type': Device.DeviceType.ROUTER,
		'ip_address': '10.42.1.1',
		'status': Device.Status.ONLINE,
		'location': 'Chennai',
	},
	{
		'device_id': 'NP-SEED-CHN-S01',
		'device_name': 'Chennai Access Switch',
		'device_type': Device.DeviceType.SWITCH,
		'ip_address': '10.42.1.2',
		'status': Device.Status.ONLINE,
		'location': 'Chennai',
	},
	{
		'device_id': 'NP-SEED-CHN-V01',
		'device_name': 'Chennai Monitoring Server',
		'device_type': Device.DeviceType.SERVER,
		'ip_address': '10.42.1.3',
		'status': Device.Status.ONLINE,
		'location': 'Chennai',
	},
	{
		'device_id': 'NP-SEED-BLR-R01',
		'device_name': 'Bengaluru Distribution Router',
		'device_type': Device.DeviceType.ROUTER,
		'ip_address': '10.42.2.1',
		'status': Device.Status.ONLINE,
		'location': 'Bengaluru',
	},
	{
		'device_id': 'NP-SEED-BLR-S01',
		'device_name': 'Bengaluru Access Switch',
		'device_type': Device.DeviceType.SWITCH,
		'ip_address': '10.42.2.2',
		'status': Device.Status.ONLINE,
		'location': 'Bengaluru',
	},
	{
		'device_id': 'NP-SEED-BLR-V01',
		'device_name': 'Bengaluru Application Server',
		'device_type': Device.DeviceType.SERVER,
		'ip_address': '10.42.2.3',
		'status': Device.Status.OFFLINE,
		'location': 'Bengaluru',
	},
	{
		'device_id': 'NP-SEED-HYD-R01',
		'device_name': 'Hyderabad Core Router',
		'device_type': Device.DeviceType.ROUTER,
		'ip_address': '10.42.3.1',
		'status': Device.Status.ONLINE,
		'location': 'Hyderabad',
	},
	{
		'device_id': 'NP-SEED-HYD-S01',
		'device_name': 'Hyderabad Access Switch',
		'device_type': Device.DeviceType.SWITCH,
		'ip_address': '10.42.3.2',
		'status': Device.Status.OFFLINE,
		'location': 'Hyderabad',
	},
	{
		'device_id': 'NP-SEED-HYD-V01',
		'device_name': 'Hyderabad Database Server',
		'device_type': Device.DeviceType.SERVER,
		'ip_address': '10.42.3.3',
		'status': Device.Status.ONLINE,
		'location': 'Hyderabad',
	},
	{
		'device_id': 'NP-SEED-CBE-R01',
		'device_name': 'Coimbatore Branch Router',
		'device_type': Device.DeviceType.ROUTER,
		'ip_address': '10.42.4.1',
		'status': Device.Status.OFFLINE,
		'location': 'Coimbatore',
	},
	{
		'device_id': 'NP-SEED-CBE-S01',
		'device_name': 'Coimbatore Access Switch',
		'device_type': Device.DeviceType.SWITCH,
		'ip_address': '10.42.4.2',
		'status': Device.Status.ONLINE,
		'location': 'Coimbatore',
	},
	{
		'device_id': 'NP-SEED-CBE-V01',
		'device_name': 'Coimbatore Backup Server',
		'device_type': Device.DeviceType.SERVER,
		'ip_address': '10.42.4.3',
		'status': Device.Status.ONLINE,
		'location': 'Coimbatore',
	},
	{
		'device_id': 'NP-SEED-MUM-R01',
		'device_name': 'Mumbai Border Router',
		'device_type': Device.DeviceType.ROUTER,
		'ip_address': '10.42.5.1',
		'status': Device.Status.ONLINE,
		'location': 'Mumbai',
	},
	{
		'device_id': 'NP-SEED-MUM-S01',
		'device_name': 'Mumbai Core Switch',
		'device_type': Device.DeviceType.SWITCH,
		'ip_address': '10.42.5.2',
		'status': Device.Status.ONLINE,
		'location': 'Mumbai',
	},
	{
		'device_id': 'NP-SEED-MUM-V01',
		'device_name': 'Mumbai Operations Server',
		'device_type': Device.DeviceType.SERVER,
		'ip_address': '10.42.5.3',
		'status': Device.Status.OFFLINE,
		'location': 'Mumbai',
	},
)


class Command(BaseCommand):
	help = 'Create the predefined NetPulse device inventory without changing existing records.'

	def handle(self, *args, **options):
		created_count = 0
		existing_count = 0

		for device_data in SEED_DEVICES:
			_, created = Device.objects.get_or_create(
				device_id=device_data['device_id'],
				defaults=device_data,
			)
			if created:
				created_count += 1
			else:
				existing_count += 1

		self.stdout.write(f'Created: {created_count}')
		self.stdout.write(f'Existing: {existing_count}')
		self.stdout.write(f'Total devices: {Device.objects.count()}')