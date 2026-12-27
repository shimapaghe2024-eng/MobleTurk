from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .models import PHONE_RE, User, normalize_phone


def _err(errors, status=400):
    return JsonResponse({"ok": False, "errors": errors}, status=status)


@require_POST
def login_view(request):
    phone = normalize_phone(request.POST.get("phone"))
    password = request.POST.get("password", "")
    if not PHONE_RE.match(phone):
        return _err({"phone": "شماره موبایل معتبر نیست (مثل 09123456789)"})
    if not User.objects.filter(phone=phone).exists():
        return _err({"phone": "این شماره ثبت‌نام نکرده؛ اول ثبت‌نام کن"})
    user = authenticate(request, username=phone, password=password)
    if user is None:
        return _err({"password": "رمز عبور اشتباه است"})
    # سبد خرید و علاقه‌مندی‌ها (session) هنگام login حفظ شوند
    cart, wish = request.session.get("cart"), request.session.get("wishlist")
    login(request, user)
    if cart:
        request.session["cart"] = cart
    if wish:
        request.session["wishlist"] = wish
    return JsonResponse({"ok": True, "message": f"خوش اومدی {user.full_name} عزیز 🌿"})


@require_POST
def register_view(request):
    name = request.POST.get("full_name", "").strip()
    phone = normalize_phone(request.POST.get("phone"))
    p1, p2 = request.POST.get("password", ""), request.POST.get("password2", "")
    errors = {}
    if len(name) < 3:
        errors["full_name"] = "نام باید حداقل ۳ حرف باشد"
    if not PHONE_RE.match(phone):
        errors["phone"] = "شماره موبایل معتبر نیست"
    elif User.objects.filter(phone=phone).exists():
        errors["phone"] = "این شماره قبلاً ثبت شده؛ وارد شو"
    if len(p1) < 6:
        errors["password"] = "رمز عبور باید حداقل ۶ کاراکتر باشد"
    elif p1 != p2:
        errors["password2"] = "تکرار رمز عبور مطابقت ندارد"
    if errors:
        return _err(errors)
    cart, wish = request.session.get("cart"), request.session.get("wishlist")
    user = User.objects.create_user(phone=phone, password=p1, full_name=name)
    login(request, user, backend="django.contrib.auth.backends.ModelBackend")
    if cart:
        request.session["cart"] = cart
    if wish:
        request.session["wishlist"] = wish
    return JsonResponse({"ok": True, "message": f"حسابت ساخته شد؛ خوش اومدی {name} 🎉"})


@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, "از حسابت خارج شدی؛ به امید دیدار 👋")
    return redirect("core:home")


@login_required
def profile(request):
    user = request.user
    if request.method == "POST":
        user.full_name = request.POST.get("full_name", user.full_name).strip() or user.full_name
        user.email = request.POST.get("email", "").strip()
        user.city = request.POST.get("city", "").strip()
        user.address = request.POST.get("address", "").strip()
        user.postal_code = request.POST.get("postal_code", "").strip()
        new_pass = request.POST.get("new_password", "")
        if new_pass:
            if len(new_pass) < 6:
                messages.warning(request, "رمز عبور جدید باید حداقل ۶ کاراکتر باشد")
                return redirect("accounts:profile")
            user.set_password(new_pass)
            update_session_auth_hash(request, user)
        user.save()
        messages.success(request, "اطلاعات حسابت ذخیره شد 💚")
        return redirect("accounts:profile")
    orders = user.orders.prefetch_related("items")
    return render(request, "accounts/profile.html", {"orders": orders})
