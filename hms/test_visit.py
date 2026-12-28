from io import StringIO
from django.core.management import call_command
from datetime import time
from django.utils import timezone
from .models import Appointment, Consultation, Invoice, Payment, User
from .tests import PW, Flows as Base

class Visit(Base.__bases__[0]):
    setUp, patient = Base.setUp, Base.patient

    def test_consult_bill_and_access(self):
        a = Appointment.objects.create(patient=self.p1, doctor=self.doc, date=timezone.localdate(), time=time(9), reason="x", status="in_consultation")
        url = f"/visit/{a.pk}/"
        self.client.force_login(self.doc.user)
        data = {"kind": "consult", "complaint": "c", "allergies": "None known", "diagnosis": "Viral fever", "treatment": "rest",
                "medicines-TOTAL_FORMS": "1", "medicines-INITIAL_FORMS": "0", "medicines-0-name": "Paracetamol 500 mg",
                "medicines-0-dosage": "1 tablet", "medicines-0-route": "Oral", "medicines-0-frequency": "Twice daily", "medicines-0-days": "3"}
        self.client.post(url, data)
        self.assertEqual(Consultation.objects.get().medicines.count(), 1)
        self.assertEqual(self.client.post(url, data).status_code, 403)
        self.client.force_login(self.p2.user)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.force_login(User.objects.create_user("acc", "c@x.in", PW, role="accountant"))
        self.assertNotContains(self.client.get(url), "Viral fever")
        self.client.post(url, {"kind": "invoice", "description": "Consultation", "amount": "500"})
        self.client.post(url, {"kind": "payment", "amount": "600", "method": "Cash"})
        self.assertFalse(Payment.objects.exists())
        self.client.post(url, {"kind": "payment", "amount": "200", "method": "UPI"})
        self.assertEqual(Invoice.objects.get().status, "Partially paid")

        pay = Payment.objects.get()
        self.assertEqual(self.client.get(f"/receipts/{pay.pk}/").status_code, 403)
        self.client.force_login(User.objects.create_user("desk", "r@x.in", PW, role="receptionist"))
        self.assertContains(self.client.get(f"/receipts/{pay.pk}/"), "RCPT-")
        self.client.force_login(self.p2.user)
        self.assertEqual(self.client.get(f"/receipts/{pay.pk}/").status_code, 404)

    def test_history_login_and_demo(self):
        self.client.force_login(self.p1.user)
        self.client.post("/history/", {"allergies": "Penicillin"})
        self.assertEqual(self.p1.medicalhistory.allergies, "Penicillin")
        self.client.force_login(self.doc.user)
        self.assertEqual(self.client.get("/history/").status_code, 403)
        self.client.logout()
        self.assertContains(self.client.get("/login/"), "One login")
        with self.settings(DEBUG=True):
            call_command("seed_demo", password=PW, stdout=StringIO())
        self.assertTrue(self.client.login(username="demo_nurse", password=PW))
