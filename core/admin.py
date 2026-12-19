from django.contrib import admin
from .models import Service, CustomerProfile, Order, OrderStatusHistory, AuditLog

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("title", "price_from", "is_active")
    prepopulated_fields = {"slug": ("title",)}
    list_filter = ("is_active",)
    search_fields = ("title",)

    fields = (
        "title",
        "slug",
        "short_description",
        "description",
        "price_from",
        "image_url",
        "is_active",
    )

class OrderStatusHistoryInline(admin.TabularInline):
    model = OrderStatusHistory
    extra = 0
    readonly_fields = ("old_status", "new_status", "changed_by", "note", "created_at")

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "phone", "service", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("name", "phone", "customer__username")
    inlines = [OrderStatusHistoryInline]

@admin.register(CustomerProfile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "phone")

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "actor", "action", "object_type", "object_id", "ip_address")
    list_filter = ("action", "created_at")
    readonly_fields = ("actor", "action", "object_type", "object_id", "ip_address", "details", "created_at")
    def has_add_permission(self, request):
        return False
    def has_change_permission(self, request, obj=None):
        return False
