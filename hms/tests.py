from datetime import time, timedelta
from django.db import IntegrityError, transaction
from django.test import Client, TestCase
from django.utils import timezone
from .models import Appointment, Doctor, Patient, User

PW = "Test-pass-4821"

class Flows(TestCase):
    def setUp(self):
        d = User.objects.create_user("doc", "d@x.in", PW, role="doctor")
        self.doc = Doctor.objects.create(user=d, department="General", start=time(9), end=time(10))
        self.p1, self.p2 = self.patient("a"), self.patient("b")
        self.day = timezone.localdate() + timedelta(days=1)

    def patient(self, name):
        u = User.objects.create_user(name, f"{name}@x.in", PW)
        return Patient.objects.create(user=u, date_of_birth="2000-01-01", gender="other", emergency_name="E", emergency_phone="9999999999")

    def book(self, p, day=None, t="09:00"):
        self.client.force_login(p.user)
        return self.client.post("/book/", {"doctor": self.doc.pk, "date": day or self.day, "time": t, "reason": "Fever"})

    def test_booking_and_double_booking(self):
        self.book(self.p1)
        self.book(self.p2)
        self.assertEqual(Appointment.objects.count(), 1)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Appointment.objects.create(patient=self.p2, doctor=self.doc, date=self.day, time=time(9), reason="x")

    def test_past_and_off_schedule_rejected(self):
        self.book(self.p1, self.day - timedelta(days=3))
        self.book(self.p1, t="18:00")
        self.assertFalse(Appointment.objects.exists())

    def test_isolation_and_permissions(self):
        self.book(self.p1)
        a = Appointment.objects.get()
        self.assertEqual(self.client.post(f"/appointment/{a.pk}/confirmed/").status_code, 403)
        self.client.force_login(self.p2.user)
        self.assertNotContains(self.client.get("/"), "Fever")
        self.assertEqual(self.client.post(f"/appointment/{a.pk}/cancelled/").status_code, 404)
        self.client.force_login(self.doc.user)
        self.client.post(f"/appointment/{a.pk}/confirmed/")
        a.refresh_from_db()
        self.assertEqual(a.status, "confirmed")

    def test_registration(self):
        data = dict(username="new", first_name="N", last_name="P", email="n@x.in", phone="abc", password1=PW, password2=PW,
                    date_of_birth="2001-02-03", gender="female", emergency_name="E", emergency_phone="9999999999")
        self.assertContains(self.client.post("/register/", data), "valid phone number")
        data["phone"] = "9876543210"
        self.assertRedirects(self.client.post("/register/", data), "/")
        self.assertTrue(Patient.objects.filter(user__username="new").exists())

    def test_login_and_csrf(self):
        self.assertContains(self.client.get("/"), "Book your visit")
        self.assertTrue(self.client.login(username="a", password=PW))
        self.assertFalse(self.client.login(username="a", password="wrong"))
        self.assertEqual(Client(enforce_csrf_checks=True).post("/login/", {}).status_code, 403)
