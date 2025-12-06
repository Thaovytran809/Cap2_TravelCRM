from django.core.management.base import BaseCommand
from django.utils import timezone
from core.models import TourConsultation
from core.utils_gsheet import export_consultations_eod

class Command(BaseCommand):
    help = "Export TourConsultation trong ngày sang Google Sheets (tab theo ngày)."

    def handle(self, *args, **options):
        # Lọc cùng ngày theo timezone
        today = timezone.localdate()
        start = timezone.make_aware(timezone.datetime.combine(today, timezone.datetime.min.time()))
        end = timezone.make_aware(timezone.datetime.combine(today, timezone.datetime.max.time()))
        qs = TourConsultation.objects.filter(created_date__range=(start, end)).select_related("user","des","hotel","emp")

        df = export_consultations_eod(qs)
        self.stdout.write(self.style.SUCCESS(f"Exported {len(df)} consultations for {today}"))
