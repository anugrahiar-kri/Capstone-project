from django.db import models
from django.utils import timezone

class Device(models.Model):
    STATUS_CHOICES = [
        ('online', 'Online'),
        ('offline', 'Offline'),
    ]
    
    TYPE_CHOICES = [
        ('server', 'Server'),
        ('router', 'Router'),
        ('switch', 'Switch'),
        ('firewall', 'Firewall'),
    ]
    
    device_id = models.CharField(max_length=100, unique=True)
    name = models.CharField(max_length=255)
    device_type = models.CharField(max_length=50, choices=TYPE_CHOICES, default='server')
    ip_address = models.CharField(max_length=15)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='online')
    location = models.CharField(max_length=255)
    added_date = models.DateTimeField(default=timezone.now)
    last_seen = models.DateTimeField(default=timezone.now)
    description = models.TextField(blank=True, null=True)
    
    class Meta:
        ordering = ['-added_date']
        verbose_name = 'Device'
        verbose_name_plural = 'Devices'
    
    def __str__(self):
        return f"{self.name} ({self.device_id})"
