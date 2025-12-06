# core/utils_export_big.py
from pathlib import Path
from calendar import monthrange
from django.conf import settings
from .utils_export_pg import copy_sql_to_csv
from .utils_export import export_path


def build_consultation_month(year: int, month: int):
    """
    Xuất TourConsultation theo tháng (CSV thường, không nén).
    File: exports/tourconsultation_YYYY-MM.csv
    """
    y, m = year, month
    last_day = monthrange(y, m)[1]
    start = f"{y:04d}-{m:02d}-01"
    end = f"{y:04d}-{m:02d}-{last_day}"

    # ❌ KHÔNG được có ; bên trong query vì sẽ bị nhét vào COPY(...)
    query = f"""
        SELECT id, user_id, des_id, hotel_id, created_date, travel_start, people_num,
               des_requirement, expected_budget, hotel_requirement, status, emp_id
        FROM core_tourconsultation
        WHERE created_date::date BETWEEN '{start}' AND '{end}'
        ORDER BY created_date DESC
    """
    out = export_path("tourconsultation", f"{y:04d}-{m:02d}")
    return copy_sql_to_csv(query, out, gzip_enabled=False)


def build_tourist_full_chunked(num_parts: int | None = None):
    """
    Xuất toàn bộ bảng Tourist thành nhiều file .csv.gz.
    - Số phần: settings.TOURIST_EXPORT_NUM_PARTS (vd: 20) hoặc `num_parts` truyền vào.
    - Dùng MOD(ABS(HASHTEXT(tourist_id)), parts) để chia đều ~3–4M dòng.
    - Tạo file:
        exports/tourist_full_part01.csv.gz
        exports/tourist_full_part02.csv.gz
        ...
    """
    # Lấy số phần từ tham số hoặc settings
    parts = num_parts or settings.TOURIST_EXPORT_NUM_PARTS

    for k in range(parts):
        part_no = k + 1

        # Mỗi part: 1 "shard" của dữ liệu dựa trên hash(tourist_id)
        query = f"""
            SELECT tourist_id, name, country, age, gender,
                   destination_preferences,
                   mode_of_travel, accommodation_preferences,
                   planning_methods, tour_preferences, travel_budget,
                   traveler_type, interests,
                   site_name, sites_visited, tour_duration,
                   tourist_rating, satisfaction
            FROM core_tourist
            WHERE MOD(ABS(HASHTEXT(tourist_id::text)), {parts}) = {k}
            ORDER BY tourist_id
        """

        # flavor kết thúc bằng .gz -> export_path sẽ KHÔNG thêm .csv nữa
        out = export_path("tourist", f"full_part{part_no:02d}.csv.gz")
        copy_sql_to_csv(query, out, gzip_enabled=True)