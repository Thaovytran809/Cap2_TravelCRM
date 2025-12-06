from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone
from datetime import date, timedelta
from core.utils_export_big import build_consultation_month


class Command(BaseCommand):
    help = (
        "Build CSV TourConsultation theo tháng.\n"
        "Dùng mặc định: build tháng trước.\n"
        "Ví dụ:\n"
        "  python manage.py build_consultation_month                # tháng trước\n"
        "  python manage.py build_consultation_month --same-month   # tháng này\n"
        "  python manage.py build_consultation_month --year 2025 --month 10\n"
    )

    def add_arguments(self, parser):
        parser.add_argument("--year", type=int, required=False)
        parser.add_argument("--month", type=int, required=False)
        parser.add_argument("--same-month", action="store_true")

    def handle(self, *args, **opts):
        year = opts.get("year")
        month = opts.get("month")
        same_month = opts.get("same_month")

        # ==============================
        # 1. Nếu user truyền year + month
        # ==============================
        if year and month:
            if not (1 <= month <= 12):
                raise CommandError("month phải từ 1..12")
            y, m = year, month

        else:
            # ==============================
            # 2. Tự động tính theo created_date
            # ==============================
            today = timezone.localdate()

            if same_month:
                # Dùng tháng/năm hiện tại
                y, m = today.year, today.month
            else:
                # Mặc định: dùng tháng trước
                first_day = today.replace(day=1)
                last_month = first_day - timedelta(days=1)
                y, m = last_month.year, last_month.month

        # ==============================
        # 3. Gọi hàm build
        # ==============================
        build_consultation_month(y, m)

        self.stdout.write(
            self.style.SUCCESS(f"Export thành công: tourconsultation_{y:04d}-{m:02d}.csv")
        )
