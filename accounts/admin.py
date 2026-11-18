from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):

    fieldsets = UserAdmin.fieldsets + (
        ('GORA Information', {
            'fields': ('full_name', 'contact_number', 'role')
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('GORA Information', {
            'fields': ('full_name', 'email', 'contact_number', 'role')
        }),
    )
