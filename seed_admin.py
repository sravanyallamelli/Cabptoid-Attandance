import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from api.models import User

admin_mobile = '7095011268'
admin_password = 'admin123'

user, created = User.objects.get_or_create(
    mobile=admin_mobile,
    defaults={
        'name': 'Admin',
        'role': 'admin',
        'password': admin_password,
        'status': 'active'
    }
)

if not created:
    user.password = admin_password
    user.status = 'active'
    user.save()
    print(f"Updated admin user: {admin_mobile}")
else:
    print(f"Created admin user: {admin_mobile}")
