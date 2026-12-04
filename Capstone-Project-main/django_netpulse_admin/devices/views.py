from django.shortcuts import render
from django.db.models import Q, Count
from devices.models import Device

def overview(request):
    """Device overview dashboard"""
    total_devices = Device.objects.count()
    online_devices = Device.objects.filter(status='online').count()
    offline_devices = Device.objects.filter(status='offline').count()
    
    # Get unique locations
    locations = Device.objects.values('location').distinct().count()
    
    # Get recent devices
    recent_devices = Device.objects.all()[:15]
    
    # Get device type counts
    device_types = Device.objects.values('device_type').annotate(count=Count('id'))
    
    context = {
        'total_devices': total_devices,
        'online_devices': online_devices,
        'offline_devices': offline_devices,
        'locations': locations,
        'recent_devices': recent_devices,
        'device_types': device_types,
    }
    
    return render(request, 'devices/overview.html', context)

def device_list(request):
    """List all devices with filters"""
    devices = Device.objects.all()
    
    # Search filter
    search_query = request.GET.get('search', '')
    if search_query:
        devices = devices.filter(
            Q(name__icontains=search_query) |
            Q(device_id__icontains=search_query) |
            Q(ip_address__icontains=search_query) |
            Q(location__icontains=search_query)
        )
    
    # Type filter
    device_type = request.GET.get('type', '')
    if device_type:
        devices = devices.filter(device_type=device_type)
    
    # Status filter
    status = request.GET.get('status', '')
    if status:
        devices = devices.filter(status=status)
    
    context = {
        'devices': devices,
        'search_query': search_query,
        'selected_type': device_type,
        'selected_status': status,
    }
    
    return render(request, 'devices/device_list.html', context)
