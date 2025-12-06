from django.shortcuts import render, redirect
from django.core.paginator import Paginator
from django.db import transaction
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.db.models import Q
import pandas as pd
from .models import Accommodation, Destination, Tourist, Employee, TourConsultation
from .forms import (
    UploadForm, TourConsultationForm,
    AccommodationForm, DestinationForm, TouristForm, EmployeeForm
)
from .embeddings import embed_text
from .utils_upload import load_dataframe_from_source
from .embeddings import embed_text
from django.utils import timezone
from .utils_gsheet import export_consultations_eod
from pathlib import Path
from django.http import FileResponse, Http404
from django.conf import settings
from .utils_rag import translate_vi_to_en, embed_text_en, _to_np, cosine_sim, llm_answer_vi
from typing import List, Dict, Any
from .models import Destination, Accommodation
from django.http import JsonResponse
from django.db.models import F, Value, FloatField, IntegerField, Avg, Sum
from django.db.models.functions import Coalesce
from django.db.models.functions import Lower, Trim, Coalesce
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse, HttpResponseForbidden
from django.views.decorators.http import require_GET
from django.views.decorators.csrf import csrf_exempt
from django.core.management import call_command
import os
# ===== Helper chung: bảng phân trang 50 dòng/trang, cắt 1000 dòng =====
def list_view(request, queryset, title: str, columns, hide_columns=None, extra_context=None):
    """
    columns:
      - Dạng cũ: ["hotel_id", "hotel_name", ...]
      - Dạng mới (khuyến nghị): [("hotel_id", "ID"), ("hotel_name", "Tên khách sạn"), ...]
    """
    hide_columns = set(hide_columns or [])

    # Chuẩn hoá columns => list[(field, label)]
    norm_cols = []
    for col in columns:
        if isinstance(col, (list, tuple)):
            field = col[0]
            label = col[1] if len(col) > 1 else col[0]
        else:
            field = col
            label = col  # hoặc field.replace("_", " ").title()

        if field in hide_columns:
            continue

        norm_cols.append((field, label))

    # Cắt 1000 dòng đầu
    qs = queryset[:1000]

    # Phân trang 50 dòng
    page_number = request.GET.get("page", 1)
    paginator = Paginator(qs, 50)
    page_obj = paginator.get_page(page_number)

    ctx = {
        "title": title,
        "columns": norm_cols,
        "page_obj": page_obj,
        "hide_columns": hide_columns,
    }
    if extra_context:
        ctx.update(extra_context)

    return render(request, "list_generic.html", ctx)


# ===== List pages =====

def accommodation_list(request):
    cols = [
        ("hotel_id", "ID"),
        ("hotel_name", "Tên khách sạn"),
        ("street", "Địa chỉ"),
        ("city", "Thành phố"),
        ("country", "Quốc gia"),
        ("average_score", "Điểm TB"),
        ("price_avg", "Giá trung bình"),
        ("currency", "Tiền tệ"),
        ("total_reviews", "Tổng review"),
        ("total_negative_reviews", "Review xấu"),
        ("total_positive_reviews", "Review tốt"),
        # embedding không đưa vào => không hiển thị
    ]
    qs = Accommodation.objects.all().order_by("hotel_id")
    return list_view(request, qs, "Accommodation", cols, hide_columns={"embedding"})


def destination_list(request):
    cols = [
        ("des_id", "ID"),
        ("city_name", "Thành phố"),
        ("region", "Vùng"),
        ("country", "Quốc gia"),
        ("currency", "Tiền tệ"),
        ("majority_religion", "Tôn giáo chính"),
        ("language", "Ngôn ngữ"),
        ("description", "Mô tả"),
        ("famous_food", "Ẩm thực nổi tiếng"),
        ("budget_level", "Mức chi phí"),
        ("best_season", "Mùa đẹp nhất"),
        ("cultural_significance", "Ý nghĩa văn hoá"),
        ("safety", "An toàn"),
        # embedding không đưa vào
    ]
    qs = Destination.objects.all().order_by("des_id")
    return list_view(request, qs, "Destination", cols, hide_columns={"embedding"})


def tourist_list(request):
    cols = [
        ("tourist_id", "ID"),
        ("name", "Họ tên"),
        ("country", "Quốc gia"),
        ("age", "Độ tuổi"),
        ("gender", "Giới tính"),
        ("destination_preferences", "Nơi muốn đến"),
        ("mode_of_travel", "Phương tiện"),
        ("accommodation_preferences", "Ưu tiên chỗ ở"),
        ("planning_methods", "Cách lập kế hoạch"),
        ("tour_preferences", "Sở thích du lịch"),
        ("travel_budget", "Ngân sách"),
        ("traveler_type", "Nhóm khách"),
        ("interests", "Sở thích cá nhân"),
        ("site_name", "Tên địa điểm"),
        ("sites_visited", "Đã từng đến"),
        ("tour_duration", "Thời lượng"),
        ("tourist_rating", "Đánh giá"),
        ("satisfaction", "Hài lòng"),
    ]
    qs = Tourist.objects.all().order_by("tourist_id")

    return list_view(
        request,
        qs,
        "Tourist",
        cols,
        extra_context={
            "tourist_parts": _get_tourist_parts(),  # ✅ truyền vào template
        },
    )


def employee_list(request):
    cols = [
        ("emp_id", "ID"),
        ("emp_name", "Tên nhân viên"),
        ("email", "Email"),
        ("bod", "Ngày sinh"),
        ("sđt", "Số điện thoại"),
        ("address", "Địa chỉ"),
        ("count_consultation", "Số tư vấn"),
    ]
    qs = Employee.objects.all().order_by("emp_id")
    return list_view(request, qs, "Employee", cols)


def consultation_list(request):
    cols = [
        ("id", "ID"),
        ("user", "Khách"),
        ("des", "Điểm đến"),
        ("hotel", "Khách sạn"),
        ("created_date", "Ngày tạo"),
        ("travel_start", "Ngày khởi hành"),
        ("people_num", "Số người"),
        ("des_requirement", "Yêu cầu điểm đến"),
        ("expected_budget", "Ngân sách kỳ vọng"),
        ("hotel_requirement", "Yêu cầu khách sạn"),
        ("status", "Trạng thái"),
        ("emp", "Nhân viên phụ trách"),
    ]
    qs = (
        TourConsultation.objects
        .select_related("user", "des", "hotel", "emp")
        .order_by("-created_date")
    )

    return list_view(
        request,
        qs,
        "TourConsultation",
        cols,
        extra_context={
            "consultation_months": _get_consultation_months(),  # ✅ truyền vào template
        },
    )


# create record
@csrf_exempt
@require_http_methods(["GET","POST"])
def create_accommodation(request):
    if request.method == "POST":
        form = AccommodationForm(request.POST)
        if form.is_valid():
            obj = form.save(commit=False)
            # Tạo embedding trước khi lưu
            txt = f"{obj.hotel_name} {obj.street or ''} {obj.city} {obj.country} score:{obj.average_score or ''} price:{obj.price_avg or ''} currency:{obj.currency or ''}"
            vec = embed_text(txt)
            obj.embedding = vec if vec else None
            obj.save()
            messages.success(request, f"Đã tạo Accommodation: {obj.hotel_name}.")
            return redirect("accommodation_list")
    else:
        form = AccommodationForm()
    return render(request, "form_generic.html", {"title": "Tạo Accommodation", "form": form})
@csrf_exempt
@require_http_methods(["GET","POST"])
def create_destination(request):
    if request.method == "POST":
        form = DestinationForm(request.POST)
        if form.is_valid():
            obj = form.save(commit=False)
            txt = " ".join([
                obj.city_name or "", obj.region or "", obj.country or "",
                obj.description or "", obj.famous_food or "", obj.cultural_significance or ""
            ])
            vec = embed_text(txt)
            obj.embedding = vec if vec else None
            obj.save()
            messages.success(request, f"Đã tạo Destination: {obj.city_name}.")
            return redirect("destination_list")
    else:
        form = DestinationForm()
    return render(request, "form_generic.html", {"title": "Tạo Destination", "form": form})
@csrf_exempt
@require_http_methods(["GET","POST"])
def create_tourist(request):
    if request.method == "POST":
        form = TouristForm(request.POST)
        if form.is_valid():
            obj = form.save()
            messages.success(request, f"Đã tạo Tourist: {obj.name}.")
            return redirect("tourist_list")
    else:
        form = TouristForm()
    return render(request, "form_generic.html", {"title": "Tạo Tourist", "form": form})
@csrf_exempt
@require_http_methods(["GET","POST"])
def create_employee(request):
    if request.method == "POST":
        form = EmployeeForm(request.POST)
        if form.is_valid():
            obj = form.save()
            messages.success(request, f"Đã tạo Employee: {obj.emp_name}.")
            return redirect("employee_list")
    else:
        form = EmployeeForm()
    return render(request, "form_generic.html", {"title": "Tạo Employee", "form": form})
# ===== Upload pages
@csrf_exempt
@require_http_methods(["GET","POST"])
def upload_accommodation(request):
    form = UploadForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        df = load_dataframe_from_source(form.cleaned_data.get("file"), getattr(form.cleaned_data.get("file"), "name", ""), form.cleaned_data.get("gsheet_url"))
        # Chuẩn hoá cột tối thiểu
        required = ["hotel_id","hotel_name","city","country"]
        missing = [c for c in required if c not in df.columns]
        if missing:
            messages.error(request, f"Thiếu cột bắt buộc: {missing}")
            return redirect("upload_accommodation")

        # Gắn embedding trước khi lưu
        to_create = []
        for _, r in df.iterrows():
            txt = f"{r.get('hotel_name','')} {r.get('street','')} {r.get('city','')} {r.get('country','')} score:{r.get('average_score','')} price:{r.get('price_avg','')} currency:{r.get('currency','')}"
            vec = embed_text(txt)  # [] nếu thiếu API key -> vẫn lưu được
            to_create.append(Accommodation(
                hotel_id=str(r.get("hotel_id")),
                hotel_name=str(r.get("hotel_name","")),
                street=r.get("street") if pd.notna(r.get("street")) else None,
                city=str(r.get("city","")),
                country=str(r.get("country","")),
                average_score=float(r.get("average_score")) if pd.notna(r.get("average_score")) else None,
                price_avg=float(r.get("price_avg")) if pd.notna(r.get("price_avg")) else None,
                currency=str(r.get("currency")) if pd.notna(r.get("currency")) else None,
                total_reviews=int(r.get("total_reviews")) if pd.notna(r.get("total_reviews")) else None,
                total_negative_reviews=int(r.get("total_negative_reviews")) if pd.notna(r.get("total_negative_reviews")) else None,
                total_positive_reviews=int(r.get("total_positive_reviews")) if pd.notna(r.get("total_positive_reviews")) else None,
                embedding=vec if vec else None
            ))
        with transaction.atomic():
            Accommodation.objects.bulk_create(to_create, ignore_conflicts=True)
        messages.success(request, f"Đã nhập {len(to_create)} dòng Accommodation.")
        return redirect("accommodation_list")
    return render(request, "upload.html", {"title":"Upload Accommodation","form":form})
@csrf_exempt
@require_http_methods(["GET","POST"])
def upload_destination(request):
    form = UploadForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        df = load_dataframe_from_source(form.cleaned_data.get("file"), getattr(form.cleaned_data.get("file"), "name", ""), form.cleaned_data.get("gsheet_url"))
        required = ["des_id","city_name","country"]
        missing = [c for c in required if c not in df.columns]
        if missing:
            messages.error(request, f"Thiếu cột bắt buộc: {missing}")
            return redirect("upload_destination")

        to_create = []
        for _, r in df.iterrows():
            txt = " ".join(str(x) for x in [
                r.get("city_name",""), r.get("region",""), r.get("country",""),
                r.get("description",""), r.get("famous_food",""), r.get("cultural_significance","")
            ] if pd.notna(x))
            vec = embed_text(txt)
            to_create.append(Destination(
                des_id=str(r.get("des_id")),
                city_name=str(r.get("city_name","")),
                region=str(r.get("region")) if pd.notna(r.get("region")) else None,
                country=str(r.get("country","")),
                currency=str(r.get("currency")) if pd.notna(r.get("currency")) else None,
                majority_religion=str(r.get("majority_religion")) if pd.notna(r.get("majority_religion")) else None,
                language=str(r.get("language")) if pd.notna(r.get("language")) else None,
                description=str(r.get("description")) if pd.notna(r.get("description")) else None,
                famous_food=str(r.get("famous_food")) if pd.notna(r.get("famous_food")) else None,
                budget_level=str(r.get("budget_level")) if pd.notna(r.get("budget_level")) else None,
                best_season=str(r.get("best_season")) if pd.notna(r.get("best_season")) else None,
                cultural_significance=str(r.get("cultural_significance")) if pd.notna(r.get("cultural_significance")) else None,
                safety=str(r.get("safety")) if pd.notna(r.get("safety")) else None,
                embedding=vec if vec else None
            ))
        with transaction.atomic():
            Destination.objects.bulk_create(to_create, ignore_conflicts=True)
        messages.success(request, f"Đã nhập {len(to_create)} dòng Destination.")
        return redirect("destination_list")
    return render(request, "upload.html", {"title":"Upload Destination","form":form})
@csrf_exempt
@require_http_methods(["GET","POST"])
def upload_tourist(request):
    form = UploadForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        df = load_dataframe_from_source(form.cleaned_data.get("file"), getattr(form.cleaned_data.get("file"), "name", ""), form.cleaned_data.get("gsheet_url"))
        required = ["tourist_id","name"]
        missing = [c for c in required if c not in df.columns]
        if missing:
            messages.error(request, f"Thiếu cột bắt buộc: {missing}")
            return redirect("upload_tourist")

        to_create = []
        for _, r in df.iterrows():
            to_create.append(Tourist(
                tourist_id=str(r.get("tourist_id")),
                name=str(r.get("name","")),
                country=r.get("country"),
                age=int(r.get("age")) if pd.notna(r.get("age")) else None,
                gender=r.get("gender"),
                destination_preferences=r.get("destination_preferences"),
                mode_of_travel=r.get("mode_of_travel"),
                accommodation_preferences=r.get("accommodation_preferences"),
                planning_methods=r.get("planning_methods"),
                tour_preferences=r.get("tour_preferences"),
                travel_budget=r.get("travel_budget"),
                traveler_type=r.get("traveler_type"),
                interests=r.get("interests"),
                site_name=r.get("site_name"),
                sites_visited=r.get("sites_visited"),
                tour_duration=r.get("tour_duration"),
                tourist_rating=float(r.get("tourist_rating")) if pd.notna(r.get("tourist_rating")) else None,
                satisfaction=r.get("satisfaction"),
            ))
        with transaction.atomic():
            Tourist.objects.bulk_create(to_create, ignore_conflicts=True)
        messages.success(request, f"Đã nhập {len(to_create)} dòng Tourist.")
        return redirect("tourist_list")
    return render(request, "upload.html", {"title":"Upload Tourist","form":form})
@csrf_exempt
@require_http_methods(["GET","POST"])
def upload_employee(request):
    form = UploadForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        df = load_dataframe_from_source(form.cleaned_data.get("file"), getattr(form.cleaned_data.get("file"), "name", ""), form.cleaned_data.get("gsheet_url"))
        required = ["emp_id","emp_name","email"]
        missing = [c for c in required if c not in df.columns]
        if missing:
            messages.error(request, f"Thiếu cột bắt buộc: {missing}")
            return redirect("upload_employee")

        to_create = []
        for _, r in df.iterrows():
            to_create.append(Employee(
                emp_id=str(r.get("emp_id")),
                emp_name=str(r.get("emp_name","")),
                email=str(r.get("email","")),
                bod=r.get("bod") if pd.notna(r.get("bod")) else None,
                sđt=str(r.get("sđt")) if pd.notna(r.get("sđt")) else None,
                address=str(r.get("address")) if pd.notna(r.get("address")) else None,
            ))
        with transaction.atomic():
            Employee.objects.bulk_create(to_create, ignore_conflicts=True)
        messages.success(request, f"Đã nhập {len(to_create)} dòng Employee.")
        return redirect("employee_list")
    return render(request, "upload.html", {"title":"Upload Employee","form":form})

# ===== Tạo Consultation (form + chatbot tab)
def api_search_tourists(request):
    q = (request.GET.get("q") or "").strip()
    qs = Tourist.objects.all()
    if q:
        qs = qs.filter(
            Q(name__icontains=q) |
            Q(country__icontains=q) |
            Q(tourist_id__icontains=q)
        )
    results = [
        {"id": t.pk, "text": f"{t.name} (ID {t.tourist_id})"}
        for t in qs.order_by("tourist_id")[:20]
    ]
    return JsonResponse({"results": results})

def api_search_destinations(request):
    q = (request.GET.get("q") or "").strip()
    qs = Destination.objects.all()
    if q:
        qs = qs.filter(
            Q(city_name__icontains=q) |
            Q(country__icontains=q)
        )
    results = [
        {"id": d.pk, "text": f"{d.city_name}, {d.country}"}
        for d in qs.order_by("city_name")[:20]
    ]
    return JsonResponse({"results": results})


def api_search_hotels(request):
    q = (request.GET.get("q") or "").strip()
    qs = Accommodation.objects.all()
    if q:
        qs = qs.filter(
            Q(hotel_name__icontains=q) |
            Q(city__icontains=q) |
            Q(country__icontains=q)
        )
    results = [
        {"id": h.pk, "text": f"{h.hotel_name} - {h.city}, {h.country}"}
        for h in qs.order_by("hotel_name")[:20]
    ]
    return JsonResponse({"results": results})


def api_search_employees(request):
    q = (request.GET.get("q") or "").strip()
    qs = Employee.objects.all()
    if q:
        qs = qs.filter(
            Q(emp_name__icontains=q) |
            Q(emp_id__icontains=q) |
            Q(email__icontains=q)
        )
    results = [
        {"id": e.pk, "text": f"{e.emp_id} - {e.emp_name}"}
        for e in qs.order_by("emp_id")[:20]
    ]
    return JsonResponse({"results": results})

@csrf_exempt
@require_http_methods(["GET","POST"])
def create_consultation(request):
    if request.method == "POST":
        form = TourConsultationForm(request.POST)
        if form.is_valid():
            cons = form.save()
            messages.success(request, f"Tạo Consultation #{cons.id} thành công.")
            return redirect("consultation_list")
    else:
        form = TourConsultationForm()
    return render(request, "consultation_form.html", {"form": form})
@csrf_exempt
@require_http_methods(["POST"])
def export_consultations_now(request):
    """Xuất các tour consultation của hôm nay sang Google Sheets ngay lập tức."""
    today = timezone.localdate()
    start = timezone.make_aware(timezone.datetime.combine(today, timezone.datetime.min.time()))
    end = timezone.make_aware(timezone.datetime.combine(today, timezone.datetime.max.time()))
    qs = TourConsultation.objects.filter(created_date__range=(start, end)).select_related("user","des","hotel","emp")
    try:
        df = export_consultations_eod(qs)
        messages.success(request, f"Đã export {len(df)} konsult hôm nay lên Google Sheets.")
    except Exception as e:
        messages.error(request, f"Export lỗi: {e}")
    return redirect("consultation_list")
@csrf_exempt
@require_http_methods(["GET","POST"])
def import_consultations_from_gsheet(request):
    """
    Import TourConsultation từ Google Sheets (dùng URL hoặc ID → CSV export).
    Yêu cầu cột tối thiểu: user, des, hotel, travel_start, people_num, status, emp (tuỳ có)
    """
    form = UploadForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            df = load_dataframe_from_source(
                file_obj=None,
                filename="",
                gsheet_url=form.cleaned_data.get("gsheet_url")
            )
        except Exception as e:
            messages.error(request, f"Không đọc được Google Sheets: {e}")
            return redirect("import_consultations_from_gsheet")

        required = ["user","des","hotel","travel_start","people_num","status"]
        missing = [c for c in required if c not in df.columns]
        if missing:
            messages.error(request, f"Thiếu cột bắt buộc: {missing}")
            return redirect("import_consultations_from_gsheet")

        created = 0
        with transaction.atomic():
            for _, r in df.iterrows():
                user = Tourist.objects.filter(tourist_id=str(r.get("user"))).first()
                des = Destination.objects.filter(des_id=str(r.get("des"))).first() if pd.notna(r.get("des")) else None
                hotel = Accommodation.objects.filter(hotel_id=str(r.get("hotel"))).first() if pd.notna(r.get("hotel")) else None
                emp = Employee.objects.filter(emp_id=str(r.get("emp"))).first() if pd.notna(r.get("emp")) else None

                # travel_start có thể là yyyy-mm-dd
                ts = None
                if pd.notna(r.get("travel_start")) and str(r.get("travel_start")).strip():
                    try:
                        ts = pd.to_datetime(r.get("travel_start")).date()
                    except Exception:
                        ts = None

                if not user:
                    continue  # bỏ qua dòng nếu không tìm thấy user

                TourConsultation.objects.create(
                    user=user,
                    des=des,
                    hotel=hotel,
                    travel_start=ts,
                    people_num=int(r.get("people_num")) if pd.notna(r.get("people_num")) else None,
                    des_requirement=r.get("des_requirement") if pd.notna(r.get("des_requirement")) else None,
                    expected_budget=r.get("expected_budget") if pd.notna(r.get("expected_budget")) else None,
                    hotel_requirement=r.get("hotel_requirement") if pd.notna(r.get("hotel_requirement")) else None,
                    status=str(r.get("status")) if pd.notna(r.get("status")) else "draft",
                    emp=emp
                )
                created += 1

        messages.success(request, f"Đã import {created} TourConsultation từ Google Sheets.")
        return redirect("consultation_list")

    return render(request, "upload.html", {"title":"Import TourConsultation từ Google Sheets","form":form})

# ===== Chatbot hỗ trợ tư vấn (rule-based + filter DB)
TOPK_DEST = 5
TOPK_HOTELS = 3
@csrf_exempt
@require_http_methods(["GET", "POST"])
def chatbot(request):
    """
    Chat kiểu ChatGPT:
    - Lưu lịch sử hội thoại (session).
    - Dịch VI -> EN cho câu hỏi -> lấy embedding -> cosine với Destination.embedding (JSON) trong DB.
    - Lấy top-K destination + top-3 hotel cho mỗi thành phố.
    - Gọi Gemini để tổng hợp trả lời TIẾNG VIỆT dựa trên ngữ cảnh đã retrieve (RAG).
    """
    # 🧹 Khi user refresh hoặc mở lại trang => reset lịch sử
    if request.method == "GET":
        request.session.pop("chat_history", None)
        request.session.pop("chat_session_id", None)  # nếu bạn có dùng session_id riêng
        request.session.modified = True
        return render(request, "chatbot.html", {
            "message": "",
            "chat": [],
            "suggestions": [],
        })
    # ------------------ POST: khi người dùng gửi tin nhắn ------------------
    chat = request.session.get("chat_history", [])  # [{role: 'user'|'assistant', 'text': str}]
    suggestions_ui: List[Dict[str, Any]] = []       # để bạn render card điểm đến/khách sạn nếu muốn
    user_msg_vi = ""

    if request.method == "POST":
        user_msg_vi = (request.POST.get("message", "") or "").strip()
        if user_msg_vi:
            # 1) Lưu tin nhắn user vào lịch sử
            chat.append({"role": "user", "text": user_msg_vi})

            # 2) Dịch VI -> EN (để match với embedding EN trong DB)
            query_en = translate_vi_to_en(user_msg_vi)

            # 3) Embed câu hỏi EN
            try:
                q_vec = embed_text_en(query_en)  # np.ndarray
            except Exception as e:
                # lỗi model -> trả simple message, vẫn render lịch sử
                err = f"Không tạo được embedding cho câu hỏi. Chi tiết: {e}"
                chat.append({"role": "assistant", "text": err})
                request.session["chat_history"] = chat
                request.session.modified = True
                return render(request, "chatbot.html", {
                    "message": user_msg_vi, "chat": chat, "suggestions": suggestions_ui
                })

            # 4) RAG: Tính cosine với Destination.embedding
            dest_scores: List[Dict[str, Any]] = []
            qs = Destination.objects.exclude(embedding__isnull=True)

            for d in qs.iterator():
                d_vec = _to_np(d.embedding)
                if d_vec is None:
                    continue
                score = cosine_sim(q_vec, d_vec)
                dest_scores.append({"destination": d, "score": score})

            dest_scores.sort(key=lambda x: x["score"], reverse=True)
            top_dest = dest_scores[:TOPK_DEST]

            # 5) Với mỗi destination -> lấy top hotel
            for item in top_dest:
                d = item["destination"]
                hotels = list(
                    Accommodation.objects.filter(city__iexact=d.city_name)
                    .order_by("-average_score")[:TOPK_HOTELS]
                )
                item["hotels"] = hotels
                # Gợi ý UI card
                suggestions_ui.append({
                    "destination": d,
                    "hotels": hotels,
                    "score": item["score"],
                })

            # 6) Gọi LLM (Gemini) để trả lời bằng tiếng Việt dựa trên ngữ cảnh
            answer_vi = llm_answer_vi(user_msg_vi, top_dest)
            chat.append({"role": "assistant", "text": answer_vi})

            # 7) Lưu lại lịch sử vào session
            request.session["chat_history"] = chat
            request.session.modified = True

    return render(request, "chatbot.html", {
        "message": user_msg_vi,
        "chat": chat,
        "suggestions": suggestions_ui,   # nếu muốn hiển thị card điểm đến/khách sạn
    })
# export file csv cho các bảng
ALLOWED_PREFIXES = {
    "accommodation_fast":  "accommodation_fast.csv",
    "accommodation_full":  "accommodation_full.csv",
    "destination_fast":    "destination_fast.csv",
    "destination_full":    "destination_full.csv",
    "employee_fast":       "employee_fast.csv",
    "employee_full":       "employee_full.csv",
    # Các key cho TourConsultation theo tháng sẽ truyền 'YYYY-MM'
    # Các key cho Tourist chunk sẽ truyền 'full_partXX.csv.gz'
}

def _safe_export_path(filename: str) -> Path:
    p = settings.EXPORTS_DIR / filename
    # chống path traversal
    if not p.resolve().as_posix().startswith(settings.EXPORTS_DIR.resolve().as_posix()):
        raise Http404("Invalid path")
    return p
# Hàm xử lý việc dowload file
def download_export_small(request, table: str, flavor: str):
    """
    table ∈ accommodation|destination|employee
    flavor ∈ fast|full
    """
    key = f"{table}_{flavor}.csv"
    p = _safe_export_path(key)

    # Nếu chưa có file -> auto build bằng command
    if not p.exists():
        try:
            call_command("build_small_exports")   # ⬅ GỌI LỆNH BUILD
        except Exception as e:
            raise Http404(f"Không thể tạo file export: {e}")

    # Build xong mà vẫn không có ==> báo lỗi thật
    if not p.exists():
        raise Http404("Không tìm thấy file export sau khi build. Vui lòng thử lại sau.")

    return FileResponse(open(p, "rb"), as_attachment=True, filename=key)

def download_export_consultation_month(request, ym: str):
    """
    ym = 'YYYY-MM'
    """
    filename = f"tourconsultation_{ym}.csv"
    p = _safe_export_path(filename)

    if not p.exists():
        try:
            call_command("export_consultations_eod")  # ⬅ command hiện tại chỉ xuất NGÀY HÔM NAY
            # => Nếu muốn xuất theo từng tháng thật sự, cần viết thêm 1 command khác (để nhận tham số ym)
        except Exception as e:
            raise Http404(f"Không thể tạo file consultation: {e}")

    if not p.exists():
        raise Http404("Không tìm thấy file consultation sau khi build. Vui lòng thử lại sau.")

    return FileResponse(open(p, "rb"), as_attachment=True, filename=filename)

def _get_consultation_months():
    """
    Đọc thư mục exports và trả về danh sách 'YYYY-MM'
    dựa trên các file: tourconsultation_YYYY-MM.csv
    """
    exports_dir: Path = settings.EXPORTS_DIR
    months = []
    if exports_dir.exists():
        for p in exports_dir.glob("tourconsultation_*.csv"):
            name = p.name  # ví dụ: 'tourconsultation_2025-10.csv'
            if name.startswith("tourconsultation_") and name.endswith(".csv"):
                ym = name[len("tourconsultation_"):-4]  # cắt 'tourconsultation_' và '.csv' -> '2025-10'
                months.append(ym)

    # sort mới nhất trước cho tiện chọn
    months.sort(reverse=True)
    return months
def download_export_tourist_chunk(request, part: str):
    """
    part = 'tourist_full_part01.csv.gz' ... 'tourist_full_partNN.csv.gz'
    (chính là p.name bạn lấy từ thư mục exports)
    """
    if not part.startswith("tourist_full_part") or not part.endswith(".csv.gz"):
        raise Http404("Tên part không hợp lệ.")

    p = _safe_export_path(part)

    if not p.exists():
        try:
            call_command("build_tourist_chunked")   # ⬅ build ALL parts
        except Exception as e:
            raise Http404(f"Không thể tạo file tourist chunk: {e}")

    if not p.exists():
        raise Http404("Không tìm thấy file tourist chunk sau khi build. Vui lòng thử lại sau.")

    return FileResponse(open(p, "rb"), as_attachment=True, filename=part)

def _get_tourist_parts():
    """
    Đọc thư mục exports và trả về danh sách file tourist_full_part*.csv.gz
    dùng cho dropdown "Tải theo part (.csv.gz)".
    """
    exports_dir: Path = settings.EXPORTS_DIR
    parts = []
    if exports_dir.exists():
        parts = sorted(
            p.name
            for p in exports_dir.glob("tourist_full_part*.csv.gz")
        )
    return parts

#________________Trực quan_________________________

from django.http import JsonResponse
from django.views.decorators.http import require_GET
from django.views.decorators.cache import cache_page
from django.db.models import Count
from django.db.models.functions import Lower, Trim
@csrf_exempt
@require_GET
@cache_page(60 * 10)  # cache 10 phút để nhẹ DB
# Code vẽ chart Acommodation
def accommodation_dashboard(request):
    ctx = {
        "title": "Accommodation Dashboard",
        # nếu cần truyền tourist_parts cho link tải ở dashboard, thêm vào đây
    }
    return render(request, "accommodation_dashboard.html", ctx)
def accommodation_kpis(request):
    qs = Accommodation.objects.all()
    avg_price = qs.aggregate(v=Avg(Coalesce('price_avg', 0.0)))['v'] or 0.0
    avg_score = qs.aggregate(v=Avg(Coalesce('average_score', 0.0)))['v'] or 0.0

    sums = qs.aggregate(
        pos=Sum(Coalesce('total_positive_reviews', 0)),
        neg=Sum(Coalesce('total_negative_reviews', 0)),
        tot=Sum(Coalesce('total_reviews', 0)),
    )
    pos, neg, tot = sums['pos'] or 0, sums['neg'] or 0, sums['tot'] or 0
    pos_rate = float(pos) / float(tot) if tot > 0 else 0.0

    return JsonResponse({
        "avg_price": round(float(avg_price), 2),
        "avg_score": round(float(avg_score), 2),
        "positive_rate": round(pos_rate, 4),
        "totals": {"positive": int(pos), "negative": int(neg), "all": int(tot)}
    })


def accommodation_top10_scatter(request):
    """
    Top 10 khách sạn 'giá rẻ nhưng điểm cao':
    - Ưu tiên average_score cao (desc) sau đó price_avg tăng (asc).
    - Trả x=price_avg, y=average_score, r=total_reviews (bubble size).
    """
    qs = (
        Accommodation.objects
        .exclude(average_score__isnull=True)
        .exclude(price_avg__isnull=True)
        .annotate(
            x=Coalesce(F('price_avg'), Value(0.0), output_field=FloatField()),
            y=Coalesce(F('average_score'), Value(0.0), output_field=FloatField()),
            r=Coalesce(F('total_reviews'), Value(0), output_field=IntegerField()),
        )
        .values('hotel_name', 'city', 'country', 'x', 'y', 'r')
        .order_by('-y', 'x')[:50]
    )

    rows = sorted(qs, key=lambda o: (float(o['x'] or 0), -float(o['y'] or 0)))[:10]

    items = [{
        "hotel_name": (r['hotel_name'] or "").strip(),
        "city": (r['city'] or "").strip(),
        "country": (r['country'] or "").strip(),
        "x": float(r['x'] or 0.0),
        "y": float(r['y'] or 0.0),
        "r": int(r['r'] or 0),
        "tooltip": f"{(r['hotel_name'] or '').strip()} • {(r['city'] or '').strip()} • {(r['country'] or '').strip()}",
    } for r in rows]

    return JsonResponse({"items": items})


def accommodation_city_avgs(request):
    """
    Bar chart so sánh Avg Price và Avg Score theo city.
    Trả về mỗi city: {city, avg_price, avg_score, n}
    """
    qs = (Accommodation.objects
          .exclude(city__isnull=True).exclude(city__exact="")
          .values("city")
          .annotate(
              avg_price=Avg(Coalesce('price_avg', 0.0)),
              avg_score=Avg(Coalesce('average_score', 0.0)),
              n=Count('hotel_id')
          )
          .order_by('-avg_price'))
    items = [{
        "city": r["city"],
        "avg_price": round(float(r["avg_price"] or 0.0), 2),
        "avg_score": round(float(r["avg_score"] or 0.0), 2),
        "n": int(r["n"] or 0),
    } for r in qs]
    return JsonResponse({"items": items})


def accommodation_city_sentiment(request):
    """
    Combo chart (bars/line): positive vs negative rate theo city.
    Trả về: {city, pos_rate, neg_rate, total_reviews}
    """
    qs = (Accommodation.objects
          .exclude(city__isnull=True).exclude(city__exact="")
          .values("city")
          .annotate(
              pos=Sum(Coalesce('total_positive_reviews', 0)),
              neg=Sum(Coalesce('total_negative_reviews', 0)),
              tot=Sum(Coalesce('total_reviews', 0)),
          ))

    items = []
    for r in qs:
        tot = int(r["tot"] or 0)
        pos = int(r["pos"] or 0)
        neg = int(r["neg"] or 0)
        pos_rate = float(pos) / tot if tot > 0 else 0.0
        neg_rate = float(neg) / tot if tot > 0 else 0.0
        items.append({
            "city": r["city"],
            "pos_rate": round(pos_rate, 4),
            "neg_rate": round(neg_rate, 4),
            "total_reviews": tot
        })
    # sắp xếp theo pos_rate giảm dần cho trực quan
    items.sort(key=lambda d: d["pos_rate"], reverse=True)
    return JsonResponse({"items": items})


def accommodation_country_negative(request):
    """
    Choropleth: tổng negative reviews theo country.
    Trả về: [{country, negative_reviews}]
    """
    qs = (Accommodation.objects
          .exclude(country__isnull=True).exclude(country__exact="")
          .values("country")
          .annotate(negative=Sum(Coalesce('total_negative_reviews', 0)))
          .order_by('-negative'))
    items = [{
        "country": r["country"],
        "negative_reviews": int(r["negative"] or 0)
    } for r in qs]
    return JsonResponse({"items": items})
# Code vẽ destination
def destination_dashboard(request):
    ctx = {
        "title": "Destination Dashboard",
        # nếu cần truyền tourist_parts cho link tải ở dashboard, thêm vào đây
    }
    return render(request, "destination_dashboard.html", ctx)
def destination_kpis(request):
    """
    KPI tiles:
    - countries_count: số quốc gia khác nhau
    - regions_count: số vùng khác nhau
    - safe_rate: tỷ lệ điểm đến 'an toàn' (heuristic: safety bắt đầu bằng 'generally safe')
    """
    total = Destination.objects.count()
    countries = (Destination.objects.exclude(country__isnull=True)
                 .exclude(country__exact="").values("country").distinct().count())
    regions = (Destination.objects.exclude(region__isnull=True)
               .exclude(region__exact="").values("region").distinct().count())

    # safe heuristic
    safe_qs = (Destination.objects
               .exclude(safety__isnull=True).exclude(safety__exact="")
               .annotate(s=Lower(Trim(F("safety"))))
               .filter(s__startswith="generally safe"))
    safe_cnt = safe_qs.count()
    safe_rate = float(safe_cnt) / float(total) if total > 0 else 0.0

    return JsonResponse({
        "countries_count": countries,
        "regions_count": regions,
        "safe_rate": round(safe_rate, 4),
        "total": total
    })


def destination_country_counts(request):
    """
    Choropleth: số điểm đến theo country.
    Trả về: [{country, count}]
    """
    qs = (Destination.objects
          .exclude(country__isnull=True).exclude(country__exact="")
          .values("country").annotate(count=Count("des_id")).order_by("-count"))
    items = [{"country": r["country"], "count": int(r["count"])} for r in qs]
    return JsonResponse({"items": items})


def destination_region_counts(request):
    """
    Bar/Map phụ: số điểm đến theo region.
    Trả về: [{region, count}]
    """
    qs = (Destination.objects
          .exclude(region__isnull=True).exclude(region__exact="")
          .values("region").annotate(count=Count("des_id")).order_by("-count"))
    items = [{"region": r["region"], "count": int(r["count"])} for r in qs]
    return JsonResponse({"items": items})


def destination_budget_distribution(request):
    """
    Treemap: phân bố theo budget_level.
    Trả về: [{label, count}]
    """
    qs = (Destination.objects
          .exclude(budget_level__isnull=True).exclude(budget_level__exact="")
          .annotate(label=Trim(F("budget_level")))
          .values("label").annotate(count=Count("des_id")).order_by("-count"))
    items = [{"label": r["label"], "count": int(r["count"])} for r in qs]
    return JsonResponse({"items": items})


def destination_best_season(request):
    """
    Donut: best_season (chuẩn hóa Autumn->Fall).
    Trả về: [{label, count}]
    """
    rows = (Destination.objects
            .exclude(best_season__isnull=True).exclude(best_season__exact="")
            .annotate(season=Lower(Trim(F("best_season"))))
            .values("season").annotate(count=Count("des_id")).order_by("-count"))

    alias = {"autumn": "fall"}  # gộp Autumn => Fall
    tmp = {}
    total = 0
    for r in rows:
        s = alias.get(r["season"], r["season"])
        total += int(r["count"])
        tmp[s] = tmp.get(s, 0) + int(r["count"])
    items = [{"label": k.title(), "count": v} for k, v in tmp.items()]
    items.sort(key=lambda d: d["count"], reverse=True)
    return JsonResponse({"total": total, "items": items})


def destination_language_counts(request):
    """
    Treemap: ngôn ngữ phổ biến.
    Trả về: [{label, count}]
    Ghi chú: tách language theo ',', ';', 'and', '&'
    """
    import re
    splitter = re.compile(r"\s*(?:,|;| and | & )\s*", flags=re.I)

    items_map = {}
    for lang_str, in Destination.objects.exclude(language__isnull=True).exclude(language__exact="").values_list("language"):
        for token in splitter.split(lang_str.strip()):
            tok = token.strip()
            if not tok:
                continue
            lbl = tok.title()
            items_map[lbl] = items_map.get(lbl, 0) + 1

    items = [{"label": k, "count": v} for k, v in items_map.items()]
    items.sort(key=lambda d: d["count"], reverse=True)
    return JsonResponse({"items": items})


def destination_food_top10(request):
    """
    Bubble: top 10 famous_food (kèm country để tooltip).
    Trả về: [{label, count, country_sample}]
    """
    from collections import Counter, defaultdict
    foods = Counter()
    sample_country = defaultdict(str)

    for country, food in Destination.objects.values_list("country", "famous_food"):
        if not food:
            continue
        f = food.strip()
        if not f:
            continue
        foods[f] += 1
        if not sample_country[f] and country:
            sample_country[f] = country

    top = foods.most_common(10)
    items = [{"label": f, "count": c, "country": sample_country.get(f, "")} for f, c in top]
    return JsonResponse({"items": items})
# Code vẽ tourist dashboard
def tourist_dashboard(request):
    ctx = {
        "title": "Tourist Dashboard",
        # nếu cần truyền tourist_parts cho link tải ở dashboard, thêm vào đây
    }
    return render(request, "tourist_dashboard.html", ctx)

def traveler_type_counts(request):
    from .models import Tourist

    qs = (
        Tourist.objects
        .exclude(traveler_type__isnull=True)
        .exclude(traveler_type__exact="")
        .annotate(tt_norm=Lower(Trim('traveler_type')))
        .values('tt_norm')
        .annotate(count=Count('tourist_id'))
        .order_by('-count')
    )

    rows = list(qs)
    total = sum(r['count'] for r in rows) or 1
    data = [
        {"label": r['tt_norm'], "count": r['count'], "percent": round(100.0 * r['count'] / total, 2)}
        for r in rows
    ]
    return JsonResponse({"total": total, "items": data})
def traveler_age_distribution(request):
    # Lấy dữ liệu độ tuổi hợp lệ
    tourists = (
        Tourist.objects
        .exclude(age__isnull=True)
        .exclude(age__lte=0)
        .values_list('age', flat=True)
    )

    ages = list(tourists)
    if not ages:
        return JsonResponse({"bins": []})

    # Tạo 10 bin (nhóm tuổi)
    min_age, max_age = 20, 70
    bin_count = 10
    bin_size = (max_age - min_age) / bin_count
    bins = [{"x0": min_age + i * bin_size, "x1": min_age + (i + 1) * bin_size, "count": 0} for i in range(bin_count)]

    for age in ages:
        if age < min_age or age > max_age:
            continue
        idx = int((age - min_age) / bin_size)
        if idx == bin_count:  # nếu tuổi = max_age
            idx -= 1
        bins[idx]["count"] += 1

    return JsonResponse({"bins": bins})

def accommodation_preferences_distribution(request):
    tourists = Tourist.objects.exclude(accommodation_preferences__isnull=True).values_list('accommodation_preferences', flat=True)

    pref_count = {}

    for pref_str in tourists:
        prefs = [p.strip() for p in pref_str.replace(',', '/').replace(';', '/').split('/') if p.strip()]
        for p in prefs:
            pref_count[p] = pref_count.get(p, 0) + 1

    data = [{"type": k, "count": v} for k, v in pref_count.items()]
    data.sort(key=lambda x: x["count"], reverse=True)

    return JsonResponse({"preferences": data})
def mode_of_travel_distribution(request):
    # Lấy danh sách phương tiện hợp lệ
    tourists = Tourist.objects.exclude(mode_of_travel__isnull=True).values_list('mode_of_travel', flat=True)
    
    mode_count = {}
    for mode in tourists:
        if mode not in mode_count:
            mode_count[mode] = 0
        mode_count[mode] += 1
    
    data = [{"mode": k, "count": v} for k, v in mode_count.items()]
    return JsonResponse({"modes": data})

def site_name_distribution(request):
    tourists = Tourist.objects.exclude(site_name__isnull=True).values_list('site_name', flat=True)
    
    site_count = {}
    for site in tourists:
        if site not in site_count:
            site_count[site] = 0
        site_count[site] += 1

    data = [{"site": k, "count": v} for k, v in site_count.items()]
    return JsonResponse({"sites": data})
import re
def destination_preferences_distribution(request):
    tourists = Tourist.objects.exclude(destination_preferences__isnull=True).values_list('destination_preferences', flat=True)

    all_dest = []
    for dests in tourists:
        for dest in re.split(r"[;/,]", dests):
            all_dest.append(dest.strip())
    
    dest_count = {}
    for dest in all_dest:
        if dest not in dest_count:
            dest_count[dest] = 0
        dest_count[dest] += 1

    data = [{"type": k, "count": v} for k, v in dest_count.items()]
    return JsonResponse({"destinations": data})
from django.db.models import Avg
from django.db.models.functions import Cast
def tourist_summary(request):
    summary = Tourist.objects.aggregate(
        avg_satisfaction=Avg(Cast('satisfaction', FloatField())),
        avg_travel_budget=Avg(Cast('travel_budget', FloatField())),
        avg_age=Avg(Cast('age', FloatField())),
    )

    data = {
        "avg_satisfaction": round(summary["avg_satisfaction"] or 0, 2),
        "avg_travel_budget": round(summary["avg_travel_budget"] or 0),
        "avg_age": round(summary["avg_age"] or 0, 1),
    }
    return JsonResponse(data)
# Code vẽ tourist dashboard
def employee_dashboard(request):
    ctx = {
        "title": "Employee Dashboard",
        # nếu cần truyền tourist_parts cho link tải ở dashboard, thêm vào đây
    }
    return render(request, "employee_dashboard.html", ctx)
def employee_dashboard(request):
    today = date.today()

    # Tổng số nhân viên
    total_employees = Employee.objects.count()

    # Tuổi trung bình: tính từ bod
    employees = Employee.objects.all()
    ages = []
    for e in employees:
        if e.bod:
            age = today.year - e.bod.year - ((today.month, today.day) < (e.bod.month, e.bod.day))
            ages.append(age)
    avg_age = round(sum(ages)/len(ages), 1) if ages else 0

    # Nhân viên tư vấn nhiều nhất
    top_employee = employees.order_by('-count_consultation').first()
    top_employee_name = top_employee.emp_name if top_employee else "N/A"
    top_employee_count = top_employee.count_consultation if top_employee else 0

    context = {
        'title': 'EMPLOYEE DASHBOARD',
        'total_employees': total_employees,
        'avg_age': avg_age,
        'top_employee_name': top_employee_name,
        'top_employee_count': top_employee_count,
    }
    return render(request, 'employee_dashboard.html', context)



from datetime import date


def employee_age_distribution(request):
    today = date.today()
    employees = Employee.objects.exclude(bod__isnull=True)

    age_count = {}

    for emp in employees:
        if not emp.bod:
            continue
        # Tính tuổi
        age = today.year - emp.bod.year - ((today.month, today.day) < (emp.bod.month, emp.bod.day))
        # Gom tuổi vào nhóm 5 năm (ví dụ: 20-24, 25-29, ...)
        bin_start = (age // 5) * 5
        bin_label = f"{bin_start}-{bin_start+4}"
        age_count[bin_label] = age_count.get(bin_label, 0) + 1

    # Chuyển thành list và sort theo nhóm tuổi
    data = [{"age_group": k, "count": v} for k, v in age_count.items()]
    data.sort(key=lambda x: int(x["age_group"].split('-')[0]))

    return JsonResponse({"items": data})

def employee_consultation_summary(request):
    # Lấy 5 nhân viên có lượt tư vấn cao nhất
    top_employees = Employee.objects.all().order_by('-count_consultation')[:5]

    items = [
        {
            "emp_name": emp.emp_name,
            "count_consultation": emp.count_consultation
        }
        for emp in top_employees
    ]

    return JsonResponse({
        "title": "Top 5 nhân viên tư vấn nhiều nhất",
        "items": items
    })

def employee_city_distribution(request):
    employees = Employee.objects.exclude(address__isnull=True).exclude(address__exact="")
    
    # Lấy city (phần cuối của address)
    city_counts = {}
    for emp in employees:
        parts = emp.address.split(',')
        city = parts[-1].strip() if parts else "Unknown"
        city_counts[city] = city_counts.get(city, 0) + 1

    # Chuyển sang list dict
    data = [{"city": city, "count": count} for city, count in city_counts.items()]
    data.sort(key=lambda x: x["count"], reverse=True)  # sắp xếp giảm dần

    return JsonResponse({"items": data})

def employee_age_vs_consultation(request):
    today = date.today()
    employees = Employee.objects.exclude(bod__isnull=True)

    data = []
    for emp in employees:
        if not emp.bod:
            continue
        # Tính tuổi
        age = today.year - emp.bod.year - ((today.month, today.day) < (emp.bod.month, emp.bod.day))
        data.append({
            "emp_name": emp.emp_name,
            "age": age,
            "count_consultation": emp.count_consultation
        })

    return JsonResponse({"items": data})

##### tourconsultation dashboard ####

def tourconsultation_dashboard(request):
    tourconsultation = TourConsultation.objects.all()
    context = {
        "title": "Tourconsultation Dashboard",
        "tourconsultation": tourconsultation,
    }
    return render(request, "tourconsultation_dashboard.html", context)

from django.db.models import Count, F  # 👈 thêm dòng này

def popular_destinations_summary(request):
    data = (
        TourConsultation.objects
        .filter(des__isnull=False)
        .values(destination=F('des__city_name'))  # lấy city_name từ bảng Destination
        .annotate(total_consultations=Count('id'))
        .order_by('-total_consultations')[:5]
    )

    formatted = [
        {"destination": d["destination"], "count": d["total_consultations"]}
        for d in data
    ]
    return JsonResponse(formatted, safe=False)

def consultation_status_summary(request):
    """
    Trả về số lượng tư vấn theo trạng thái: Completed, Pending, Cancelled
    """
    data = (
        TourConsultation.objects
        .values("status")
        .annotate(count=Count("id"))
        .order_by("status")
    )
    result = [{"status": d["status"], "count": d["count"]} for d in data]
    return JsonResponse(result, safe=False)
from .models import TourConsultation
from django.db.models.functions import TruncDay, TruncMonth


def consultation_trend_summary(request):
    data = (
        TourConsultation.objects
        .annotate(month=TruncMonth('created_date'))
        .values('month')
        .annotate(total=Count('id'))
        .order_by('month')
    )

    # format dữ liệu cho dễ dùng ở JS
    items = [
        {
            "month": item['month'].strftime("%Y-%m"),
            "total": item['total']
        }
        for item in data
    ]

    return JsonResponse({"items": items})
from django.db.models import Avg
from django.http import JsonResponse
from .models import TourConsultation
from django.db.models.functions import ExtractMonth
from django.db.models.expressions import Func

def _nullif_empty(field_name: str):
    return Func(F(field_name), Value(''), function='NULLIF')

def consultation_summary(request):
    # 1) Trung bình ngân sách mong đợi (expected_budget có thể là varchar/chuỗi rỗng)
    avg_budget = (
        TourConsultation.objects.aggregate(
            expected_budget_avg=Avg(Cast(_nullif_empty('expected_budget'), FloatField()))
        ).get('expected_budget_avg') or 0
    )

    # 2) Tháng có lượt tư vấn nhiều nhất
    month_data = (
        TourConsultation.objects
        .annotate(month=ExtractMonth('created_date'))
        .values('month')
        .annotate(count=Count('pk'))           # dùng pk thay vì id
        .order_by('-count')
    )
    top_month = month_data[0]['month'] if month_data else None
    month_name = f"Tháng {top_month}" if top_month else "Không có dữ liệu"

    # 3) Tỉ lệ tư vấn thành công
    total = TourConsultation.objects.count()
    success = TourConsultation.objects.filter(status__iexact='done').count()
    success_rate = round((success / total) * 100, 2) if total > 0 else 0

    return JsonResponse({
        'avg_budget': round(avg_budget or 0, 0),
        'top_month': month_name,
        'success_rate': success_rate,
    })
def cost_distribution_by_people(request):
    data = (
        TourConsultation.objects
        .values('people_num')
        .annotate(
            avg_cost=Avg(
                Cast(_nullif_empty('expected_budget'), FloatField())
            )
        )
        .order_by('people_num')
    )

    items = [
        {
            "people_num": item['people_num'],
            "avg_cost": float(item['avg_cost']) if item['avg_cost'] else 0
        }
        for item in data
    ]

    return JsonResponse({"items": items})
def accommodation_kpis(request):
    """
    API trả KPI cho Accommodation dashboard.
    Dùng bởi file JS accommodation_kpis.js
    """
    qs = Accommodation.objects.all()

    avg_price = qs.aggregate(v=Avg(Coalesce('price_avg', 0.0)))['v'] or 0.0
    avg_score = qs.aggregate(v=Avg(Coalesce('average_score', 0.0)))['v'] or 0.0

    sums = qs.aggregate(
        pos=Sum(Coalesce('total_positive_reviews', 0)),
        neg=Sum(Coalesce('total_negative_reviews', 0)),
        tot=Sum(Coalesce('total_reviews', 0)),
    )
    pos = sums['pos'] or 0
    neg = sums['neg'] or 0
    tot = sums['tot'] or 0
    pos_rate = float(pos) / float(tot) if tot > 0 else 0.0

    return JsonResponse({
        "avg_price": float(avg_price),
        "avg_score": float(avg_score),
        "positive_rate_percent": pos_rate * 100.0,
        "totals": {
            "positive": int(pos),
            "negative": int(neg),
            "all": int(tot),
        }
    })


def destination_kpis(request):
    """
    API trả KPI cho Destination dashboard.
    Dùng bởi file JS destination_kpis.js
    """
    qs = Destination.objects.all()
    total = qs.count()

    countries = (qs.exclude(country__isnull=True)
                   .exclude(country__exact="")
                   .values("country").distinct().count())

    regions = (qs.exclude(region__isnull=True)
                 .exclude(region__exact="")
                 .values("region").distinct().count())

    safe_qs = (qs.exclude(safety__isnull=True)
                 .exclude(safety__exact="")
                 .filter(safety__istartswith="generally safe"))
    safe_cnt = safe_qs.count()
    safe_rate = float(safe_cnt) / float(total) if total > 0 else 0.0

    return JsonResponse({
        "countries_count": countries,
        "regions_count": regions,
        "safe_rate_percent": safe_rate * 100.0,
        "total_destinations": total,
    })

def tableau_dashboard(request):
    tableau_url = "https://public.tableau.com/views/YourDashboard/Sheet1?:showVizHome=no&:embed=true"
    context = {
        "title": "Dashboard Tableau",
        "tableau_url": tableau_url,
    }
    return render(request, "dashboard.html", context)
# Lập lịch
@csrf_exempt
@require_GET
def cron_build_exports(request):
    secret = os.environ.get("CRON_SECRET", "")

    # Lấy secret từ header HOẶC từ query ?token=
    header_token = request.headers.get("X-Cron-Secret")
    query_token  = request.GET.get("token")

    if secret and header_token != secret and query_token != secret:
        return HttpResponseForbidden("Forbidden")

    # Chạy 3 lệnh build dữ liệu
    call_command("export_consultations_eod")
    call_command("build_small_exports")
    call_command("build_tourist_chunked")

    return JsonResponse({"status": "ok"})
