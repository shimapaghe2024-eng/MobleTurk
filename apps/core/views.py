import re

from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST
from django.views.decorators.cache import cache_page

from apps.gallery.models import HomePhoto
from apps.shop.models import Category, Product

from .models import (Banner, Brand, ContactMessage, Feature, NewsletterSubscriber, SiteSettings, Slide,
                     Stat, TimelineEvent, Value)


def home(request):
    s = SiteSettings.load()
    products = Product.objects.filter(is_active=True).select_related("category").prefetch_related("images")
    ctx = {
        "slides": Slide.objects.filter(is_active=True) if s.show_slider else [],
        "features": Feature.objects.filter(is_active=True) if s.show_features else [],
        "banners": Banner.objects.filter(is_active=True) if s.show_banners else [],
        "brands": Brand.objects.filter(is_active=True) if s.show_brands else [],
        "home_stats": Stat.objects.filter(is_active=True, place="home"),
        "amazing": products.filter(discount_percent__gte=s.amazing_min_discount)[:10] if s.show_amazing_offer else [],
        "bestsellers": products.order_by("-sold_count")[:s.bestseller_count] if s.show_bestsellers else [],
        "upload_products": Product.objects.filter(is_active=True).only("id", "name"),
        "gallery_photos": HomePhoto.objects.filter(status="approved").select_related("product")[:s.gallery_home_count] if s.show_gallery else [],
    }
    return render(request, "core/home.html", ctx)


def about(request):
    return render(request, "core/about.html", {
        "about_stats": Stat.objects.filter(is_active=True, place="about"),
        "values": Value.objects.filter(is_active=True),
        "timeline": TimelineEvent.objects.filter(is_active=True),
    })


def contact(request):
    errors, data = {}, {}
    if request.method == "POST":
        data = {k: request.POST.get(k, "").strip() for k in ("name", "contact_info", "subject", "message")}
        if len(data["name"]) < 3:
            errors["name"] = "نام را کامل وارد کنید"
        if not data["contact_info"]:
            errors["contact_info"] = "راه ارتباطی را وارد کنید"
        if len(data["message"]) < 10:
            errors["message"] = "پیام باید حداقل ۱۰ کاراکتر باشد"
        if data["subject"] not in ContactMessage.SUBJECTS:
            data["subject"] = "سایر"
        if not errors:
            ContactMessage.objects.create(**data)
            messages.success(request, "پیامت رسید! حداکثر تا ۱ ساعت جواب می‌دیم 💚")
            return redirect("core:contact")
    return render(request, "core/contact.html", {"errors": errors, "data": data, "subjects": ContactMessage.SUBJECTS})


@require_POST
def newsletter(request):
    email = request.POST.get("email", "").strip().lower()
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        return JsonResponse({"ok": False, "message": "یک ایمیل معتبر وارد کن"}, status=400)
    NewsletterSubscriber.objects.get_or_create(email=email)
    return JsonResponse({"ok": True, "message": "عضو خبرنامه مبل ترک شدی 🎉"})


_STYLES = [
    ("#0e8a4a", "#e9f6ef", "M4 9v6h1v4h2v-2h10v2h2v-4h1V9c0-1.66-1.34-3-3-3H7C5.34 6 4 7.34 4 9zm3 4c-.83 0-1.5-.67-1.5-1.5S6.17 10 7 10s1.5.67 1.5 1.5S7.83 13 7 13zm10 0c-.83 0-1.5-.67-1.5-1.5S16.17 10 17 10s1.5.67 1.5 1.5S17.83 13 17 13z"),
    ("#6b4a2f", "#f59e0b", "M5 16L3 5l5.5 5L12 4l3.5 6L21 5l-2 11H5zm0 2h14v2H5z"),
    ("#0a6b3a", "#6ee7a0", "M7 13c1.66 0 3-1.34 3-3S8.66 7 7 7s-3 1.34-3 3 1.34 3 3 3zm12-6h-8v7H3V5H1v15h2v-3h18v3h2v-9c0-1.66-1.34-3-3-3z"),
    ("#141414", "#6ee7a0", "M12 2c-1.1 0-2 .9-2 2v6H6V6H4v6h7v4H8v2h8v-2h-3v-4h7V6h-2v4h-4V4c0-1.1-.9-2-2-2z"),
    ("#1e2822", "#e9f6ef", "M20 4H4c-1.11 0-1.99.89-1.99 2L2 18c0 1.11.89 2 2 2h16c1.11 0 2-.89 2-2V6c0-1.11-.89-2-2-2zm0 14H4v-6h16v6zm0-10H4V6h16v2z"),
]


@cache_page(60 * 60 * 24)
def placeholder(request, seed):
    """تصویر جایگزین SVG برای وقتی که عکس واقعی آپلود نشده است."""
    w = 700
    try:
        w = max(200, min(1600, int(request.GET.get("w", 700))))
    except ValueError:
        pass
    h = round(w * 0.75)
    c = _STYLES[sum(ord(ch) for ch in seed) % len(_STYLES)]
    label = (request.GET.get("t") or "مبل ترک")[:30].replace("<", "").replace("&", "")
    svg = (
        f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w} {h}'>"
        f"<defs><linearGradient id='g' x1='0%' y1='0%' x2='100%' y2='100%'><stop offset='0%' stop-color='{c[0]}'/>"
        f"<stop offset='100%' stop-color='{c[0]}' stop-opacity='0.6'/></linearGradient></defs>"
        f"<rect width='{w}' height='{h}' fill='url(#g)'/>"
        f"<circle cx='{w/2}' cy='{w*0.3}' r='{w*0.13}' fill='rgba(255,255,255,0.06)'/>"
        f"<g transform='translate({w/2-60},{w*0.15}) scale(5)'><path fill='{c[1]}' d='{c[2]}'/></g>"
        f"<rect x='0' y='{w*0.65}' width='{w}' height='{w*0.1}' fill='rgba(0,0,0,0.18)'/>"
        f"<text x='{w/2}' y='{w*0.72}' font-family='Tahoma' font-size='18' fill='white' text-anchor='middle' font-weight='bold'>{label}</text></svg>"
    )
    return HttpResponse(svg, content_type="image/svg+xml")
