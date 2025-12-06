from django import forms
from .models import TourConsultation, Accommodation, Destination, Tourist, Employee

class UploadForm(forms.Form):
    file = forms.FileField(required=False, help_text="CSV/XLSX")
    gsheet_url = forms.URLField(required=False, label="Google Sheets link")

    def clean(self):
        c = super().clean()
        if not c.get("file") and not c.get("gsheet_url"):
            raise forms.ValidationError("Chọn file hoặc nhập Google Sheets URL.")
        return c

from django import forms
from django.urls import reverse_lazy

from .models import TourConsultation, Tourist, Employee, Destination, Accommodation


class TourConsultationForm(forms.ModelForm):
    class Meta:
        model = TourConsultation
        fields = [
            "user", "emp", "des", "hotel",
            "created_date", "travel_start", "people_num",
            "des_requirement", "expected_budget", "hotel_requirement",
            "status",
        ]
        labels = {
            "user": "Khách hàng",
            "emp": "Nhân viên phụ trách (mã NV)",
            "des": "Điểm đến",
            "hotel": "Khách sạn",
            "created_date": "Ngày tạo",
            "travel_start": "Ngày khởi hành",
            "people_num": "Số người",
            "des_requirement": "Yêu cầu điểm đến",
            "expected_budget": "Ngân sách kỳ vọng",
            "hotel_requirement": "Yêu cầu khách sạn",
            "status": "Trạng thái",
        }
        widgets = {
            "created_date": forms.DateTimeInput(
                attrs={"type": "datetime-local"}
            ),
            "travel_start": forms.DateInput(
                attrs={"type": "date"}
            ),
            "des_requirement": forms.Textarea(attrs={"rows": 3}),
            "hotel_requirement": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # ==============================
        # 1) Không load full bảng
        # ==============================
        self.fields["user"].queryset = Tourist.objects.none()
        self.fields["emp"].queryset = Employee.objects.none()
        self.fields["des"].queryset = Destination.objects.none()
        self.fields["hotel"].queryset = Accommodation.objects.none()

        # ==============================
        # 2) Khi EDIT, vẫn hiển thị value hiện tại
        # ==============================
        if self.instance and self.instance.pk:
            if self.instance.user_id:
                self.fields["user"].queryset = Tourist.objects.filter(pk=self.instance.user_id)
            if self.instance.emp_id:
                self.fields["emp"].queryset = Employee.objects.filter(pk=self.instance.emp_id)
            if self.instance.des_id:
                self.fields["des"].queryset = Destination.objects.filter(pk=self.instance.des_id)
            if self.instance.hotel_id:
                self.fields["hotel"].queryset = Accommodation.objects.filter(pk=self.instance.hotel_id)

        # ==============================
        # 3) Thiết lập REQUIRED / OPTIONAL
        # ==============================
        # Nhân viên phụ trách OPTIONAL
        self.fields["emp"].required = False
        self.fields["emp"].empty_label = "— Chưa gán nhân viên —"

        # User bắt buộc
        self.fields["user"].required = True

        # ==============================
        # 4) Gắn class + data-ajax-url cho các select AJAX
        # ==============================
        self.fields["user"].widget.attrs.update({
            "class": "form-select js-ajax-select",
            "data-ajax-url": reverse_lazy("api_search_tourists"),
            "data-placeholder": "Chọn khách hàng..."
        })
        self.fields["emp"].widget.attrs.update({
            "class": "form-select js-ajax-select",
            "data-ajax-url": reverse_lazy("api_search_employees"),
            "data-placeholder": "Chọn nhân viên (có thể bỏ trống)..."
        })
        self.fields["des"].widget.attrs.update({
            "class": "form-select js-ajax-select",
            "data-ajax-url": reverse_lazy("api_search_destinations"),
            "data-placeholder": "Chọn điểm đến..."
        })
        self.fields["hotel"].widget.attrs.update({
            "class": "form-select js-ajax-select",
            "data-ajax-url": reverse_lazy("api_search_hotels"),
            "data-placeholder": "Chọn khách sạn..."
        })

        # ==============================
        # 5) Bootstrap class cho các field còn lại
        # ==============================
        for name, field in self.fields.items():
            widget = field.widget
            # Hidden thì bỏ qua
            if getattr(widget, "input_type", None) == "hidden":
                continue

            # Các select ajax đã set class ở trên rồi, khỏi đụng nữa
            if name in ["user", "emp", "des", "hotel"]:
                continue

            if isinstance(widget, (forms.Select, forms.SelectMultiple)):
                widget.attrs.setdefault("class", "form-select")
            else:
                widget.attrs.setdefault("class", "form-control")

# 1) AccommodationForm – form đẹp, label tiếng Việt
# -------------------------------------------------
class AccommodationForm(forms.ModelForm):
    class Meta:
        model = Accommodation
        exclude = ["embedding"]  # không cho sửa embedding
        labels = {
            "hotel_name": "Tên khách sạn",
            "street": "Địa chỉ",
            "city": "Thành phố",
            "country": "Quốc gia",
            "average_score": "Điểm TB",
            "price_avg": "Giá trung bình",
            "currency": "Tiền tệ",
            "total_reviews": "Tổng review",
            "total_negative_reviews": "Review xấu",
            "total_positive_reviews": "Review tốt",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Set class bootstrap
        for name, field in self.fields.items():
            widget = field.widget
            if getattr(widget, "input_type", None) == "hidden":
                continue
            if isinstance(widget, (forms.Select, forms.SelectMultiple)):
                widget.attrs.setdefault("class", "form-select")
            else:
                widget.attrs.setdefault("class", "form-control")


# 2) DestinationForm – có dropdown optional cho
#    majority_religion, best_season, safety
# -------------------------------------------------
class DestinationForm(forms.ModelForm):
    class Meta:
        model = Destination
        exclude = ["embedding"]
        labels = {
            "city_name": "Thành phố",
            "region": "Vùng",
            "country": "Quốc gia",
            "currency": "Tiền tệ",
            "majority_religion": "Tôn giáo chính",
            "language": "Ngôn ngữ",
            "description": "Mô tả",
            "famous_food": "Ẩm thực nổi tiếng",
            "budget_level": "Mức chi phí",
            "best_season": "Mùa đẹp nhất",
            "cultural_significance": "Ý nghĩa văn hoá",
            "safety": "An toàn",
        }
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "famous_food": forms.Textarea(attrs={"rows": 3}),
            "cultural_significance": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # helper lấy DISTINCT value từ Destination
        def get_unique(field):
            qs = (
                Destination.objects
                .exclude(**{f"{field}__isnull": True})
                .exclude(**{f"{field}": ""})
                .values_list(field, flat=True)
                .distinct()
            )
            return [(v, v) for v in qs]

        # Set class bootstrap cho tất cả field
        for name, field in self.fields.items():
            widget = field.widget
            if getattr(widget, "input_type", None) == "hidden":
                continue
            if isinstance(widget, (forms.Select, forms.SelectMultiple)):
                widget.attrs.setdefault("class", "form-select")
            else:
                widget.attrs.setdefault("class", "form-control")

        # ===== 3 field dropdown OPTIONAL giống Tourist =====

        # Tôn giáo chính
        self.fields["majority_religion"] = forms.ChoiceField(
            required=False,  # optional
            label="Tôn giáo chính",
            choices=[("", "--- Tôn giáo chính ---")] + get_unique("majority_religion"),
            widget=forms.Select(attrs={"class": "form-select"}),
        )

        # Mùa đẹp nhất
        self.fields["best_season"] = forms.ChoiceField(
            required=False,
            label="Mùa đẹp nhất",
            choices=[("", "--- Mùa đẹp nhất ---")] + get_unique("best_season"),
            widget=forms.Select(attrs={"class": "form-select"}),
        )

        # An toàn
        self.fields["safety"] = forms.ChoiceField(
            required=False,
            label="An toàn",
            choices=[("", "--- Mức độ an toàn ---")] + get_unique("safety"),
            widget=forms.Select(attrs={"class": "form-select"}),
        )

from django import forms
from .models import Tourist


class TouristForm(forms.ModelForm):
    # ---- Khai báo riêng 2 field multi-select ----
    destination_preferences = forms.MultipleChoiceField(
        required=False,
        label="Nơi muốn đến",
        widget=forms.SelectMultiple(
            attrs={
                "class": "form-select",
                "size": 5,  # số dòng hiển thị trong list
            }
        ),
    )

    accommodation_preferences = forms.MultipleChoiceField(
        required=False,
        label="Ưu tiên chỗ ở",
        widget=forms.SelectMultiple(
            attrs={
                "class": "form-select",
                "size": 5,
            }
        ),
    )

    class Meta:
        model = Tourist
        # dùng tất cả field trừ khóa chính
        exclude = ["tourist_id"]

        labels = {
            "name": "Họ và tên",
            "country": "Quốc gia",
            "age": "Độ tuổi",
            "gender": "Giới tính",
            "destination_preferences": "Nơi muốn đến",
            "mode_of_travel": "Phương tiện di chuyển",
            "accommodation_preferences": "Ưu tiên chỗ ở",
            "planning_methods": "Cách lập kế hoạch chuyến đi",
            "tour_preferences": "Sở thích du lịch",
            "travel_budget": "Ngân sách dự kiến",
            "traveler_type": "Nhóm khách du lịch",
            "interests": "Sở thích cá nhân",
            "site_name": "Tên địa điểm",
            "sites_visited": "Địa điểm đã từng đến",
            "tour_duration": "Thời lượng tour",
            "tourist_rating": "Đánh giá của khách",
            "satisfaction": "Mức độ hài lòng",
        }
        widgets = {
            # các Textarea khác (giữ nguyên kiểu textarea)
            "interests": forms.Textarea(attrs={"rows": 3}),
            "sites_visited": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # ===== Helper: lấy token DISTINCT từ DB, tách theo dấu ';' =====
        def get_unique(field):
            """
            Lấy tất cả giá trị trong cột, tách theo ';',
            strip -> unique -> [(value, value), ...]
            """
            tokens = set()
            qs = (
                Tourist.objects
                .exclude(**{f"{field}__isnull": True})
                .exclude(**{f"{field}": ""})
                .values_list(field, flat=True)
                .distinct()
            )
            for raw in qs:
                for part in str(raw).split(";"):
                    val = part.strip()
                    if val:
                        tokens.add(val)
            return [(v, v) for v in sorted(tokens)]

        # ===== Set Bootstrap class cho tất cả field =====
        for name, field in self.fields.items():
            widget = field.widget

            # tránh lỗi vì Textarea không có input_type
            if getattr(widget, "input_type", None) == "hidden":
                continue

            # Select / SelectMultiple
            if isinstance(widget, (forms.Select, forms.SelectMultiple)):
                widget.attrs.setdefault("class", "form-select")
            else:
                widget.attrs.setdefault("class", "form-control")

        # ===== gender: dropdown 1 lựa chọn (từ token tách ';') =====
        self.fields["gender"].widget = forms.Select(
            choices=[("", "--- Chọn giới tính ---")] + get_unique("gender"),
            attrs={"class": "form-select"},
        )

        # ===== mode_of_travel, tour_preferences: dropdown 1 lựa chọn =====
        self.fields["mode_of_travel"].widget = forms.Select(
            choices=[("", "--- Phương tiện di chuyển ---")] + get_unique("mode_of_travel"),
            attrs={"class": "form-select"},
        )

        self.fields["tour_preferences"].widget = forms.Select(
            choices=[("", "--- Sở thích du lịch ---")] + get_unique("tour_preferences"),
            attrs={"class": "form-select"},
        )

        # ===== traveler_type: dropdown OPTIONAL =====
        self.fields["traveler_type"] = forms.ChoiceField(
            required=False,  # ✅ optional
            label="Nhóm khách du lịch",
            choices=[("", "--- Nhóm khách du lịch ---")] + get_unique("traveler_type"),
            widget=forms.Select(attrs={"class": "form-select"}),
        )

        # ===== planning_methods: dropdown 1 lựa chọn (từ token tách ';') =====
        self.fields["planning_methods"].widget = forms.Select(
            choices=[("", "--- Cách lập kế hoạch chuyến đi ---")] + get_unique("planning_methods"),
            attrs={"class": "form-select"},
        )

        # ===== destination & accommodation: multi-select, token tách ';' =====
        self.fields["destination_preferences"].choices = get_unique("destination_preferences")
        self.fields["accommodation_preferences"].choices = get_unique("accommodation_preferences")

        # Nếu đang edit record cũ -> tách chuỗi "A;B;C" thành list ["A","B","C"]
        instance = self.instance
        if instance and instance.pk:
            for fname in ["destination_preferences", "accommodation_preferences"]:
                raw = getattr(instance, fname) or ""
                initial = [v.strip() for v in str(raw).split(";") if v.strip()]
                self.fields[fname].initial = initial

    def save(self, commit=True):
        """
        Convert list (từ MultipleChoiceField) -> chuỗi 'A;B;C'
        rồi gán lại vào TextField trong model.
        """
        instance = super().save(commit=False)

        for fname in ["destination_preferences", "accommodation_preferences"]:
            values = self.cleaned_data.get(fname) or []
            # join bằng ';' cho khớp định dạng dữ liệu gốc
            setattr(instance, fname, ";".join(values) if values else "")

        if commit:
            instance.save()
        return instance


# 3) EmployeeForm – form đơn giản, label tiếng Việt
# -------------------------------------------------
class EmployeeForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = ["emp_name", "email", "bod", "sđt", "address"]
        labels = {
            "emp_name": "Tên nhân viên",
            "email": "Email",
            "bod": "Ngày sinh",
            "sđt": "Số điện thoại",
            "address": "Địa chỉ",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for name, field in self.fields.items():
            widget = field.widget
            if getattr(widget, "input_type", None) == "hidden":
                continue
            if isinstance(widget, (forms.Select, forms.SelectMultiple)):
                widget.attrs.setdefault("class", "form-select")
            else:
                widget.attrs.setdefault("class", "form-control")