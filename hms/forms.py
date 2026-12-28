from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Consultation, Invoice, MedicalHistory, Medicine, Patient, Payment, User, Vitals

class AccountForm(UserCreationForm):
    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email", "phone"]

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        for name in ("first_name", "last_name", "email", "phone"):
            self.fields[name].required = True

class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        exclude = ["user"]
        widgets = {"date_of_birth": forms.DateInput(attrs={"type": "date"})}


def model_form(m, fields, **widgets):
    return forms.modelform_factory(m, fields=fields, widgets=widgets)

VitalsForm = model_form(Vitals, ["systolic", "diastolic", "pulse", "temperature", "spo2", "height_cm", "weight_kg"])
ConsultForm = model_form(Consultation, ["complaint", "allergies", "diagnosis", "treatment", "follow_up"],
                         follow_up=forms.DateInput(attrs={"type": "date"}))
Medicines = forms.inlineformset_factory(Consultation, Medicine, fields=["name", "dosage", "route", "frequency", "days", "instructions"],
                                        extra=4, can_delete=False)
InvoiceForm = model_form(Invoice, ["description", "amount"])
PaymentForm = model_form(Payment, ["amount", "method"])

HistoryForm = model_form(MedicalHistory, ["conditions", "surgeries", "medications", "allergies", "family_history", "habits"])
