from decimal import Decimal
from django.contrib.auth.models import AbstractUser, UserManager
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models
from django.db.models import Q
from django.utils import timezone

phone_check = RegexValidator(r"^\+?\d{10,15}$", "Please enter a valid phone number.")
ROLES = [(r, r.replace("_", " ").title()) for r in ("admin", "patient", "doctor", "receptionist", "nurse", "lab_technician", "pharmacist", "accountant")]

class Manager(UserManager):
    def create_superuser(self, *args, **extra):
        extra.setdefault("role", "admin")
        return super().create_superuser(*args, **extra)

class User(AbstractUser):
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=16, validators=[phone_check], blank=True)
    role = models.CharField(max_length=20, choices=ROLES, default="patient")
    objects = Manager()

class Patient(models.Model):
    user = models.OneToOneField(User, on_delete=models.PROTECT)
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=10, choices=[("female", "Female"), ("male", "Male"), ("other", "Other")])
    emergency_name = models.CharField("emergency contact name", max_length=100)
    emergency_phone = models.CharField("emergency contact number", max_length=16, validators=[phone_check])

    def clean(self):
        if self.date_of_birth and self.date_of_birth > timezone.localdate():
            raise ValidationError({"date_of_birth": "Date of birth cannot be in the future."})

    @property
    def code(self):
        return f"PAT-{self.pk:06d}"

    def __str__(self):
        return f"{self.code} {self.user.get_full_name()}"

class Doctor(models.Model):
    user = models.OneToOneField(User, on_delete=models.PROTECT, limit_choices_to={"role": "doctor"})
    department = models.CharField(max_length=80)
    start = models.TimeField()
    end = models.TimeField()
    slot_minutes = models.PositiveSmallIntegerField(default=20, choices=[(n, n) for n in (10, 15, 20, 30, 60)])
    active = models.BooleanField(default=True)

    def clean(self):
        if self.start and self.end and self.start >= self.end:
            raise ValidationError("Consultation end time must be after the start time.")

    def __str__(self):
        return f"Dr. {self.user.get_full_name()} ({self.department})"

ACTIVE = ["requested", "confirmed", "checked_in", "in_consultation", "completed", "no_show"]

class Appointment(models.Model):
    STATUSES = [(s, s.replace("_", " ").title()) for s in ACTIVE + ["rejected", "cancelled"]]
    patient = models.ForeignKey(Patient, on_delete=models.PROTECT)
    doctor = models.ForeignKey(Doctor, on_delete=models.PROTECT)
    date = models.DateField()
    time = models.TimeField()
    reason = models.CharField(max_length=300)
    status = models.CharField(max_length=20, choices=STATUSES, default="requested")
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["date", "time"]
        constraints = [models.UniqueConstraint(fields=[who, "date", "time"], condition=Q(status__in=ACTIVE),
                       name=f"one_{who}_per_slot") for who in ("doctor", "patient")]


def rng(low, high):
    return [MinValueValidator(low), MaxValueValidator(high)]

class Vitals(models.Model):
    appointment = models.ForeignKey(Appointment, on_delete=models.PROTECT, related_name="vitals")
    recorded_by = models.ForeignKey(User, on_delete=models.PROTECT)
    recorded = models.DateTimeField(auto_now_add=True)
    systolic = models.PositiveSmallIntegerField("BP systolic", validators=rng(50, 300))
    diastolic = models.PositiveSmallIntegerField("BP diastolic", validators=rng(20, 200))
    pulse = models.PositiveSmallIntegerField(validators=rng(20, 250))
    temperature = models.DecimalField("temperature (°C)", max_digits=3, decimal_places=1, validators=rng(30, 45))
    spo2 = models.PositiveSmallIntegerField("oxygen saturation (%)", validators=rng(50, 100))
    height_cm = models.PositiveSmallIntegerField(validators=rng(30, 250))
    weight_kg = models.DecimalField(max_digits=4, decimal_places=1, validators=rng(1, 350))

    def clean(self):
        if self.systolic and self.diastolic and self.systolic <= self.diastolic:
            raise ValidationError("Systolic pressure must be higher than diastolic.")

    @property
    def bmi(self):
        return round(float(self.weight_kg) / (self.height_cm / 100) ** 2, 1)

    @property
    def needs_review(self):
        return (self.systolic >= 140 or self.diastolic >= 90 or self.spo2 < 95
                or self.temperature >= 38 or not 50 <= self.pulse <= 110)

class Consultation(models.Model):
    appointment = models.OneToOneField(Appointment, on_delete=models.PROTECT)
    complaint = models.TextField("main complaint and symptoms")
    allergies = models.CharField("allergies reviewed (write None known or Unknown)", max_length=300)
    diagnosis = models.CharField(max_length=300)
    treatment = models.TextField("treatment plan and notes")
    follow_up = models.DateField("follow-up date", null=True, blank=True)
    created = models.DateTimeField(auto_now_add=True)

    def clean(self):
        if self.follow_up and self.follow_up <= timezone.localdate():
            raise ValidationError({"follow_up": "Follow-up must be a future date."})

class Medicine(models.Model):
    consultation = models.ForeignKey(Consultation, on_delete=models.PROTECT, related_name="medicines")
    name = models.CharField("medicine and strength", max_length=120)
    dosage = models.CharField(max_length=60)
    route = models.CharField(max_length=20, choices=[(r, r) for r in ("Oral", "Topical", "Inhaled", "Injection")])
    frequency = models.CharField(max_length=60)
    days = models.PositiveSmallIntegerField(validators=rng(1, 365))
    instructions = models.CharField(max_length=200, blank=True)

class Invoice(models.Model):
    appointment = models.OneToOneField(Appointment, on_delete=models.PROTECT)
    description = models.CharField(max_length=200, default="Consultation")
    amount = models.DecimalField(max_digits=9, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))])
    created = models.DateTimeField(auto_now_add=True)

    @property
    def balance(self):
        return self.amount - sum(p.amount for p in self.payments.all())

    @property
    def status(self):
        return "Paid" if self.balance == 0 else "Pending" if self.balance == self.amount else "Partially paid"

class Payment(models.Model):
    invoice = models.ForeignKey(Invoice, on_delete=models.PROTECT, related_name="payments")
    amount = models.DecimalField(max_digits=9, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))])
    method = models.CharField(max_length=10, choices=[(m, m) for m in ("Cash", "UPI", "Card", "Insurance")])
    received_by = models.ForeignKey(User, on_delete=models.PROTECT)
    created = models.DateTimeField(auto_now_add=True)

class MedicalHistory(models.Model):
    """Patient-declared history. A blank field means not provided, never No."""
    patient = models.OneToOneField(Patient, on_delete=models.PROTECT)
    conditions = models.TextField("existing medical conditions", blank=True)
    surgeries = models.TextField("previous surgeries", blank=True)
    medications = models.TextField("current medications", blank=True)
    allergies = models.TextField("allergies and reactions", blank=True)
    family_history = models.TextField("family medical history", blank=True)
    habits = models.TextField("smoking and alcohol", blank=True)
    updated = models.DateTimeField(auto_now=True)


class ContactMessage(models.Model):

    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    subject = models.CharField(max_length=150)
    message = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)
    is_resolved = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Contact Message"
        verbose_name_plural = "Contact Messages"

    def __str__(self):
        return f"{self.name} - {self.subject}"