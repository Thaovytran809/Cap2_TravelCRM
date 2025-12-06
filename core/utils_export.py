# core/utils_export.py
import csv
from pathlib import Path
from django.conf import settings

def export_path(name: str, flavor: str) -> Path:
    """
    name: 'accommodation' | 'destination' | 'employee' | 'tourconsultation' | 'tourist'
    flavor: tuỳ từng loại file (vd: 'fast', 'full', '2025-10', 'full_part01.gz')
    """
    return settings.EXPORTS_DIR / f"{name}_{flavor}.csv" if not flavor.endswith(".gz") else settings.EXPORTS_DIR / f"{name}_{flavor}"

def write_queryset_to_csv(qs, columns, out_path: Path, limit: int | None):
    """
    Ghi CSV (UTF-8 BOM). Dùng iterator để tiết kiệm RAM.
    """
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(columns)
        count = 0
        for obj in qs.iterator(chunk_size=1000):
            if limit is not None and count >= limit:
                break
            row = []
            for c in columns:
                v = getattr(obj, c, "")
                row.append("" if c.lower() == "embedding" else v)
            w.writerow(row)
            count += 1
    return out_path

def build_small_tables_fast_full():
    """
    Accommodation / Destination / Employee:
    - FAST: LIMIT = EXPORT_FAST_LIMIT
    - FULL: toàn bộ
    """
    from .models import Accommodation, Destination, Employee

    acc_cols = ["hotel_id","hotel_name","street","city","country","average_score","price_avg","currency","total_reviews","total_negative_reviews","total_positive_reviews"]
    des_cols = ["des_id","city_name","region","country","currency","majority_religion","language","description","famous_food","budget_level","best_season","cultural_significance","safety"]
    emp_cols = ["emp_id","emp_name","email","bod","sđt","address","count_consultation"]

    # Accommodation
    qs = Accommodation.objects.order_by("hotel_id")
    write_queryset_to_csv(qs, acc_cols, export_path("accommodation","fast"), settings.EXPORT_FAST_LIMIT)
    write_queryset_to_csv(qs, acc_cols, export_path("accommodation","full"), None)

    # Destination
    qs = Destination.objects.order_by("des_id")
    write_queryset_to_csv(qs, des_cols, export_path("destination","fast"), settings.EXPORT_FAST_LIMIT)
    write_queryset_to_csv(qs, des_cols, export_path("destination","full"), None)

    # Employee
    qs = Employee.objects.order_by("emp_id")
    write_queryset_to_csv(qs, emp_cols, export_path("employee","fast"), settings.EXPORT_FAST_LIMIT)
    write_queryset_to_csv(qs, emp_cols, export_path("employee","full"), None)
