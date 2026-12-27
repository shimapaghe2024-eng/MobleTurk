from django import template
from django.utils.html import format_html
from django.utils.safestring import mark_safe

from apps.core import jalali

register = template.Library()


@register.filter
def fa(value):
    """ارقام انگلیسی → فارسی."""
    return jalali.fa_digits(value)


@register.filter
def price(value):
    try:
        n = int(value)
    except (TypeError, ValueError):
        return value
    return jalali.fa_digits(f"{n:,}".replace(",", "٬"))


@register.filter
def jdate(value, mode=""):
    return jalali.jdate(value, with_time="time" in mode, words="words" in mode)


@register.filter
def lines(value):
    return [l.strip() for l in str(value).splitlines() if l.strip()]


@register.simple_tag
def stars(rating):
    try:
        r = float(rating)
    except (TypeError, ValueError):
        r = 0
    out = []
    for i in range(1, 6):
        if r >= i:
            out.append('<i class="fa-solid fa-star"></i>')
        elif r >= i - 0.5:
            out.append('<i class="fa-solid fa-star-half-stroke"></i>')
        else:
            out.append('<i class="fa-regular fa-star"></i>')
    return format_html('<span class="stars">{}</span>', mark_safe("".join(out)))


@register.simple_tag(takes_context=True)
def qs_replace(context, **kwargs):
    """ساخت query-string فعلی با تغییر چند پارامتر (برای صفحه‌بندی و مرتب‌سازی)."""
    params = context["request"].GET.copy()
    for k, v in kwargs.items():
        if v in (None, ""):
            params.pop(k, None)
        else:
            params[k] = v
    s = params.urlencode()
    return "?" + s if s else "?"
