from django.contrib import admin
from devices.models import Device

@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ('device_id', 'name', 'device_type', 'ip_address', 'status', 'location', 'added_date')
    list_filter = ('status', 'device_type', 'location', 'added_date')
    search_fields = ('device_id', 'name', 'ip_address', 'location')
    ordering = ('-added_date',)
    
    fieldsets = (
        ('Device Information', {
            'fields': ('device_id', 'name', 'device_type', 'description')
        }),
        ('Network Details', {
            'fields': ('ip_address', 'location')
        }),
        ('Status & Timestamps', {
            'fields': ('status', 'added_date', 'last_seen')
        }),
    )
    
    readonly_fields = ('added_date', 'last_seen')
    
    def save_model(self, request, obj, form, change):
        from django.utils import timezone
        if change:
            obj.last_seen = timezone.now()
        super().save_model(request, obj, form, change)
