# core/utils_export_pg.py
from pathlib import Path
from django.db import connection
import gzip

def copy_sql_to_csv(query: str, out_path: Path, gzip_enabled: bool = False):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with connection.cursor() as cur:
        if gzip_enabled:
            with gzip.open(out_path, "wt", encoding="utf-8") as f:
                cur.copy_expert(f"COPY ({query}) TO STDOUT WITH CSV HEADER", f)
        else:
            with open(out_path, "w", encoding="utf-8") as f:
                cur.copy_expert(f"COPY ({query}) TO STDOUT WITH CSV HEADER", f)
    return out_path
