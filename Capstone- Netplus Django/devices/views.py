from django.shortcuts import render
from django.db.models import Q
from .models import Device


def dashboard(request):
	context = {
		'total_devices': Device.objects.count(),
		'online_devices': Device.objects.filter(status=Device.Status.ONLINE).count(),
		'offline_devices': Device.objects.filter(status=Device.Status.OFFLINE).count(),
		'location_count': Device.objects.values('location').distinct().count(),
	}
	return render(request, 'devices/dashboard.html', context)


def device_list(request):
	devices = Device.objects.all()
	search_query = request.GET.get('q', '').strip()
	selected_device_type = request.GET.get('device_type', '').strip()
	selected_status = request.GET.get('status', '').strip()

	if search_query:
		devices = devices.filter(
			Q(device_name__icontains=search_query)
			| Q(device_id__icontains=search_query)
			| Q(ip_address__icontains=search_query)
			| Q(location__icontains=search_query)
		)

	if selected_device_type in Device.DeviceType.values:
		devices = devices.filter(device_type=selected_device_type)
	else:
		selected_device_type = ''

	if selected_status in Device.Status.values:
		devices = devices.filter(status=selected_status)
	else:
		selected_status = ''

	context = {
		'devices': devices.order_by('device_id'),
		'search_query': search_query,
		'selected_device_type': selected_device_type,
		'selected_status': selected_status,
		'device_types': Device.DeviceType.choices,
		'statuses': Device.Status.choices,
	}
	return render(request, 'devices/device_list.html', context)
