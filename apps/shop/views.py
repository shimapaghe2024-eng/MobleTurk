from functools import wraps
from urllib.parse import quote

from django.contrib import messages
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import F, Q
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.accounts.models import normalize_phone
from apps.core.models import SiteSettings
from apps.core.templatetags.ts_tags import price as fmt_price

from .cart import Cart, wishlist_ids
from .models import Category, Coupon, GlobalSpec, Order, OrderItem, Product, Review


def login_required_modal(view):
    """کاربر مهمان را به صفحه اصلی می‌فرستد و پنجره ورود را باز می‌کند."""
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, "برای ادامه اول وارد حسابت شو")
            return redirect(f"/?login=1&next={quote(request.get_full_path())}")
        return view(request, *args, **kwargs)
    return wrapper


def _active_products():
    return Product.objects.filter(is_active=True).select_related("category").prefetch_related("images")


def product_list(request):
    site = SiteSettings.load()
    cat_slug = request.GET.get("cat", "")
    q = request.GET.get("q", "").strip()
    sort = request.GET.get("sort", "new")
    qs = _active_products()
    category = None
    if cat_slug:
        category = Category.objects.filter(slug=cat_slug, is_active=True).first()
        qs = qs.filter(category=category) if category else qs.none()
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(name_en__icontains=q) | Q(description__icontains=q))
    products = list(qs)
    keys = {
        "cheap": lambda p: p.final_price,
        "expensive": lambda p: -p.final_price,
        "popular": lambda p: -float(p.rating),
        "best": lambda p: -p.sold_count,
    }
    if sort in keys:
        products.sort(key=keys[sort])
    page = Paginator(products, site.products_per_page).get_page(request.GET.get("page"))
    return render(request, "shop/product_list.html", {
        "page": page, "total": len(products), "cat": cat_slug, "category": category, "q": q, "sort": sort,
        "sort_options": [("new", "جدیدترین"), ("cheap", "ارزان‌ترین"), ("expensive", "گران‌ترین"),
                         ("popular", "محبوب‌ترین"), ("best", "پرفروش‌ترین")],
    })


def product_detail(request, pk, slug=None):
    product = get_object_or_404(_active_products().prefetch_related("colors", "specs", "reviews"), pk=pk)
    related = list(_active_products().filter(category=product.category).exclude(pk=pk)[:10])
    if len(related) < 4:
        related += list(_active_products().exclude(category=product.category).exclude(pk=pk)[:4 - len(related)])
    specs = [(s.key, s.value) for s in product.specs.all()] + [(g.key, g.value) for g in GlobalSpec.objects.all()]
    return render(request, "shop/product_detail.html", {
        "product": product,
        "colors": list(product.colors.all()),
        "specs": specs,
        "reviews": [r for r in product.reviews.all() if r.is_approved],
        "related": related,
    })


@require_POST
def review_submit(request, pk):
    product = get_object_or_404(Product, pk=pk, is_active=True)
    text = request.POST.get("text", "").strip()
    name = request.POST.get("name", "").strip() or (request.user.full_name if request.user.is_authenticated else "کاربر مهمان")
    if len(text) < 3:
        messages.warning(request, "متن دیدگاه خیلی کوتاهه")
    else:
        Review.objects.create(product=product, name=name[:80], text=text[:1500],
                              user=request.user if request.user.is_authenticated else None)
        messages.success(request, "دیدگاهت ثبت شد و بعد از تأیید نمایش داده می‌شود؛ ممنون 🌿")
    return redirect(f"{product.get_absolute_url()}#reviews")


def search_suggest(request):
    q = request.GET.get("q", "").strip()
    if len(q) < 2:
        return JsonResponse({"results": []})
    qs = _active_products().filter(Q(name__icontains=q) | Q(name_en__icontains=q))[:6]
    return JsonResponse({"results": [
        {"name": p.name, "url": p.get_absolute_url(), "image": p.main_image_url, "price": fmt_price(p.final_price)}
        for p in qs
    ]})


# ───────────── سبد خرید ─────────────
def _cart_json(request, message="", **extra):
    return JsonResponse({"ok": True, "cart_count": len(Cart(request)), "wish_count": len(wishlist_ids(request)),
                         "message": message, **extra})


@require_POST
def cart_add(request, pk):
    product = get_object_or_404(Product, pk=pk, is_active=True)
    if not product.in_stock:
        return JsonResponse({"ok": False, "message": "این محصول فعلاً موجود نیست"}, status=400)
    try:
        qty = int(request.POST.get("qty", 1))
    except ValueError:
        qty = 1
    Cart(request).add(product.pk, qty, request.POST.get("color", ""))
    return _cart_json(request, "به سبد خرید اضافه شد 🛒")


@require_POST
def cart_update(request, pk):
    cart = Cart(request)
    action = request.POST.get("action")
    current = cart.data.get(str(pk), {}).get("qty", 0)
    if action == "inc":
        cart.set_qty(pk, current + 1)
    elif action == "dec":
        cart.set_qty(pk, current - 1)
    elif action == "remove":
        cart.remove(pk)
    return _cart_json(request, "سبد خرید به‌روز شد")


def cart_detail(request):
    site = SiteSettings.load()
    return render(request, "shop/cart.html", {"cart": Cart(request).totals(site)})


@require_POST
def coupon_apply(request):
    code = request.POST.get("code", "").strip().upper()
    if request.POST.get("remove"):
        request.session.pop("coupon", None)
        messages.info(request, "کد تخفیف حذف شد")
        return redirect("shop:cart")
    site = SiteSettings.load()
    totals = Cart(request).totals(site)
    coupon = Coupon.objects.filter(code=code).first()
    if not coupon:
        messages.warning(request, "کد تخفیف معتبر نیست")
    else:
        ok, why = coupon.is_valid_for(totals["subtotal"] - totals["offer_discount"])
        if ok:
            request.session["coupon"] = coupon.code
            messages.success(request, f"کد تخفیف {coupon.percent}٪ اعمال شد 🎉")
        else:
            messages.warning(request, why)
    return redirect("shop:cart")


@login_required_modal
def checkout(request):
    site = SiteSettings.load()
    cart = Cart(request)
    totals = cart.totals(site)
    if not totals["items"]:
        messages.info(request, "سبد خریدت خالیه")
        return redirect("shop:cart")
    user = request.user
    data = {"full_name": user.full_name, "phone": user.phone, "city": user.city,
            "address": user.address, "postal_code": user.postal_code, "note": ""}
    errors = {}
    if request.method == "POST":
        data = {k: request.POST.get(k, "").strip() for k in data}
        data["phone"] = normalize_phone(data["phone"])
        if len(data["full_name"]) < 3:
            errors["full_name"] = "نام گیرنده را وارد کنید"
        if not (data["phone"].startswith("09") and len(data["phone"]) == 11 and data["phone"].isdigit()):
            errors["phone"] = "شماره موبایل معتبر نیست"
        if not data["city"]:
            errors["city"] = "شهر را وارد کنید"
        if len(data["address"]) < 10:
            errors["address"] = "آدرس کامل را وارد کنید"
        out_of_stock = [i["product"].name for i in totals["items"] if i["product"].stock < i["qty"]]
        if out_of_stock:
            errors["stock"] = "موجودی کافی نیست: " + "، ".join(out_of_stock)
        if not errors:
            with transaction.atomic():
                order = Order.objects.create(
                    user=user, subtotal=totals["subtotal"], discount=totals["discount"],
                    shipping=totals["shipping"], total=totals["total"],
                    coupon_code=totals["coupon"].code if totals["coupon"] else "", **data)
                for i in totals["items"]:
                    p = i["product"]
                    OrderItem.objects.create(order=order, product=p, name=p.name, color=i["color"],
                                             unit_price=p.final_price, quantity=i["qty"])
                    Product.objects.filter(pk=p.pk).update(stock=F("stock") - i["qty"], sold_count=F("sold_count") + i["qty"])
                if totals["coupon"]:
                    Coupon.objects.filter(pk=totals["coupon"].pk).update(used_count=F("used_count") + 1)
                # ذخیره آدرس برای دفعه بعد
                user.city, user.address, user.postal_code = data["city"], data["address"], data["postal_code"]
                user.save(update_fields=["city", "address", "postal_code"])
            cart.clear()
            return redirect("shop:order_done", code=order.tracking_code)
    return render(request, "shop/checkout.html", {"cart": totals, "data": data, "errors": errors})


@login_required_modal
def order_done(request, code):
    order = get_object_or_404(Order.objects.prefetch_related("items"), tracking_code=code, user=request.user)
    return render(request, "shop/order_done.html", {"order": order})


# ───────────── علاقه‌مندی ─────────────
@require_POST
def wishlist_toggle(request, pk):
    get_object_or_404(Product, pk=pk)
    ids = list(wishlist_ids(request))
    if pk in ids:
        ids.remove(pk)
        on, msg = False, "از علاقه‌مندی‌ها حذف شد"
    else:
        ids.append(pk)
        on, msg = True, "به علاقه‌مندی‌ها اضافه شد 💚"
    request.session["wishlist"] = ids
    return _cart_json(request, msg, on=on)


def wishlist(request):
    ids = wishlist_ids(request)
    return render(request, "shop/wishlist.html", {"products": _active_products().filter(pk__in=ids)})
