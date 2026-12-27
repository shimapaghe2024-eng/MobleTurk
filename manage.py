#!/usr/bin/env python
"""راه‌انداز مدیریت Django.

راحتی تست محلی: اگر «runserver» روی دیتابیس آماده‌نشده اجرا شود،
خودکار migrate و دادهٔ نمونه اعمال می‌شود تا خطایی مثل
«no such table: core_sitesettings» رخ ندهد. هر دو مرحله بی‌خطر (idempotent)
هستند و اگر قبلاً اجرا شده باشند، کاری نمی‌کنند.
"""
import os
import sys


def _auto_prepare_database():
    """اجرای خودکار migrate و seed_demo فقط هنگام runserver."""
    try:
        import django
        django.setup()

        from django.db import connection
        from django.db.migrations.executor import MigrationExecutor

        # آیا مایگریشن اجرانشده‌ای وجود دارد؟
        # (leaf_nodes یعنی همهٔ مایگریشن‌های نهایی همهٔ اپ‌ها، همان چیزی که migrate اجرا می‌کند)
        executor = MigrationExecutor(connection)
        plan = executor.migration_plan(executor.loader.graph.leaf_nodes())
        if plan:
            print("» دیتابیس آماده نیست؛ در حال اعمال مایگریشن‌ها ...")
            from django.core.management import call_command
            call_command("migrate", interactive=False, verbosity=1)

        # اگر دیتابیس خالی است، داده‌های نمونه بساز (دستور seed_demo خودش
        # در صورت خالی‌نبودن دیتابیس کاری نمی‌کند).
        from apps.shop.models import Product
        if not Product.objects.exists():
            print("» دیتابیس خالی است؛ داده‌های نمونه ساخته می‌شود (seed_demo) ...")
            from django.core.management import call_command
            call_command("seed_demo", verbosity=0)

        from django.contrib.auth import get_user_model
        if not get_user_model().objects.filter(is_superuser=True).exists():
            print("» برای ورود به پنل مدیریت، بعداً این دستور را اجرا کنید: python manage.py createsuperuser")
    except Exception as e:
        print(f"!» آماده‌سازی خودکار دیتابیس انجام نشد ({e}).\n"
              "  اگر در سایت خطای «no such table» دیدید، دستور «python manage.py migrate» را اجرا کنید.")


def _should_auto_prepare():
    """فقط یک‌بار اجرا شود: در فرزندِ auto-reloader یا حالت بدون reloader."""
    if os.environ.get("RUN_MAIN") == "true":  # فرآیند فرزندِ reloader که سرور واقعی است
        return True
    if "--noreload" in sys.argv:
        return True
    return False


def main():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    if len(sys.argv) > 1 and sys.argv[1] == "runserver" and _should_auto_prepare():
        _auto_prepare_database()
    from django.core.management import execute_from_command_line
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
