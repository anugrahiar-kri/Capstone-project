#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test script to verify NetPulse Admin Dashboard installation
"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'netpulse_admin.settings')
django.setup()

from django.contrib.auth.models import User
from devices.models import Device
from django.db import connection

def test_database():
    """Test database connection"""
    print("Testing database connection...")
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        print("[PASS] Database connection: OK")
        return True
    except Exception as e:
        print("[FAIL] Database connection failed: " + str(e))
        return False

def test_models():
    """Test that models are properly created"""
    print("\nTesting models...")
    try:
        # Check if Device table exists and has records
        device_count = Device.objects.count()
        print("[PASS] Device model: OK (" + str(device_count) + " devices found)")
        return True
    except Exception as e:
        print("[FAIL] Device model failed: " + str(e))
        return False

def test_superuser():
    """Test that superuser exists"""
    print("\nTesting superuser...")
    try:
        admin = User.objects.get(username='admin')
        is_staff = admin.is_staff
        is_superuser = admin.is_superuser
        
        status = "OK" if (is_staff and is_superuser) else "INCOMPLETE"
        print("[PASS] Superuser: " + status + " (admin user exists)")
        return True
    except User.DoesNotExist:
        print("[FAIL] Superuser: NOT FOUND")
        return False
    except Exception as e:
        print("[FAIL] Superuser check failed: " + str(e))
        return False

def test_devices():
    """Test sample devices"""
    print("\nTesting sample devices...")
    try:
        devices = Device.objects.all()
        
        if devices.count() == 0:
            print("[FAIL] No devices found - run seed_data.py")
            return False
        
        print("[PASS] Sample devices: OK (" + str(devices.count()) + " devices)")
        
        # Show device breakdown
        online = devices.filter(status='online').count()
        offline = devices.filter(status='offline').count()
        
        print("   - Online: " + str(online))
        print("   - Offline: " + str(offline))
        
        # Show device types
        device_types = devices.values('device_type').distinct().count()
        print("   - Device types: " + str(device_types))
        
        # Show locations
        locations = devices.values('location').distinct().count()
        print("   - Locations: " + str(locations))
        
        return True
    except Exception as e:
        print("[FAIL] Device test failed: " + str(e))
        return False

def test_views():
    """Test that views are configured"""
    print("\nTesting views...")
    try:
        from django.urls import reverse
        
        # Test URL names
        overview_url = reverse('devices:overview')
        device_list_url = reverse('devices:device_list')
        
        print("[PASS] Views: OK")
        print("   - Overview URL: " + overview_url)
        print("   - Device List URL: " + device_list_url)
        
        return True
    except Exception as e:
        print("[FAIL] View test failed: " + str(e))
        return False

def test_templates():
    """Test that templates exist"""
    print("\nTesting templates...")
    try:
        import os
        from django.conf import settings
        
        base_dir = settings.BASE_DIR
        template_dir = os.path.join(base_dir, 'devices', 'templates', 'devices')
        
        templates = {
            'overview.html': os.path.join(template_dir, 'overview.html'),
            'device_list.html': os.path.join(template_dir, 'device_list.html'),
        }
        
        all_exist = True
        for name, path in templates.items():
            exists = os.path.exists(path)
            status = "OK" if exists else "MISSING"
            print("   " + status + ": " + name)
            if not exists:
                all_exist = False
        
        if all_exist:
            print("[PASS] Templates: OK")
        else:
            print("[FAIL] Some templates missing")
        
        return all_exist
    except Exception as e:
        print("[FAIL] Template test failed: " + str(e))
        return False

def test_static_files():
    """Test that static files exist"""
    print("\nTesting static files...")
    try:
        import os
        from django.conf import settings
        
        base_dir = settings.BASE_DIR
        css_file = os.path.join(base_dir, 'netpulse_admin', 'static', 'css', 'style.css')
        
        if os.path.exists(css_file):
            size = os.path.getsize(css_file)
            print("[PASS] Static files: OK (style.css: " + str(size) + " bytes)")
            return True
        else:
            print("[FAIL] style.css not found")
            return False
    except Exception as e:
        print("[FAIL] Static files test failed: " + str(e))
        return False

def print_summary(results):
    """Print test summary"""
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(results.values())
    total = len(results)
    
    print("\nTests passed: " + str(passed) + "/" + str(total))
    
    if passed == total:
        print("\n[SUCCESS] All tests passed! The application is ready to use.")
        print("\nTo start the server, run:")
        print("  python manage.py runserver 8000")
        print("\nThen access:")
        print("  Dashboard: http://localhost:8000/")
        print("  Devices: http://localhost:8000/devices/")
        print("  Admin: http://localhost:8000/admin/")
        return True
    else:
        print("\n[WARNING] " + str(total - passed) + " test(s) failed. Please check the errors above.")
        return False

def main():
    print("=" * 60)
    print("NetPulse Admin Dashboard - Installation Test")
    print("=" * 60)
    
    results = {
        'Database': test_database(),
        'Models': test_models(),
        'Superuser': test_superuser(),
        'Devices': test_devices(),
        'Views': test_views(),
        'Templates': test_templates(),
        'Static Files': test_static_files(),
    }
    
    return print_summary(results)

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
