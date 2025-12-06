# core/utils_gsheet.py
from datetime import datetime
import pandas as pd
import gspread
from gspread_dataframe import set_with_dataframe
from google.oauth2.service_account import Credentials
from django.conf import settings

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]

def _client():
    if not settings.GOOGLE_SERVICE_ACCOUNT_FILE:
        raise RuntimeError("GOOGLE_SERVICE_ACCOUNT_FILE chưa được cấu hình.")
    creds = Credentials.from_service_account_file(
        settings.GOOGLE_SERVICE_ACCOUNT_FILE, scopes=SCOPES
    )
    return gspread.authorize(creds)

def export_df_to_sheet(df: pd.DataFrame, sheet_title: str):
    """
    Ghi DataFrame vào GSHEET_ID_CONSULTATIONS, worksheet tên sheet_title.
    Nếu chưa có worksheet -> tạo mới. Ghi đè toàn bộ nội dung worksheet.
    """
    if not settings.GSHEET_ID_CONSULTATIONS:
        raise RuntimeError("GSHEET_ID_CONSULTATIONS chưa được cấu hình.")

    gc = _client()
    sh = gc.open_by_key(settings.GSHEET_ID_CONSULTATIONS)

    try:
        ws = sh.worksheet(sheet_title)
    except gspread.WorksheetNotFound:
        ws = sh.add_worksheet(title=sheet_title, rows="100", cols="26")

    # Clear rồi ghi
    ws.clear()
    set_with_dataframe(ws, df, include_index=False, include_column_header=True)

def export_consultations_eod(qs, tzname="Asia/Ho_Chi_Minh"):
    """
    Nhận một QuerySet TourConsultation -> chuyển DataFrame -> export ra tab theo ngày.
    """
    import pytz
    local = pytz.timezone(tzname)
    today = datetime.now(local).strftime("%Y-%m-%d")

    records = []
    for c in qs:
        records.append({
            "id": c.id,
            "user": getattr(c.user, "tourist_id", None),
            "des": getattr(c.des, "des_id", None),
            "hotel": getattr(c.hotel, "hotel_id", None),
            "created_date": c.created_date.astimezone(local).strftime("%Y-%m-%d %H:%M:%S"),
            "travel_start": c.travel_start.isoformat() if c.travel_start else None,
            "people_num": c.people_num,
            "des_requirement": c.des_requirement,
            "expected_budget": c.expected_budget,
            "hotel_requirement": c.hotel_requirement,
            "status": c.status,
            "emp": getattr(c.emp, "emp_id", None),
        })
    df = pd.DataFrame(records)
    export_df_to_sheet(df, sheet_title=f"consultations_{today}")
    return df  # tiện debug/log
