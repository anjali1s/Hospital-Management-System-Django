from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Consultation, Invoice, MedicalHistory, Medicine, Patient, Payment, User, Vitals
from .models import (
    Consultation, Invoice, MedicalHistory, Medicine,
    Patient, Payment, User, Vitals, ContactMessage
)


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


class ContactForm(forms.ModelForm):

    class Meta:
        model = ContactMessage
        fields = [
            "name",
            "email",
            "phone",
            "subject",
            "message"
        ]

    def clean_name(self):
        name = self.cleaned_data["name"].strip()

        if len(name) < 2:
            raise forms.ValidationError(
                "Name must contain at least 2 characters."
            )

        return name

    def clean_phone(self):
        import re

        phone = self.cleaned_data["phone"].strip()

        if not re.fullmatch(r"\+?[0-9\s()-]{10,16}", phone):
            raise forms.ValidationError(
                "Enter a valid phone number."
            )

        digits = re.sub(r"\D", "", phone)

        if not 10 <= len(digits) <= 15:
            raise forms.ValidationError(
                "Phone number must contain 10 to 15 digits."
            )

        return phone

    def clean_subject(self):
        subject = self.cleaned_data["subject"].strip()

        if len(subject) < 3:
            raise forms.ValidationError(
                "Subject must contain at least 3 characters."
            )

        return subject

    def clean_message(self):
        message = self.cleaned_data["message"].strip()

        if len(message) < 10:
            raise forms.ValidationError(
                "Message must contain at least 10 characters."
            )

        return message