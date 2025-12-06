from django.core.management.base import BaseCommand
from core.utils_export_big import build_tourist_full_chunked


class Command(BaseCommand):
    help = (
        "Xuất full bảng Tourist dạng nhiều file .csv.gz (chunked).\n"
        "Sử dụng settings.TOURIST_EXPORT_NUM_PARTS (vd: 20) hoặc --parts.\n"
        "Ví dụ:\n"
        "  python manage.py build_tourist_chunked\n"
        "  python manage.py build_tourist_chunked --parts 10\n"
    )

    def add_arguments(self, parser):
        parser.add_argument("--parts", type=int, required=False)

    def handle(self, *args, **options):
        parts = options.get("parts")

        self.stdout.write(self.style.WARNING(
            f"Bắt đầu export Tourist chunked (parts={parts or 'settings default'})..."
        ))

        build_tourist_full_chunked(parts)

        self.stdout.write(self.style.SUCCESS("✅ Export Tourist chunked hoàn tất!"))
