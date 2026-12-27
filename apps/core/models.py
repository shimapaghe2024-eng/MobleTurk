from django.core.validators import MinValueValidator
from django.db import models


class SiteSettings(models.Model):
    """تنظیمات تکی (singleton) کل سایت؛ همه‌چیز از همین‌جا از ادمین کنترل می‌شود."""

    # برند
    store_name = models.CharField("نام فروشگاه", max_length=80, default="مبل ترک")
    brand_latin = models.CharField("نام لاتین (لوگو)", max_length=40, default="MOBLE TURK",
                                   help_text="کلمه دوم (بعد از فاصله) در لوگو سبز نمایش داده می‌شود؛ مثلاً: MOBLE TURK")
    tagline = models.CharField("شعار زیر لوگو", max_length=120, default="مبل ترک | واردات مستقیم از ترکیه")
    logo = models.ImageField("لوگو (اختیاری)", upload_to="site/", blank=True)
    meta_description = models.CharField("توضیحات سئو", max_length=300,
                                        default="فروشگاه اینترنتی مبل ترک؛ وارد کننده مستقیم مبلمان راحتی، کلاسیک و تختخواب‌شو از ترکیه")

    # نوار بالا و تماس
    topbar_text = models.CharField("متن نوار بالای سایت", max_length=160,
                                   default="ارسال و نصب رایگان برای خرید بالای ۵ میلیون تومان")
    phone = models.CharField("تلفن فروشگاه", max_length=40, default="۰۲۱-۹۱۰۰۸۸۰۰")
    mobile = models.CharField("موبایل / واتساپ", max_length=40, default="۰۹۱۲۳۴۵۶۷۸۹")
    email = models.EmailField("ایمیل", default="info@turksofa.ir")
    address = models.CharField("آدرس", max_length=300, default="تهران، جاده مخصوص کرج، مجموعه مبلمان ایران، سالن ۳، پلاک ۱۲")
    working_hours = models.CharField("ساعت کاری", max_length=120, default="شنبه تا پنجشنبه ۹ تا ۲۱")
    map_embed_url = models.URLField("آدرس embed نقشه", max_length=500, blank=True,
                                    default="https://www.openstreetmap.org/export/embed.html?bbox=51.30%2C35.68%2C51.50%2C35.78&layer=mapnik&marker=35.73%2C51.40")
    instagram = models.URLField("اینستاگرام", blank=True)
    telegram = models.URLField("تلگرام", blank=True)
    whatsapp = models.URLField("واتساپ", blank=True)
    linkedin = models.URLField("لینکدین", blank=True)

    # فروش
    free_shipping_threshold = models.PositiveBigIntegerField("حداقل خرید برای ارسال رایگان (تومان)", default=5_000_000)
    shipping_cost = models.PositiveIntegerField("هزینه ارسال و نصب (تومان)", default=149_000)
    products_per_page = models.PositiveSmallIntegerField("تعداد محصول در هر صفحه", default=8)
    promo_title = models.CharField("عنوان کارت تخفیف", max_length=80, default="۱۵٪ تخفیف اولین خرید")
    promo_subtitle = models.CharField("زیرعنوان کارت تخفیف", max_length=80, default="با کد تخفیف TURK15")

    # بخش‌های صفحه اصلی
    show_slider = models.BooleanField("نمایش اسلایدر", default=True)
    show_features = models.BooleanField("نمایش نوار ویژگی‌ها", default=True)
    show_categories = models.BooleanField("نمایش دسته‌بندی‌ها", default=True)
    show_amazing_offer = models.BooleanField("نمایش «پیشنهاد شگفت‌انگیز»", default=False,
                                             help_text="به درخواست شما به‌صورت پیش‌فرض غیرفعال است.")
    amazing_min_discount = models.PositiveSmallIntegerField("حداقل تخفیف برای پیشنهاد شگفت‌انگیز (٪)", default=15)
    show_banners = models.BooleanField("نمایش بنرها", default=True)
    show_bestsellers = models.BooleanField("نمایش پرفروش‌ترین‌ها", default=True)
    bestseller_count = models.PositiveSmallIntegerField("تعداد پرفروش‌ترین‌ها", default=8)
    show_gallery = models.BooleanField("نمایش «مبلمان در خانهٔ شما» در صفحه اصلی", default=True)
    gallery_home_count = models.PositiveSmallIntegerField("تعداد عکس‌ها در صفحه اصلی", default=4)
    gallery_title = models.CharField("عنوان بخش گالری", max_length=80, default="مبلمان در خانهٔ شما")
    gallery_intro = models.TextField("متن معرفی گالری", default="مشتری‌های مبل ترک عکس مبلمانشون رو توی خونه‌شون فرستادن؛ ببین هر مدل توی فضای واقعی خونه چطوری می‌شینه!")
    gallery_auto_approve = models.BooleanField("انتشار خودکار عکس‌های ارسالی مشتری", default=False,
                                               help_text="اگر خاموش باشد، هر عکس بعد از تأیید شما در ادمین منتشر می‌شود.")
    show_brands = models.BooleanField("نمایش نوار برندها", default=True)
    show_about_teaser = models.BooleanField("نمایش بخش «درباره ما» در صفحه اصلی", default=True)
    about_teaser_title = models.CharField("عنوان بخش درباره ما (خانه)", max_length=140, default="۱۲ سال تجربهٔ واردات مستقیم از ترکیه 🇹🇷")
    about_teaser_text = models.TextField("متن بخش درباره ما (خانه)", default="مبل ترک با همکاری مستقیم با کارخانه‌های برتر استانبول و بورسا، مبلمان را بدون واسطه و با قیمت کارخانه به خانه‌های ایرانی می‌آورد؛ با گارانتی ۲۴ ماهه و نصب رایگان.")

    # درباره ما
    about_hero_title = models.CharField("عنوان صفحه درباره ما", max_length=140, default="دربارهٔ مبل ترک | TURK SOFA")
    about_hero_text = models.TextField("متن بالای صفحه درباره ما", default="از سال ۱۳۹۲ تا امروز، بزرگ‌ترین دغدغه‌امون یک چیز بوده: مبلمان باکیفیت ترکیه‌ای، با قیمت منصفانه، توی خانهٔ هر ایرانی.")
    about_story_title = models.CharField("عنوان قصه", max_length=100, default="قصهٔ مبل ترک")
    about_story = models.TextField("متن قصه (هر پاراگراف در یک خط)", default=(
        "سال ۱۳۹۲ با یک کانتینر مبلمان از استانبول شروع کردیم؛ امروز با ۴ شعبه فعال و بیش از ۴۵۰ مدل محصول، یکی از بزرگ‌ترین فروشگاه‌های آنلاین مبلمان کشوریم.\n"
        "همهٔ محصولات ما مستقیم از کارخانه‌های معتبر ترکیه (استیکبال، بلونا، انزا هوم و دُغتاش) وارد می‌شود؛ بدون واسطه، بدون گرانی اضافه. تیم فنی ما هر کالا را قبل از ارسال کنترل کیفیت می‌کند و نصاب‌های ما مبل را در خانهٔ شما سر جای درستش می‌چینند.\n"
        "باور ما ساده است: مبلمان خوب نباید لوکس‌ترین خرید خانه باشد، باید هوشمندانه‌ترینش باشد."))
    about_image = models.ImageField("تصویر صفحه درباره ما", upload_to="site/", blank=True)

    # فوتر
    footer_about = models.TextField("متن معرفی فوتر", default="مبل ترک؛ فروشگاه اینترنتی مبلمان وارداتی از ترکیه. بیش از ۴۵۰ مدل مبل راحتی، کلاسیک، تختخواب‌شو و سرویس خواب با گارانتی ۲۴ ماهه، ارسال و نصب رایگان.")
    copyright_text = models.CharField("متن کپی‌رایت", max_length=200, default="© ۱۴۰۳ فروشگاه اینترنتی مبل ترک — تمامی حقوق محفوظ است.")

    class Meta:
        verbose_name = "تنظیمات سایت"
        verbose_name_plural = "تنظیمات سایت"

    def __str__(self):
        return "تنظیمات سایت"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    @property
    def brand_parts(self):
        parts = self.brand_latin.split(None, 1)
        return (parts[0], parts[1]) if len(parts) == 2 else (self.brand_latin, "")

    @property
    def story_paragraphs(self):
        return [p.strip() for p in self.about_story.splitlines() if p.strip()]


class OrderedActive(models.Model):
    order = models.PositiveSmallIntegerField("ترتیب", default=0)
    is_active = models.BooleanField("فعال", default=True)

    class Meta:
        abstract = True
        ordering = ["order", "id"]


class Slide(OrderedActive):
    image = models.ImageField("تصویر (۱۶۰۰×۶۰۰ پیشنهاد می‌شود)", upload_to="slides/", blank=True)
    tag = models.CharField("برچسب کوچک", max_length=40, blank=True)
    title = models.CharField("تیتر", max_length=140)
    subtitle = models.CharField("زیرتیتر", max_length=200, blank=True)
    button_text = models.CharField("متن دکمه", max_length=40, blank=True)
    link = models.CharField("لینک دکمه", max_length=300, blank=True, help_text="مثلاً /shop/?cat=rahati")

    class Meta(OrderedActive.Meta):
        verbose_name = "اسلاید"
        verbose_name_plural = "اسلایدهای صفحه اصلی"

    def __str__(self):
        return self.title


class Banner(OrderedActive):
    image = models.ImageField("تصویر", upload_to="banners/", blank=True)
    title = models.CharField("عنوان", max_length=100)
    subtitle = models.CharField("زیرعنوان", max_length=160, blank=True)
    link = models.CharField("لینک", max_length=300, blank=True)

    class Meta(OrderedActive.Meta):
        verbose_name = "بنر"
        verbose_name_plural = "بنرهای صفحه اصلی"

    def __str__(self):
        return self.title


class Feature(OrderedActive):
    icon = models.CharField("آیکون FontAwesome", max_length=50, default="fa-truck-fast", help_text="مثلاً fa-truck-fast")
    title = models.CharField("عنوان", max_length=80)
    subtitle = models.CharField("زیرعنوان", max_length=120, blank=True)

    class Meta(OrderedActive.Meta):
        verbose_name = "ویژگی (نوار زیر اسلایدر)"
        verbose_name_plural = "ویژگی‌های نوار زیر اسلایدر"

    def __str__(self):
        return self.title


class Brand(OrderedActive):
    name = models.CharField("نام برند", max_length=60)
    link = models.CharField("لینک", max_length=300, blank=True)

    class Meta(OrderedActive.Meta):
        verbose_name = "برند"
        verbose_name_plural = "برندها"

    def __str__(self):
        return self.name


class Stat(OrderedActive):
    PLACE = [("home", "صفحه اصلی"), ("about", "صفحه درباره ما")]
    place = models.CharField("محل نمایش", max_length=10, choices=PLACE, default="about")
    number = models.PositiveIntegerField("عدد", default=0)
    suffix = models.CharField("پسوند", max_length=5, blank=True, help_text="مثلاً + یا ٪")
    title = models.CharField("عنوان", max_length=80)

    class Meta(OrderedActive.Meta):
        verbose_name = "آمار"
        verbose_name_plural = "آمارها"

    def __str__(self):
        return f"{self.title} ({self.get_place_display()})"


class Value(OrderedActive):
    icon = models.CharField("آیکون FontAwesome", max_length=50, default="fa-medal")
    title = models.CharField("عنوان", max_length=80)
    text = models.CharField("توضیح", max_length=160, blank=True)

    class Meta(OrderedActive.Meta):
        verbose_name = "ارزش برند (درباره ما)"
        verbose_name_plural = "ارزش‌های برند (درباره ما)"

    def __str__(self):
        return self.title


class TimelineEvent(OrderedActive):
    year = models.CharField("سال", max_length=10)
    text = models.CharField("رویداد", max_length=200)

    class Meta(OrderedActive.Meta):
        verbose_name = "رویداد تاریخچه"
        verbose_name_plural = "تاریخچه (درباره ما)"

    def __str__(self):
        return f"{self.year} — {self.text}"


class TrustBadge(OrderedActive):
    icon = models.CharField("آیکون FontAwesome", max_length=50, default="fa-certificate")
    text = models.CharField("متن (با Enter خط جدید)", max_length=120)

    class Meta(OrderedActive.Meta):
        verbose_name = "نماد اعتماد (فوتر)"
        verbose_name_plural = "نمادهای اعتماد (فوتر)"

    def __str__(self):
        return self.text


class ContactMessage(models.Model):
    SUBJECTS = ["پیگیری سفارش", "مشاوره خرید", "گارانتی و خدمات", "همکاری و عمده‌فروشی", "سایر"]
    name = models.CharField("نام", max_length=100)
    contact_info = models.CharField("تلفن یا ایمیل", max_length=120)
    subject = models.CharField("موضوع", max_length=60)
    message = models.TextField("پیام")
    is_read = models.BooleanField("خوانده شد", default=False)
    created_at = models.DateTimeField("تاریخ", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "پیام تماس"
        verbose_name_plural = "پیام‌های تماس"

    def __str__(self):
        return f"{self.name} — {self.subject}"


class NewsletterSubscriber(models.Model):
    email = models.EmailField("ایمیل", unique=True)
    created_at = models.DateTimeField("تاریخ عضویت", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "عضو خبرنامه"
        verbose_name_plural = "اعضای خبرنامه"

    def __str__(self):
        return self.email
