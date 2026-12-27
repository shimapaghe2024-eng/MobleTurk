from django.contrib import admin
from django.utils.html import format_html

from apps.core.jalali import jdate

from .models import HomePhoto


@admin.action(description="✅ تأیید و انتشار عکس‌های انتخاب‌شده")
def approve(modeladmin, request, queryset):
    queryset.update(status="approved")


@admin.action(description="⛔ رد عکس‌های انتخاب‌شده")
def reject(modeladmin, request, queryset):
    queryset.update(status="rejected")


@admin.register(HomePhoto)
class HomePhotoAdmin(admin.ModelAdmin):
    list_display = ("thumb", "name", "city", "product_label", "caption", "likes", "status", "date")
    list_editable = ("status",)
    list_filter = ("status", "city")
    search_fields = ("name", "city", "caption", "product_text")
    autocomplete_fields = ("product",)
    actions = [approve, reject]
    readonly_fields = ("preview", "created_at")
    fields = ("preview", "image", "name", "city", "product", "product_text", "caption", "likes", "status", "user", "created_at")

    @admin.display(description="عکس")
    def thumb(self, obj):
        return format_html('<img src="{}" style="height:52px;width:70px;object-fit:cover;border-radius:8px">', obj.image.url) if obj.image else "—"

    @admin.display(description="پیش‌نمایش")
    def preview(self, obj):
        return format_html('<img src="{}" style="max-height:240px;border-radius:12px">', obj.image.url) if obj.pk and obj.image else "—"

    @admin.display(description="تاریخ", ordering="created_at")
    def date(self, obj):
        return jdate(obj.created_at)
