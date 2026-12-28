from datetime import time
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from hms.models import ROLES, Doctor, Patient, User

class Command(BaseCommand):
    help = "Development only: create one demo login for each role."

    def add_arguments(self, parser):
        parser.add_argument("--password", required=True)

    def handle(self, *args, password, **options):
        if not settings.DEBUG:
            raise CommandError("Demo accounts are for development only.")
        for role, label in ROLES:
            user, new = User.objects.get_or_create(username=f"demo_{role}", defaults={
                "role": role, "email": f"{role}@demo.local", "first_name": "Demo", "last_name": label,
                "is_staff": role == "admin", "is_superuser": role == "admin"})
            if new:
                user.set_password(password)
                user.save()
            if role == "doctor":
                Doctor.objects.get_or_create(user=user, defaults={"department": "General Medicine", "start": time(9), "end": time(17)})
            if role == "patient":
                Patient.objects.get_or_create(user=user, defaults={"date_of_birth": "2000-01-01", "gender": "other",
                    "emergency_name": "Demo Contact", "emergency_phone": "9999999999"})
            self.stdout.write(f"demo_{role}: {'created' if new else 'already exists'}")
