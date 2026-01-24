import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.contrib.auth import get_user_model
User = get_user_model()

# Delete existing superusers and create new one
try:
    User.objects.filter(username='admin').delete()
    print("Deleted existing admin user")
except:
    pass

# Create superuser
user = User.objects.create_superuser(
    username='admin',
    email='adlrevansh.official@gmail.com',
    password='revansh'
)
print(f"Created superuser: admin with password: revansh")
print(f"Login at: http://localhost:8000/admin/")
