from django.contrib import admin
from django.db.models import Count, Sum
from django.utils import timezone


class TurkAdminSite(admin.AdminSite):
    site_header = "پنل مدیریت مبل ترک"
    site_title = "مبل ترک | مدیریت"
    index_title = "داشبورد فروشگاه"
    index_template = "admin/index.html"

    def index(self, request, extra_context=None):
        from apps.accounts.models import User
        from apps.core.models import ContactMessage
        from apps.gallery.models import HomePhoto
        from apps.shop.models import Order, Product, Review

        now = timezone.localtime()
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        paid = Order.objects.exclude(status__in=["cancelled", "pending"])
        stats = [
            ("سفارش‌های در انتظار", Order.objects.filter(status="pending").count(), "fa-hourglass-half", "/admin/shop/order/?status__exact=pending"),
            ("فروش این ماه (تومان)", f"{(paid.filter(created_at__gte=month_start).aggregate(s=Sum('total'))['s'] or 0):,}", "fa-sack-dollar", "/admin/shop/order/"),
            ("عکس‌های منتظر تأیید", HomePhoto.objects.filter(status="pending").count(), "fa-house-chimney", "/admin/gallery/homephoto/?status__exact=pending"),
            ("دیدگاه‌های منتظر تأیید", Review.objects.filter(is_approved=False).count(), "fa-comments", "/admin/shop/review/?is_approved__exact=0"),
            ("پیام‌های خوانده‌نشده", ContactMessage.objects.filter(is_read=False).count(), "fa-envelope", "/admin/core/contactmessage/?is_read__exact=0"),
            ("محصولات فعال", Product.objects.filter(is_active=True).count(), "fa-couch", "/admin/shop/product/"),
            ("محصولات کم‌موجودی", Product.objects.filter(is_active=True, stock__lte=5).count(), "fa-triangle-exclamation", "/admin/shop/product/?o=5"),
            ("کاربران", User.objects.count(), "fa-users", "/admin/accounts/user/"),
        ]
        extra_context = {**(extra_context or {}), "dash_stats": stats,
                         "recent_orders": Order.objects.order_by("-created_at")[:6]}
        return super().index(request, extra_context)
