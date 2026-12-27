import random

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify


class Category(models.Model):
    name = models.CharField("نام دسته", max_length=80)
    slug = models.SlugField("نامک (slug)", max_length=100, unique=True, allow_unicode=True, blank=True,
                            help_text="خالی بگذارید تا خودکار ساخته شود")
    icon = models.CharField("آیکون FontAwesome", max_length=50, default="fa-couch", help_text="مثلاً fa-couch")
    description = models.TextField("توضیح پیش‌فرض محصولات این دسته", blank=True,
                                   help_text="اگر محصولی توضیح نداشته باشد این متن نمایش داده می‌شود")
    order = models.PositiveSmallIntegerField("ترتیب", default=0)
    is_active = models.BooleanField("فعال", default=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "دسته‌بندی"
        verbose_name_plural = "دسته‌بندی‌ها"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True) or f"cat-{random.randint(1000, 9999)}"
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return f"{reverse('shop:list')}?cat={self.slug}"


class SubCategory(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="subcategories", verbose_name="دسته")
    name = models.CharField("نام زیردسته", max_length=80)
    order = models.PositiveSmallIntegerField("ترتیب", default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "زیردسته"
        verbose_name_plural = "زیردسته‌ها"

    def __str__(self):
        return f"{self.category} › {self.name}"


class Color(models.Model):
    name = models.CharField("نام رنگ", max_length=40, unique=True)
    hex_code = models.CharField("کد رنگ", max_length=7, default="#cccccc", help_text="مثلاً #0e8a4a")

    class Meta:
        verbose_name = "رنگ"
        verbose_name_plural = "رنگ‌ها"

    def __str__(self):
        return self.name


class GlobalSpec(models.Model):
    """مشخصات ثابت که در همه محصولات نمایش داده می‌شود (برند، گارانتی، ...)."""
    key = models.CharField("عنوان", max_length=60)
    value = models.CharField("مقدار", max_length=160)
    order = models.PositiveSmallIntegerField("ترتیب", default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "مشخصه عمومی"
        verbose_name_plural = "مشخصات عمومی همه محصولات"

    def __str__(self):
        return f"{self.key}: {self.value}"


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products", verbose_name="دسته‌بندی")
    subcategory = models.ForeignKey(SubCategory, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="زیردسته")
    name = models.CharField("نام محصول", max_length=160)
    name_en = models.CharField("نام انگلیسی", max_length=160, blank=True)
    slug = models.SlugField("نامک (slug)", max_length=200, unique=True, allow_unicode=True, blank=True)
    price = models.PositiveBigIntegerField("قیمت (تومان)")
    discount_percent = models.PositiveSmallIntegerField("درصد تخفیف", default=0, validators=[MaxValueValidator(90)])
    badge = models.CharField("برچسب (مثلاً پرفروش)", max_length=30, blank=True)
    colors = models.ManyToManyField(Color, blank=True, verbose_name="رنگ‌ها")
    description = models.TextField("توضیحات", blank=True)
    rating = models.DecimalField("امتیاز", max_digits=2, decimal_places=1, default=4.5,
                                 validators=[MinValueValidator(0), MaxValueValidator(5)])
    reviews_count = models.PositiveIntegerField("تعداد دیدگاه (نمایشی)", default=0)
    sold_count = models.PositiveIntegerField("تعداد فروش", default=0)
    stock = models.PositiveIntegerField("موجودی", default=100)
    is_active = models.BooleanField("نمایش در سایت", default=True)
    created_at = models.DateTimeField("تاریخ ثبت", auto_now_add=True)

    class Meta:
        ordering = ["-id"]
        verbose_name = "محصول"
        verbose_name_plural = "محصولات"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name_en or self.name, allow_unicode=True) or "product"
            slug, n = base, 1
            while Product.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                n += 1
                slug = f"{base}-{n}"
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("shop:detail", args=[self.pk, self.slug])

    @property
    def final_price(self):
        if not self.discount_percent:
            return self.price
        return round(self.price * (100 - self.discount_percent) / 100 / 1000) * 1000

    @property
    def saving(self):
        return self.price - self.final_price

    @property
    def main_image_url(self):
        img = next(iter(self.images.all()), None)
        if img and img.image:
            return img.image.url
        return reverse("core:placeholder", args=[f"p{self.pk}"]) + f"?t={self.category.name}"

    @property
    def all_image_urls(self):
        urls = [i.image.url for i in self.images.all() if i.image]
        return urls or [self.main_image_url]

    @property
    def effective_description(self):
        return self.description or self.category.description

    @property
    def in_stock(self):
        return self.stock > 0


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images", verbose_name="محصول")
    image = models.ImageField("تصویر", upload_to="products/")
    order = models.PositiveSmallIntegerField("ترتیب", default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "تصویر محصول"
        verbose_name_plural = "تصاویر محصول"


class ProductSpec(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="specs", verbose_name="محصول")
    key = models.CharField("عنوان", max_length=60)
    value = models.CharField("مقدار", max_length=160)
    order = models.PositiveSmallIntegerField("ترتیب", default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "مشخصه فنی"
        verbose_name_plural = "مشخصات فنی"


class Review(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="reviews", verbose_name="محصول")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="کاربر")
    name = models.CharField("نام", max_length=80)
    text = models.TextField("متن دیدگاه")
    rating = models.PositiveSmallIntegerField("امتیاز", default=5, validators=[MinValueValidator(1), MaxValueValidator(5)])
    is_approved = models.BooleanField("تأیید شده", default=False)
    created_at = models.DateTimeField("تاریخ", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "دیدگاه"
        verbose_name_plural = "دیدگاه‌ها"

    def __str__(self):
        return f"{self.name} — {self.product}"


class Coupon(models.Model):
    code = models.CharField("کد تخفیف", max_length=30, unique=True)
    percent = models.PositiveSmallIntegerField("درصد تخفیف", validators=[MinValueValidator(1), MaxValueValidator(90)])
    min_order = models.PositiveBigIntegerField("حداقل مبلغ سفارش (تومان)", default=0)
    expires_at = models.DateTimeField("تاریخ انقضا", null=True, blank=True)
    is_active = models.BooleanField("فعال", default=True)
    used_count = models.PositiveIntegerField("دفعات استفاده", default=0, editable=False)

    class Meta:
        verbose_name = "کد تخفیف"
        verbose_name_plural = "کدهای تخفیف"

    def __str__(self):
        return f"{self.code} ({self.percent}٪)"

    def save(self, *args, **kwargs):
        self.code = self.code.strip().upper()
        super().save(*args, **kwargs)

    def is_valid_for(self, amount):
        if not self.is_active:
            return False, "این کد تخفیف غیرفعال است"
        if self.expires_at and self.expires_at < timezone.now():
            return False, "مهلت این کد تخفیف تمام شده"
        if amount < self.min_order:
            return False, "مبلغ سفارش برای این کد کافی نیست"
        return True, ""


class Order(models.Model):
    STATUS = [
        ("pending", "در انتظار پرداخت/تأیید"),
        ("paid", "پرداخت شده"),
        ("processing", "در حال آماده‌سازی"),
        ("shipped", "ارسال شد"),
        ("delivered", "تحویل داده شد"),
        ("cancelled", "لغو شد"),
    ]
    tracking_code = models.CharField("کد پیگیری", max_length=20, unique=True, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="orders", verbose_name="کاربر")
    full_name = models.CharField("نام گیرنده", max_length=120)
    phone = models.CharField("موبایل", max_length=11)
    city = models.CharField("شهر", max_length=60)
    address = models.TextField("آدرس")
    postal_code = models.CharField("کد پستی", max_length=10, blank=True)
    note = models.TextField("توضیحات مشتری", blank=True)
    subtotal = models.PositiveBigIntegerField("جمع کالاها", default=0)
    discount = models.PositiveBigIntegerField("تخفیف", default=0)
    coupon_code = models.CharField("کد تخفیف", max_length=30, blank=True)
    shipping = models.PositiveBigIntegerField("هزینه ارسال", default=0)
    total = models.PositiveBigIntegerField("مبلغ نهایی", default=0)
    status = models.CharField("وضعیت", max_length=12, choices=STATUS, default="pending")
    admin_note = models.TextField("یادداشت داخلی", blank=True)
    created_at = models.DateTimeField("تاریخ ثبت", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "سفارش"
        verbose_name_plural = "سفارش‌ها"

    def __str__(self):
        return self.tracking_code

    def save(self, *args, **kwargs):
        if not self.tracking_code:
            while True:
                code = f"TS-{random.randint(10000, 99999)}"
                if not Order.objects.filter(tracking_code=code).exists():
                    self.tracking_code = code
                    break
        super().save(*args, **kwargs)


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items", verbose_name="سفارش")
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="محصول")
    name = models.CharField("نام محصول", max_length=160)
    color = models.CharField("رنگ", max_length=40, blank=True)
    unit_price = models.PositiveBigIntegerField("قیمت واحد")
    quantity = models.PositiveIntegerField("تعداد", default=1)

    class Meta:
        verbose_name = "آیتم سفارش"
        verbose_name_plural = "آیتم‌های سفارش"

    @property
    def line_total(self):
        return self.unit_price * self.quantity
