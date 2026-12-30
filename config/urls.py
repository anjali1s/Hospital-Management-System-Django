from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import path
from hms import views

form = {"template_name": "form.html"}
urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.home, name="dashboard"),
    path("receipts/", views.receipts, name="receipts"),
    path("receipts/<int:pk>/", views.receipts, name="receipt"),
    path("register/", views.register, name="register"),
    path("login/", auth.LoginView.as_view(template_name="login.html"), name="login"),
    path("logout/", auth.LogoutView.as_view(), name="logout"),
    path("password/", auth.PasswordChangeView.as_view(success_url="/", extra_context={"title": "Change password"}, **form), name="password"),
    path("visit/<int:pk>/", views.visit, name="visit"),
    path("history/", views.history, name="history"),
    path("book/", views.book, name="book"),
    path("appointment/<int:pk>/<str:status>/", views.change_status, name="status"),
    path("services/", views.services, name="services"),
    path("facilities/", views.facilities, name="facilities"),
    path("contact/", views.contact, name="contact"),
]
