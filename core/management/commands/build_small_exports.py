from django.core.management.base import BaseCommand
from core.utils_export import build_small_tables_fast_full

class Command(BaseCommand):
    help = "Build CSV FAST + FULL cho Accommodation, Destination, Employee."

    def handle(self, *args, **opts):
        build_small_tables_fast_full()
        self.stdout.write(self.style.SUCCESS("Built small tables (fast+full)."))
