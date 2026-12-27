import os

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from apps.core.models import SiteSettings
from apps.shop.models import Product

from .models import HomePhoto

MAX_SIZE = 3 * 1024 * 1024
ALLOWED_EXT = {".jpg", ".jpeg", ".png", ".webp", ".gif"}


def gallery_list(request):
    photos = HomePhoto.objects.filter(status="approved").select_related("product")
    liked = set(request.session.get("liked", []))
    return render(request, "gallery/list.html", {
        "photos": photos, "liked": liked,
        "upload_products": Product.objects.filter(is_active=True).only("id", "name"),
    })


@require_POST
def upload(request):
    if not request.user.is_authenticated:
        return JsonResponse({"ok": False, "message": "برای ارسال عکس اول وارد حسابت شو 💚", "login": True}, status=401)
    f = request.FILES.get("image")
    errors = {}
    name = request.POST.get("name", "").strip()
    city = request.POST.get("city", "").strip()
    if not name:
        errors["name"] = "نام را وارد کنید"
    if not city:
        errors["city"] = "شهر را وارد کنید"
    if not f:
        errors["image"] = "یک عکس انتخاب کن"
    elif f.size > MAX_SIZE:
        errors["image"] = "حجم عکس باید کمتر از ۳ مگابایت باشد"
    elif os.path.splitext(f.name)[1].lower() not in ALLOWED_EXT or not (f.content_type or "").startswith("image/"):
        errors["image"] = "فقط فایل عکس مجاز است"
    else:
        try:
            from PIL import Image
            Image.open(f).verify()
            f.seek(0)
        except Exception:
            errors["image"] = "فایل انتخاب‌شده عکس معتبر نیست"
    if errors:
        return JsonResponse({"ok": False, "errors": errors}, status=400)
    product = Product.objects.filter(pk=request.POST.get("product") or 0).first()
    auto = SiteSettings.load().gallery_auto_approve
    HomePhoto.objects.create(
        user=request.user, name=name[:80], city=city[:60], product=product,
        caption=request.POST.get("caption", "").strip()[:200], image=f,
        status="approved" if auto else "pending")
    msg = "عکست منتشر شد! از خریدت توی خونه لذت ببر 🏡💚" if auto else \
          "عکست رسید! بعد از تأیید تیم مبل ترک توی گالری نمایش داده می‌شه 🏡💚"
    return JsonResponse({"ok": True, "message": msg, "published": auto})


@require_POST
def like(request, pk):
    photo = HomePhoto.objects.filter(pk=pk, status="approved").first()
    if not photo:
        return JsonResponse({"ok": False}, status=404)
    liked = list(request.session.get("liked", []))
    if pk in liked:
        liked.remove(pk)
        photo.likes = max(0, photo.likes - 1)
        on = False
    else:
        liked.append(pk)
        photo.likes += 1
        on = True
    photo.save(update_fields=["likes"])
    request.session["liked"] = liked
    return JsonResponse({"ok": True, "on": on, "likes": photo.likes})
