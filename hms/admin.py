from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Doctor, User

@admin.register(User)
class Users(UserAdmin):
    list_display = ["username", "email", "role", "is_active", "last_login"]
    fieldsets = UserAdmin.fieldsets + (("Hospital", {"fields": ("role", "phone")}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("Hospital", {"fields": ("first_name", "last_name", "email", "phone", "role")}),)

admin.site.register(Doctor)
