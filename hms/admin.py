from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Doctor, User, ContactMessage

@admin.register(User)
class Users(UserAdmin):
    list_display = ["username", "email", "role", "is_active", "last_login"]
    fieldsets = UserAdmin.fieldsets + (("Hospital", {"fields": ("role", "phone")}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("Hospital", {"fields": ("first_name", "last_name", "email", "phone", "role")}),)

admin.site.register(Doctor)

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'email',
        'phone',
        'subject',
        'created_at',
        'is_resolved'
    )

    list_filter = (
        'is_resolved',
        'created_at',
    )

    search_fields = (
        'name',
        'email',
        'phone',
        'subject',
        'message',
    )

    readonly_fields = ('created_at',)

    list_editable = ('is_resolved',)

    ordering = ('-created_at',)
