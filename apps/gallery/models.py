from django.conf import settings
from django.db import models


class HomePhoto(models.Model):
    STATUS = [("pending", "در انتظار تأیید"), ("approved", "منتشر شده"), ("rejected", "رد شده")]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="کاربر")
    name = models.CharField("نام مشتری", max_length=80)
    city = models.CharField("شهر", max_length=60)
    product = models.ForeignKey("shop.Product", on_delete=models.SET_NULL, null=True, blank=True, verbose_name="محصول خریداری‌شده")
    product_text = models.CharField("نام مبل (متن آزاد)", max_length=160, blank=True,
                                    help_text="اگر محصول بالا انتخاب نشده این متن نمایش داده می‌شود")
    caption = models.CharField("توضیح کوتاه", max_length=200, blank=True)
    image = models.ImageField("عکس خانه", upload_to="gallery/")
    likes = models.PositiveIntegerField("تعداد لایک", default=0)
    status = models.CharField("وضعیت", max_length=10, choices=STATUS, default="pending")
    created_at = models.DateTimeField("تاریخ ارسال", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "عکس مشتری"
        verbose_name_plural = "عکس‌های «مبلمان در خانه شما»"

    def __str__(self):
        return f"{self.name} — {self.city}"

    @property
    def product_label(self):
        return self.product.name if self.product else self.product_text
