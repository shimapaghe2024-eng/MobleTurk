from django.contrib import admin
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.utils.html import format_html

from .jalali import jdate
from .models import (Banner, Brand, ContactMessage, Feature, NewsletterSubscriber, SiteSettings,
                     Slide, Stat, TimelineEvent, TrustBadge, Value)


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        ("هویت برند", {"fields": ("store_name", "brand_latin", "tagline", "logo", "meta_description")}),
        ("اطلاعات تماس", {"fields": ("topbar_text", "phone", "mobile", "email", "address", "working_hours", "map_embed_url")}),
        ("شبکه‌های اجتماعی", {"fields": ("instagram", "telegram", "whatsapp", "linkedin")}),
        ("فروش و ارسال", {"fields": ("free_shipping_threshold", "shipping_cost", "products_per_page", "promo_title", "promo_subtitle")}),
        ("بخش‌های صفحه اصلی (روشن / خاموش)", {"fields": (
            "show_slider", "show_features", "show_categories", "show_amazing_offer", "amazing_min_discount",
            "show_banners", "show_bestsellers", "bestseller_count", "show_brands", "show_about_teaser",
            "about_teaser_title", "about_teaser_text")}),
        ("گالری «مبلمان در خانه شما»", {"fields": (
            "show_gallery", "gallery_home_count", "gallery_title", "gallery_intro", "gallery_auto_approve")}),
        ("صفحه درباره ما", {"fields": ("about_hero_title", "about_hero_text", "about_story_title", "about_story", "about_image")}),
        ("فوتر", {"fields": ("footer_about", "copyright_text")}),
    )

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        obj = SiteSettings.load()
        return HttpResponseRedirect(reverse("admin:core_sitesettings_change", args=[obj.pk]))


class OrderedAdmin(admin.ModelAdmin):
    list_editable = ("order", "is_active")


@admin.register(Slide)
class SlideAdmin(OrderedAdmin):
    list_display = ("thumb", "title", "tag", "link", "order", "is_active")
    list_display_links = ("thumb", "title")

    @admin.display(description="تصویر")
    def thumb(self, obj):
        return format_html('<img src="{}" style="height:46px;border-radius:8px">', obj.image.url) if obj.image else "—"


@admin.register(Banner)
class BannerAdmin(OrderedAdmin):
    list_display = ("title", "subtitle", "link", "order", "is_active")


@admin.register(Feature)
class FeatureAdmin(OrderedAdmin):
    list_display = ("title", "subtitle", "icon", "order", "is_active")


@admin.register(Brand)
class BrandAdmin(OrderedAdmin):
    list_display = ("name", "link", "order", "is_active")


@admin.register(Stat)
class StatAdmin(OrderedAdmin):
    list_display = ("title", "number", "suffix", "place", "order", "is_active")
    list_filter = ("place",)


@admin.register(Value)
class ValueAdmin(OrderedAdmin):
    list_display = ("title", "text", "icon", "order", "is_active")


@admin.register(TimelineEvent)
class TimelineAdmin(OrderedAdmin):
    list_display = ("year", "text", "order", "is_active")


@admin.register(TrustBadge)
class TrustBadgeAdmin(OrderedAdmin):
    list_display = ("text", "icon", "order", "is_active")


@admin.action(description="علامت‌گذاری به‌عنوان خوانده‌شده")
def mark_read(modeladmin, request, queryset):
    queryset.update(is_read=True)


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("name", "contact_info", "subject", "short", "is_read", "date")
    list_editable = ("is_read",)
    list_filter = ("is_read", "subject")
    search_fields = ("name", "contact_info", "message")
    readonly_fields = ("name", "contact_info", "subject", "message", "created_at")
    actions = [mark_read]

    def has_add_permission(self, request):
        return False

    @admin.display(description="پیام")
    def short(self, obj):
        return obj.message[:60]

    @admin.display(description="تاریخ", ordering="created_at")
    def date(self, obj):
        return jdate(obj.created_at, with_time=True)


@admin.register(NewsletterSubscriber)
class NewsletterAdmin(admin.ModelAdmin):
    list_display = ("email", "date")
    search_fields = ("email",)

    @admin.display(description="تاریخ عضویت", ordering="created_at")
    def date(self, obj):
        return jdate(obj.created_at)
