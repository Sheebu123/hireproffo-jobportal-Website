from django.contrib import admin
from .models import Application, Job


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ("title", "location", "experience", "is_active", "created_at")
    list_filter = ("is_active", "location")
    search_fields = ("title", "location", "description")


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ("full_name", "user", "job", "status", "created_at", "updated_at")
    list_filter = ("status", "job")
    search_fields = ("full_name", "user__username", "job__title", "remark")
