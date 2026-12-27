"""سبد خرید و علاقه‌مندی‌ها بر پایه session (برای کاربر مهمان هم کار می‌کند)."""
from .models import Coupon, Product


class Cart:
    KEY = "cart"

    def __init__(self, request):
        self.session = request.session
        self.data = self.session.get(self.KEY) or {}   # {"<product_id>": {"qty": n, "color": "سبز"}}

    def __len__(self):
        return sum(i["qty"] for i in self.data.values())

    def _save(self):
        self.session[self.KEY] = self.data
        self.session.modified = True

    def add(self, product_id, qty=1, color=""):
        item = self.data.setdefault(str(product_id), {"qty": 0, "color": color})
        item["qty"] = min(item["qty"] + max(1, qty), 20)
        if color:
            item["color"] = color
        self._save()

    def set_qty(self, product_id, qty):
        key = str(product_id)
        if key in self.data:
            if qty <= 0:
                del self.data[key]
            else:
                self.data[key]["qty"] = min(qty, 20)
            self._save()

    def remove(self, product_id):
        self.data.pop(str(product_id), None)
        self._save()

    def clear(self):
        self.data = {}
        self.session.pop("coupon", None)
        self._save()

    def items(self):
        products = Product.objects.filter(pk__in=[int(k) for k in self.data], is_active=True) \
            .select_related("category").prefetch_related("images")
        out = []
        for p in products:
            d = self.data[str(p.pk)]
            out.append({"product": p, "qty": d["qty"], "color": d.get("color", ""), "line_total": p.final_price * d["qty"]})
        return out

    def totals(self, site, request=None):
        items = self.items()
        subtotal = sum(i["product"].price * i["qty"] for i in items)
        after_offers = sum(i["line_total"] for i in items)
        offer_discount = subtotal - after_offers
        coupon, coupon_discount = None, 0
        code = self.session.get("coupon")
        if code:
            coupon = Coupon.objects.filter(code=code).first()
            ok = coupon and coupon.is_valid_for(after_offers)[0]
            if ok:
                coupon_discount = round(after_offers * coupon.percent / 100 / 1000) * 1000
            else:
                coupon = None
                self.session.pop("coupon", None)
        payable_items = after_offers - coupon_discount
        shipping = 0 if (not items or payable_items >= site.free_shipping_threshold) else site.shipping_cost
        return {
            "items": items, "count": sum(i["qty"] for i in items),
            "subtotal": subtotal, "offer_discount": offer_discount,
            "coupon": coupon, "coupon_discount": coupon_discount,
            "discount": offer_discount + coupon_discount,
            "shipping": shipping, "total": payable_items + shipping,
        }


def wishlist_ids(request):
    return request.session.get("wishlist", [])
