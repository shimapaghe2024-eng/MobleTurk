from django.contrib import admin, messages
from django.utils.html import format_html

from apps.core.jalali import jdate
from apps.core.templatetags.ts_tags import price as fmt_price

from .models import (Category, Color, Coupon, GlobalSpec, Order, OrderItem, Product, ProductImage,
                     ProductSpec, Review, SubCategory)


class SubCategoryInline(admin.TabularInline):
    model = SubCategory
    extra = 1


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "icon", "products_count", "order", "is_active")
    list_editable = ("order", "is_active")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [SubCategoryInline]

    @admin.display(description="تعداد محصول")
    def products_count(self, obj):
        return obj.products.count()


@admin.register(Color)
class ColorAdmin(admin.ModelAdmin):
    list_display = ("name", "swatch", "hex_code")

    @admin.display(description="نمونه")
    def swatch(self, obj):
        return format_html('<span style="display:inline-block;width:26px;height:26px;border-radius:50%;'
                           'background:{};border:1px solid #ccc"></span>', obj.hex_code)


@admin.register(GlobalSpec)
class GlobalSpecAdmin(admin.ModelAdmin):
    list_display = ("key", "value", "order")
    list_editable = ("order",)


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 2
    readonly_fields = ("preview",)
    fields = ("image", "preview", "order")

    @admin.display(description="پیش‌نمایش")
    def preview(self, obj):
        if obj.pk and obj.image:
            return format_html('<img src="{}" style="height:60px;border-radius:8px">', obj.image.url)
        return "—"


class ProductSpecInline(admin.TabularInline):
    model = ProductSpec
    extra = 3


@admin.action(description="فعال کردن محصولات انتخاب‌شده")
def make_active(modeladmin, request, queryset):
    queryset.update(is_active=True)


@admin.action(description="غیرفعال کردن محصولات انتخاب‌شده")
def make_inactive(modeladmin, request, queryset):
    queryset.update(is_active=False)


@admin.action(description="حذف تخفیف محصولات انتخاب‌شده")
def clear_discount(modeladmin, request, queryset):
    queryset.update(discount_percent=0)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("thumb", "name", "category", "price_display", "discount_percent", "stock", "badge", "is_active")
    list_display_links = ("thumb", "name")
    list_editable = ("discount_percent", "stock", "is_active")
    list_filter = ("is_active", "category", "badge", "colors")
    search_fields = ("name", "name_en")
    prepopulated_fields = {}
    filter_horizontal = ("colors",)
    inlines = [ProductImageInline, ProductSpecInline]
    actions = [make_active, make_inactive, clear_discount]
    list_per_page = 25
    fieldsets = (
        ("اطلاعات اصلی", {"fields": ("name", "name_en", "slug", "category", "subcategory", "badge", "is_active")}),
        ("قیمت و موجودی", {"fields": ("price", "discount_percent", "stock")}),
        ("ویژگی‌ها", {"fields": ("colors", "description")}),
        ("آمار نمایشی", {"fields": ("rating", "reviews_count", "sold_count"), "classes": ("collapse",)}),
    )

    @admin.display(description="تصویر")
    def thumb(self, obj):
        return format_html('<img src="{}" style="height:44px;width:58px;object-fit:cover;border-radius:8px">', obj.main_image_url)

    @admin.display(description="قیمت (تومان)", ordering="price")
    def price_display(self, obj):
        return fmt_price(obj.price)


@admin.action(description="تأیید دیدگاه‌های انتخاب‌شده")
def approve_reviews(modeladmin, request, queryset):
    queryset.update(is_approved=True)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("name", "product", "short_text", "rating", "is_approved", "date")
    list_editable = ("is_approved",)
    list_filter = ("is_approved", "rating")
    search_fields = ("name", "text", "product__name")
    actions = [approve_reviews]

    @admin.display(description="متن")
    def short_text(self, obj):
        return obj.text[:60]

    @admin.display(description="تاریخ", ordering="created_at")
    def date(self, obj):
        return jdate(obj.created_at)


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ("code", "percent", "min_order", "expires_at", "used_count", "is_active")
    list_editable = ("is_active",)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("product", "name", "color", "unit_price", "quantity")
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


def _set_status(status, label):
    @admin.action(description=f"تغییر وضعیت به «{label}»")
    def action(modeladmin, request, queryset):
        n = queryset.update(status=status)
        modeladmin.message_user(request, f"{n} سفارش به «{label}» تغییر کرد.", messages.SUCCESS)
    action.__name__ = f"mark_{status}"
    return action


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("tracking_code", "full_name", "phone", "city", "total_display", "status", "date")
    list_editable = ("status",)
    list_filter = ("status", "city", "created_at")
    search_fields = ("tracking_code", "full_name", "phone", "address")
    inlines = [OrderItemInline]
    date_hierarchy = "created_at"
    actions = [_set_status("paid", "پرداخت شده"), _set_status("processing", "در حال آماده‌سازی"),
               _set_status("shipped", "ارسال شد"), _set_status("delivered", "تحویل داده شد"),
               _set_status("cancelled", "لغو شد")]
    readonly_fields = ("tracking_code", "user", "subtotal", "discount", "coupon_code", "shipping", "total", "created_at")
    fieldsets = (
        ("سفارش", {"fields": ("tracking_code", "user", "status", "created_at")}),
        ("گیرنده", {"fields": ("full_name", "phone", "city", "address", "postal_code", "note")}),
        ("مبالغ", {"fields": ("subtotal", "discount", "coupon_code", "shipping", "total")}),
        ("مدیریت", {"fields": ("admin_note",)}),
    )

    @admin.display(description="مبلغ (تومان)", ordering="total")
    def total_display(self, obj):
        return fmt_price(obj.total)

    @admin.display(description="تاریخ", ordering="created_at")
    def date(self, obj):
        return jdate(obj.created_at, with_time=True)
