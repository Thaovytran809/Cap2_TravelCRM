import io
import re
import pandas as pd

GSHEET_RE = re.compile(r"https://docs\.google\.com/spreadsheets/d/([^/]+)/")

def load_dataframe_from_source(file_obj=None, filename:str="", gsheet_url:str=""):
    """
    - Nếu upload file: CSV/Excel -> pandas DataFrame
    - Nếu Google Sheets URL (public/cho phép export): chuyển sang CSV export link
    """
    if gsheet_url:
        m = GSHEET_RE.search(gsheet_url)
        if not m:
            raise ValueError("Google Sheets URL không hợp lệ.")
        sheet_id = m.group(1)
        export = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv"
        df = pd.read_csv(export)
        return df

    if file_obj:
        name = (filename or "").lower()
        data = file_obj.read()
        bio = io.BytesIO(data)
        if name.endswith(".csv"):
            return pd.read_csv(bio)
        if name.endswith(".xlsx") or name.endswith(".xls"):
            return pd.read_excel(bio)
        # fallback thử csv
        bio.seek(0)
        return pd.read_csv(bio)

    raise ValueError("Không có nguồn dữ liệu hợp lệ.")
