from datetime import date, datetime, timedelta
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, transaction
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from .forms import AccountForm, ConsultForm, HistoryForm, InvoiceForm, Medicines, PatientForm, PaymentForm, VitalsForm,  ContactForm
from .models import ACTIVE, Appointment, Consultation, Doctor, Invoice, MedicalHistory, Patient, Payment

DESK = ("admin", "receptionist")
# current status -> {new status: roles allowed}
FLOW = {
    "requested": {"confirmed": ("doctor", *DESK), "rejected": ("doctor", *DESK), "cancelled": ("patient", *DESK)},
    "confirmed": {"checked_in": DESK, "cancelled": ("patient", *DESK), "no_show": DESK},
    "checked_in": {"in_consultation": ("doctor",)},
}

def visible(user):
    qs = Appointment.objects.select_related("patient__user", "doctor__user")
    if user.role in DESK:
        return qs
    if user.role == "doctor":
        return qs.filter(doctor__user=user)
    if user.role == "patient":
        return qs.filter(patient__user=user)
    if user.role == "nurse":
        return qs.filter(status__in=["checked_in", "in_consultation"])
    if user.role == "accountant":
        return qs.filter(status="completed")
    return qs.none()

def register(request):
    """Self-registration, also used by reception for walk-ins."""
    desk = request.user.is_authenticated and request.user.role in DESK
    if request.user.is_authenticated and not desk:
        return redirect("dashboard")
    account, profile = AccountForm(request.POST or None), PatientForm(request.POST or None)
    if request.method == "POST" and all([account.is_valid(), profile.is_valid()]):
        with transaction.atomic():
            user = account.save()
            profile.instance.user = user
            profile.save()
        messages.success(request, "Patient registered successfully.")
        if not desk:
            login(request, user)
        return redirect("dashboard")
    return render(request, "form.html", {"title": "Register patient", "forms": [account, profile]})

@login_required
def dashboard(request):
    qs = visible(request.user)
    rows = [(a, [s for s, roles in FLOW.get(a.status, {}).items() if request.user.role in roles]) for a in qs]
    today = qs.filter(date=timezone.localdate())
    stats = {"Today": today.filter(status__in=ACTIVE).count(), "Pending requests": qs.filter(status="requested").count(),
             "Completed": qs.filter(status="completed").count()}
    total = qs.count()
    chart = [(s["status"].replace("_", " ").title(), s["n"], round(100 * s["n"] / total))
             for s in qs.values("status").annotate(n=Count("id")).order_by("status")]
    return render(request, "dashboard.html", {"rows": rows, "stats": stats, "chart": chart})

def free_slots(doctor, day):
    step = timedelta(minutes=doctor.slot_minutes)
    at, end = datetime.combine(day, doctor.start), datetime.combine(day, doctor.end)
    taken = set(Appointment.objects.filter(doctor=doctor, date=day, status__in=ACTIVE).values_list("time", flat=True))
    now = timezone.localtime().replace(tzinfo=None)
    slots = []
    while at + step <= end:
        if at > now and at.time() not in taken:
            slots.append(at.strftime("%H:%M"))
        at += step
    return slots

@login_required
def book(request):
    if request.user.role not in ("patient", *DESK):
        raise PermissionDenied
    data = request.POST if request.method == "POST" else request.GET
    ctx = {"doctors": Doctor.objects.filter(active=True, user__is_active=True).select_related("user"),
           "patients": Patient.objects.select_related("user") if request.user.role in DESK else None,
           "today": timezone.localdate().isoformat(), "data": data}
    if data.get("doctor") and data.get("date"):
        try:
            doctor = ctx["doctors"].get(pk=int(data["doctor"]))
            day = date.fromisoformat(data["date"])
            ctx["slots"] = free_slots(doctor, day)
        except (ValueError, OverflowError, Doctor.DoesNotExist):
            messages.error(request, "Choose a valid doctor and date.")
            return render(request, "book.html", ctx)
        if request.method == "POST":
            if request.user.role in DESK:
                pid = data.get("patient", "")
                patient = Patient.objects.filter(pk=pid).first() if pid.isdecimal() else None
            else:
                patient = Patient.objects.filter(user=request.user).first()
            reason = data.get("reason", "").strip()
            if not patient or not reason or len(reason) > 300:
                messages.error(request, "Select a patient and enter a reason of up to 300 characters.")
            elif data.get("time") not in ctx["slots"]:
                messages.error(request, "This appointment slot is no longer available.")
            else:
                try:
                    with transaction.atomic():
                        Appointment.objects.create(patient=patient, doctor=doctor, date=day, time=data["time"], reason=reason)
                except IntegrityError:
                    messages.error(request, "This slot was just taken, or the patient already has a booking at that time.")
                else:
                    messages.success(request, "Appointment requested.")
                    return redirect("dashboard")
    return render(request, "book.html", ctx)

@login_required
@require_POST
def change_status(request, pk, status):
    appt = get_object_or_404(visible(request.user), pk=pk)
    if request.user.role not in FLOW.get(appt.status, {}).get(status, ()):
        raise PermissionDenied
    changed = Appointment.objects.filter(pk=pk, status=appt.status).update(status=status)
    if changed:
        messages.success(request, "Appointment updated.")
    else:
        messages.error(request, "The appointment changed. Please try again.")
    return redirect("dashboard")

BILLING = ("admin", "receptionist", "accountant")

@login_required
def visit(request, pk):
    with transaction.atomic():
        appt = get_object_or_404(visible(request.user), pk=pk)
        role, kind = request.user.role, request.POST.get("kind")
        consult = Consultation.objects.filter(appointment=appt).first()
        invoice = Invoice.objects.filter(appointment=appt).first()
        forms = {}
        def data(name):
            return request.POST if kind == name else None
        if role == "nurse":
            forms["vitals"] = VitalsForm(data("vitals"))
        if role == "doctor" and appt.status == "in_consultation" and not consult:
            forms["consult"] = ConsultForm(data("consult"))
        if role in BILLING and appt.status == "completed":
            if not invoice:
                forms["invoice"] = InvoiceForm(data("invoice"))
            elif invoice.balance > 0:
                forms["payment"] = PaymentForm(data("payment"), initial={"amount": invoice.balance})
        medicines = Medicines(data("consult"), instance=Consultation()) if "consult" in forms else None
        if request.method == "POST":
            form = forms.get(kind)
            if not form:
                raise PermissionDenied
            valid = form.is_valid()
            if kind == "consult":
                valid = medicines.is_valid() and valid
            if valid and kind == "payment" and form.cleaned_data["amount"] > invoice.balance:
                form.add_error("amount", "Payment cannot exceed the balance.")
                valid = False
            if valid:
                obj = form.save(commit=False)
                if kind == "payment":
                    obj.invoice, obj.received_by = invoice, request.user
                else:
                    obj.appointment = appt
                if kind == "vitals":
                    obj.recorded_by = request.user
                obj.save()
                if kind == "consult":
                    medicines.instance = obj
                    medicines.save()
                    Appointment.objects.filter(pk=appt.pk).update(status="completed")
                messages.success(request, "Saved successfully.")
                return redirect("visit", pk=pk)
    clinical = role in ("doctor", "patient")
    history = Consultation.objects.filter(appointment__patient=appt.patient).exclude(appointment=appt).order_by("-created")
    return render(request, "visit.html", {
        "a": appt, "forms": forms, "medicines": medicines,
        "consult": consult if clinical else None,
        "history": history.prefetch_related("medicines") if role == "doctor" else [],
        "vitals": appt.vitals.all() if clinical or role == "nurse" else [],
        "invoice": invoice if role in BILLING or role == "patient" else None,
    })


def home(request):

    # Redirect logged-in users to their dashboard
    if request.user.is_authenticated:
        return dashboard(request)

    # Get search query from URL
    query = request.GET.get("q", "").strip()

    # Get active doctors
    doctors = Doctor.objects.filter(
        active=True,
        user__is_active=True
    ).select_related("user").order_by("department")

    # Apply search filter
    if query:
        doctors = doctors.filter(
            Q(user__first_name__icontains=query) |
            Q(user__last_name__icontains=query) |
            Q(user__username__icontains=query) |
            Q(department__icontains=query)
        )

    # Debugging output in terminal
    print("Search Query:", query)
    print("Doctors Found:", doctors.count())

    # Send data to homepage
    context = {
        "doctors": doctors,
        "query": query,
    }

    return render(request, "home.html", context)

@login_required
def receipts(request, pk=None):
    role = request.user.role
    if role not in ("receptionist", "admin", "patient"):
        raise PermissionDenied
    qs = Payment.objects.select_related("invoice__appointment__patient__user").order_by("-pk")
    if role == "patient":
        qs = qs.filter(invoice__appointment__patient__user=request.user)
    if pk is None:
        return render(request, "receipts.html", {"payments": qs})
    return render(request, "receipt.html", {"p": get_object_or_404(qs, pk=pk)})

@login_required
def history(request):
    patient = Patient.objects.filter(user=request.user).first()
    if request.user.role != "patient" or not patient:
        raise PermissionDenied
    record = MedicalHistory.objects.filter(patient=patient).first() or MedicalHistory(patient=patient)
    form = HistoryForm(request.POST or None, instance=record)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Medical history saved.")
        return redirect("history")
    return render(request, "form.html", {"title": "Save medical history", "form": form,
                  "note": "Write details, No, or Unknown. Leave blank if you prefer not to say."})




def services(request):
    return render(request, "services.html")


def facilities(request):
    return render(request, "facilities.html")




def contact(request):

    if request.method == "POST":
        form = ContactForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Your message has been sent successfully!"
            )

            return redirect("contact")

        messages.error(
            request,
            "Please correct the errors below."
        )

    else:
        form = ContactForm()

    return render(
        request,
        "contact.html",
        {"form": form}
    )