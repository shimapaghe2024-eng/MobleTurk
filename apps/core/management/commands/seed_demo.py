"""داده‌های نمونه: همان محصولات و محتوای قالب اصلی مبل ترک را در دیتابیس می‌ریزد.

استفاده:  python manage.py seed_demo          (فقط اگر دیتابیس خالی باشد)
          python manage.py seed_demo --force  (دوباره‌سازی محتوا)
"""
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.core.models import (Banner, Brand, Feature, SiteSettings, Slide, Stat, TimelineEvent, TrustBadge, Value)
from apps.gallery.models import HomePhoto
from apps.shop.models import Category, Color, Coupon, GlobalSpec, Product, ProductSpec, SubCategory

CATEGORIES = [
    ("rahati", "مبلمان راحتی", "fa-couch", ["مبل ۳ نفره", "مبل ۵ نفره", "مبل ۷ نفره", "مبل ال‌شکل", "مبل گوشه", "پاف و نیمکت"],
     "مبل راحتی با اسکلت چوب راش و فوم سرد ۳۵ کیلوگرم؛ پارچه مخمل ترک ضدلک و قابل شستشو. طراحی ارگونومیک برای نشستن طولانی‌مدت و رنگ‌بندی هماهنگ با دکورهای مدرن و کلاسیک.",
     {"جنس": "اسکلت چوب راش + پارچه مخمل ترک", "فوم": "سرد ۳۵ کیلوگرم", "ابعاد": "۲۳۰ × ۹۵ × ۸۵ سانتی‌متر"}),
    ("classic", "مبلمان کلاسیک", "fa-crown", ["مبل استیل", "مبل سلطنتی", "چسترفیلد", "مبل کنسول"],
     "مبل کلاسیک با منبت‌کاری دست‌ساز و روکش مخمل سلطنتی؛ ترکیبی از شکوه معماری اروپایی و ظرافت صنعتگران ترکیه. مناسب سالن‌های بزرگ و دکورهای لوکس.",
     {"جنس": "چوب راش + مخمل سلطنتی", "پایه": "منبت‌کاری دست‌ساز", "ابعاد": "۲۸۰ × ۱۰۰ × ۹۰ سانتی‌متر"}),
    ("bed", "مبل تختخواب‌شو", "fa-bed", ["خواب‌شو ساده", "گوشه خواب‌شو", "ال‌شکل خواب‌شو", "بالشتک تشک"],
     "مبل تختخواب‌شو با مکانیزم اروپایی نرم و بی‌صدا؛ در چند ثانیه از یک مبل راحتی به یک تخت دو نفره تبدیل می‌شود. عالی برای آپارتمان‌ها و اتاق مهمان.",
     {"جنس": "اسکلت فلز + پارچه بوف", "مکانیزم": "تختخواب‌شو اروپایی", "ابعاد تخت": "۲۰۰ × ۱۶۰ سانتی‌متر"}),
    ("chair", "صندلی و آرمچیر", "fa-chair", ["آرمچیر", "صندلی غذاخوری", "صندلی بار", "صندلی راحتی"],
     "صندلی با فرم ارگونومیک و پایه‌های چوبی مقاوم؛ روکش پارچه‌ای ضدسایش و قابل تعویض. مناسب فضاهای کوچک و استایل‌های مینیمال.",
     {"جنس": "چوب طبیعی + پارچه مخمل", "ابعاد": "۸۵ × ۷۰ × ۶۵ سانتی‌متر"}),
    ("table", "میز و کنسول", "fa-table", ["میز جلومبلی", "میز ناهارخوری", "میز کناره", "کنسول و آینه"],
     "میز با صفحه ام‌دی‌اف هایگلاس مقاوم در برابر خط و حرارت و پایه فلز با پوشش پودری؛ ترکیب زیبای چوب و فلز برای نشیمن مدرن.",
     {"جنس": "ام‌دی‌اف هایگلاس + پایه فلز", "ابعاد": "۱۲۰ × ۶۰ × ۴۵ سانتی‌متر"}),
    ("bedroom", "تخت و اتاق خواب", "fa-bed", ["تخت دو نفره", "تخت یک نفره", "کمد دیواری", "پاتختی"],
     "سرویس خواب با اسکلت چوب طبیعی خشک‌شده در کوره؛ رنگ‌کاری اکولوژیک و یراق‌آلات درجه یک ترکیه. حداکثر استحکام با حداقل فضا.",
     {"جنس": "چوب طبیعی + پارچه", "ابعاد": "۲۱۰ × ۱۸۰ سانتی‌متر"}),
    ("deco", "دکور و روشنایی", "fa-lightbulb", ["آباژور", "آینه", "گلدان", "تابلو و دکور"],
     "اقلام دکوراتیو با طراحی اختصاصی مبل ترک؛ جزئیاتی که فضای خانه را از «خوب» به «فوق‌العاده» تبدیل می‌کنند.",
     {"جنس": "فلز و چوب", "ابعاد": "متغیر"}),
]
COLORS = {"سبز": "#0e8a4a", "مشکی": "#171717", "کرم": "#e6dcc3", "طوسی": "#9aa19b", "زرشکی": "#7a1f2b", "قهوه‌ای": "#6b4a2f", "سفید": "#f2f2ee"}

# (cat, name, en, price, off, rating, reviews, colors, badge, sold)
PRODUCTS = [
    ("rahati", "مبل راحتی ۷ نفره پارچه‌ای مدل رویال", "Royal 7-Seat Fabric Sofa", 48500000, 18, 4.7, 132, ["سبز", "مشکی", "کرم"], "پرفروش", 890),
    ("rahati", "مبل راحتی ال‌شکل مدل لندن", "London L-Shape Sofa", 39900000, 12, 4.5, 87, ["سبز", "مشکی", "طوسی"], "", 640),
    ("classic", "مبل کلاسیک سلطنتی ۹ نفره مدل پاریس", "Paris Royal Classic Sofa", 86000000, 15, 4.8, 64, ["کرم", "سبز", "زرشکی"], "", 210),
    ("bed", "مبل تختخواب‌شو مدل آریا", "Ariya Sofa Bed", 27500000, 20, 4.4, 210, ["طوسی", "مشکی", "سفید"], "شگفت‌انگیز", 930),
    ("chair", "آرمچیر طراحی مدرن مدل نوبل", "Noble Modern Armchair", 9800000, 10, 4.6, 95, ["مشکی", "قهوه‌ای"], "", 470),
    ("chair", "صندلی راحتی چوبی مدل اسکاندا", "Scanda Wood Chair", 4900000, 0, 4.3, 58, ["قهوه‌ای", "سفید"], "", 320),
    ("table", "میز جلومبلی چوب و فلز مدل اسپن", "Span Coffee Table", 6400000, 8, 4.5, 41, ["قهوه‌ای", "مشکی"], "", 260),
    ("bedroom", "تخت دو نفره چوبی مدل استکهلم", "Stockholm Bed", 22000000, 14, 4.7, 76, ["کرم", "طوسی"], "", 350),
    ("rahati", "مبل راحتی ۵ نفره مدل میلان", "Milan 5-Seat Sofa", 32800000, 22, 4.6, 143, ["سبز", "کرم"], "پیشنهاد ما", 710),
    ("classic", "مبل چسترفیلد مدل وین", "Vienna Chesterfield Sofa", 54000000, 10, 4.9, 39, ["سبز", "مشکی"], "لوکس", 180),
    ("bed", "مبل تختخواب‌شو گوشه مدل هارمونی", "Harmony Corner Sofa Bed", 34200000, 16, 4.5, 88, ["طوسی", "مشکی"], "", 400),
    ("chair", "آرمچیر لمزه‌دار مدل باش", "Bash Lounge Chair", 12400000, 25, 4.4, 52, ["کرم", "مشکی"], "شگفت‌انگیز", 240),
    ("table", "میز ناهارخوری ۶ نفره مدل اوک", "Oak Dining Table", 18900000, 12, 4.6, 47, ["قهوه‌ای"], "", 190),
    ("bedroom", "تخت دو نفره باکت مدل لونا", "Luna Upholstered Bed", 26500000, 8, 4.5, 63, ["طوسی", "کرم"], "", 280),
    ("deco", "کنسول و آینه مدل هال", "Hall Console & Mirror Set", 8700000, 0, 4.2, 29, ["مشکی", "سفید"], "", 120),
    ("rahati", "پاف تاشو مدل بینگ", "Bing Foldable Pouf", 2900000, 30, 4.1, 154, ["سبز", "طوسی"], "شگفت‌انگیز", 860),
    ("chair", "صندلی بار مدل بلک", "Black Bar Stool", 2400000, 15, 4.3, 66, ["مشکی"], "", 300),
    ("table", "میز کنار مبل مدل اکس", "Hex Side Table", 3100000, 5, 4.0, 22, ["مشکی", "قهوه‌ای"], "", 90),
    ("bedroom", "تخت یک نفره فلزی مدل ماتیس", "Matis Metal Bed", 11800000, 18, 4.4, 71, ["مشکی", "سفید"], "", 330),
    ("deco", "آباژور پایه چوبی مدل لومی", "Lumi Wooden Floor Lamp", 1750000, 0, 4.6, 84, ["قهوه‌ای", "مشکی"], "", 520),
    ("classic", "مبل کلاسیک استیل ۷ نفره مدل اسپانیا", "Spain Classic Steel Sofa", 72000000, 20, 4.8, 45, ["کرم", "زرشکی"], "لوکس", 170),
    ("bedroom", "کمد دیواری مدل ورد", "Ward Robe Closet", 19500000, 9, 4.3, 33, ["سفید", "طوسی"], "", 150),
    ("deco", "آینه قدی مدل سیمبا", "Symba Standing Mirror", 4300000, 12, 4.4, 27, ["مشکی"], "", 110),
    ("rahati", "مبل راحتی ۳ نفره مدل سیمپل", "Simple 3-Seat Sofa", 17600000, 14, 4.5, 98, ["کرم", "طوسی"], "", 520),
]

GALLERY = [
    ("سارا محمدی", "تهران", "مبل راحتی رویال", "سبزیش توی نور روز محشره!", 128),
    ("امیر رضایی", "اصفهان", "مبل تختخواب‌شو آریا", "مهمون‌ها فکر نمی‌کنن تختشه 😄", 96),
    ("نگار کریمی", "شیراز", "آرمچیر نوبل", "گوشه‌ی کتابخونه‌م کامل شد", 143),
    ("محمد حسینی", "مشهد", "مبل ال‌شکل لندن", "جشن خانوادگی، همه روی همین مبل!", 87),
]


class Command(BaseCommand):
    help = "ریختن داده‌های نمونه مبل ترک"

    def add_arguments(self, parser):
        parser.add_argument("--force", action="store_true", help="حذف و ساخت دوباره محتوای نمونه")

    @transaction.atomic
    def handle(self, *args, **opts):
        if Product.objects.exists() and not opts["force"]:
            self.stdout.write("دیتابیس خالی نیست؛ برای ساخت دوباره از --force استفاده کنید.")
            return
        if opts["force"]:
            for m in (HomePhoto, Product, Category, Color, GlobalSpec, Slide, Banner, Feature, Brand, Stat, Value, TimelineEvent, TrustBadge, Coupon):
                m.objects.all().delete()

        s = SiteSettings.load()
        s.show_amazing_offer = False          # طبق درخواست: «پیشنهاد شگفت‌انگیز» غیرفعال
        s.save()

        colors = {n: Color.objects.create(name=n, hex_code=h) for n, h in COLORS.items()}
        cats = {}
        for i, (slug, name, icon, subs, desc, specs) in enumerate(CATEGORIES):
            c = Category.objects.create(slug=slug, name=name, icon=icon, description=desc, order=i)
            for j, sub in enumerate(subs):
                SubCategory.objects.create(category=c, name=sub, order=j)
            cats[slug] = (c, specs)

        for key, val in [("برند", "TURK SOFA — مبل ترک"), ("کشور سازنده", "ترکیه 🇹🇷"), ("گارانتی", "۲۴ ماه شرکتی"),
                         ("ارسال", "رایگان (بالای ۵ میلیون تومان)"), ("نصب", "رایگان در تهران و کرج")]:
            GlobalSpec.objects.create(key=key, value=val, order=GlobalSpec.objects.count())

        for slug_cat, name, en, price, off, rating, reviews, cols, badge, sold in PRODUCTS:
            c, specs = cats[slug_cat]
            p = Product.objects.create(category=c, name=name, name_en=en, price=price, discount_percent=off, rating=rating,
                                       reviews_count=reviews, badge=badge, sold_count=sold, stock=50)
            p.colors.set([colors[x] for x in cols])
            for k, (key, val) in enumerate(specs.items()):
                ProductSpec.objects.create(product=p, key=key, value=val, order=k)

        slides = [
            ("کالکشن ۱۴۰۳", "مبل‌های راحتی ترکیه‌ای؛ نشیمنی که عاشقش می‌شی", "تا ۳۵٪ تخفیف + ارسال و نصب رایگان در تهران", "مشاهده مبل‌های راحتی", "/shop/?cat=rahati"),
            ("اتاق خواب", "اتاق خواب رویایی با مبل ترک", "تخت و سرویس خواب ترکیه‌ای با ۲۴ ماه گارانتی", "مشاهده اتاق خواب", "/shop/?cat=bedroom"),
            ("دو کاربُرده", "مبل تختخواب‌شو؛ راحتی دو متری", "مبل بخری، تخت هم بگیری! شروع از ۲۷ میلیون تومان", "مشاهده محصولات", "/shop/?cat=bed"),
        ]
        for i, (tag, t, sub, btn, link) in enumerate(slides):
            Slide.objects.create(tag=tag, title=t, subtitle=sub, button_text=btn, link=link, order=i)
        Banner.objects.create(title="اتاق خواب رویایی", subtitle="سرویس خواب ترکیه‌ای تا ۲۰٪ تخفیف", link="/shop/?cat=bedroom", order=0)
        Banner.objects.create(title="آرمچیرهای طراحی‌شده", subtitle="نشیمن ایتالیایی تا ۲۵٪ تخفیف", link="/shop/?cat=chair", order=1)

        for i, (icon, t, sub) in enumerate([
            ("fa-truck-fast", "ارسال و نصب رایگان", "سفارش بالای ۵ میلیون تومان"),
            ("fa-shield-halved", "ضمانت ۲۴ ماهه", "اصالت کالای ترکیه‌ای"),
            ("fa-rotate-left", "۱۰ روز مهلت بازگشت", "بدون قید و شرط"),
            ("fa-credit-card", "پرداخت امن", "درگاه بانکی معتبر")]):
            Feature.objects.create(icon=icon, title=t, subtitle=sub, order=i)
        for i, b in enumerate(["ISTIKBAL", "BELLONA", "ENZA HOME", "DOĞTAŞ", "MOBILYA", "CASAMOBLE"]):
            Brand.objects.create(name=b, order=i)

        for place in ("home", "about"):
            for i, (n, suf, t) in enumerate([(12, "+", "سال تجربه"), (9800, "+", "سفارش موفق"), (450, "+", "مدل متنوع"), (98, "٪", "رضایت مشتری")]):
                Stat.objects.create(place=place, number=n, suffix=suf, title=t, order=i)
        for i, (icon, t, x) in enumerate([
            ("fa-medal", "کیفیت اروپایی", "کنترل کیفیت ۷ مرحله‌ای قبل از ارسال"),
            ("fa-tags", "قیمت کارخانه", "خرید مستقیم بدون واسطه از ترکیه"),
            ("fa-screwdriver-wrench", "نصب رایگان", "در تهران، کرج و شهرهای بزرگ"),
            ("fa-hand-holding-heart", "مشتری‌محوری", "پشتیبانی ۷ روز هفته، پاسخ زیر ۱ ساعت")]):
            Value.objects.create(icon=icon, title=t, text=x, order=i)
        for i, (y, t) in enumerate([("2013", "شروع با اولین شعبه در بازار مبلمان تهران"), ("2017", "قرارداد مستقیم با کارخانه‌های استانبول و بورسا"),
                                    ("2021", "راه‌اندازی فروشگاه اینترنتی مبل ترک"), ("2024", "عبور از مرز ۹,۸۰۰ سفارش موفق 🎉")]):
            TimelineEvent.objects.create(year=y, text=t, order=i)
        for i, (icon, t) in enumerate([("fa-certificate", "نماد اعتماد الکترونیکی\nدو ستاره"), ("fa-building-columns", "اتحادیه کشوری\nکسب‌وکارهای مجازی"),
                                       ("fa-shield-halved", "تضمین اصالت\nکالای ترکیه‌ای")]):
            TrustBadge.objects.create(icon=icon, text=t, order=i)

        Coupon.objects.create(code="TURK15", percent=15, min_order=0)

        # عکس‌های گالری: نمونه بدون فایل عکس نمی‌سازیم؛ مشتری‌ها از سایت می‌فرستند یا شما از ادمین اضافه می‌کنید.
        self.stdout.write(self.style.SUCCESS(f"✔ {Product.objects.count()} محصول، {Category.objects.count()} دسته و محتوای سایت ساخته شد."))
