import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "midterm_project.settings")
django.setup()

from django.contrib.auth.models import User

DEMO_USERS = [
    {
        "username": "user",
        "password": "BbuUser@2027",
        "is_staff": False,
        "is_superuser": False,
    },
    {
        "username": "teacher",
        "password": "BbuTeacher@2027",
        "is_staff": True,
        "is_superuser": False,
    },
    {
        "username": "admin",
        "password": "BbuAdmin@2027",
        "is_staff": True,
        "is_superuser": True,
    },
]

for item in DEMO_USERS:
    obj, created = User.objects.get_or_create(username=item["username"])
    obj.set_password(item["password"])
    obj.is_staff = item["is_staff"]
    obj.is_superuser = item["is_superuser"]
    obj.save()
    status = "បង្កើតថ្មី" if created else "ធ្វើបច្ចុប្បន្នភាព"
    print(f"[{status}] username={item['username']} | password={item['password']}")