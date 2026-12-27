from .models import Brand, SiteSettings, TrustBadge


def site(request):
    from apps.shop.cart import Cart, wishlist_ids
    from apps.shop.models import Category

    return {
        "site": SiteSettings.load(),
        "nav_categories": Category.objects.filter(is_active=True).prefetch_related("subcategories"),
        "nav_brands": Brand.objects.filter(is_active=True),
        "trust_badges": TrustBadge.objects.filter(is_active=True),
        "cart_count": len(Cart(request)),
        "wish_count": len(wishlist_ids(request)),
        "wish_ids": wishlist_ids(request),
    }
