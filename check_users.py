import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from api.models import User

users = User.objects.all()
print(f"Total users: {users.count()}")
for u in users:
    print(f"User: mobile='{u.mobile}', name='{u.name}', password='{u.password}', status='{u.status}'")
