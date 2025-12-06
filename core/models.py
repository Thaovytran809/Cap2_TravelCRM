from django.db import models
from django.utils import timezone

# ===== 1) Accommodation =====
class Accommodation(models.Model):
    hotel_id = models.AutoField(primary_key=True)
    hotel_name = models.CharField(max_length=255)
    street = models.CharField(max_length=255, blank=True, null=True)
    city = models.CharField(max_length=128)
    country = models.CharField(max_length=128)
    average_score = models.FloatField(blank=True, null=True)
    price_avg = models.FloatField(blank=True, null=True)
    currency = models.CharField(max_length=16, blank=True, null=True)
    total_reviews = models.IntegerField(blank=True, null=True)
    total_negative_reviews = models.IntegerField(blank=True, null=True)
    total_positive_reviews = models.IntegerField(blank=True, null=True)
    # Embedding JSON (không hiện lên UI list)
    embedding = models.JSONField(blank=True, null=True)

    def __str__(self):
        return f"{self.hotel_name} - {self.city}"

# ===== 2) Destination =====
class Destination(models.Model):
    des_id = models.AutoField(primary_key=True)
    city_name = models.CharField(max_length=128)
    region = models.CharField(max_length=128, blank=True, null=True)  # ví dụ: "Châu Âu", "Đông Nam Á"
    country = models.CharField(max_length=128)
    currency = models.CharField(max_length=16, blank=True, null=True)
    majority_religion = models.CharField(max_length=128, blank=True, null=True)
    language = models.CharField(max_length=128, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    famous_food = models.TextField(blank=True, null=True)
    budget_level = models.CharField(max_length=64, blank=True, null=True)
    best_season = models.CharField(max_length=128, blank=True, null=True)
    cultural_significance = models.TextField(blank=True, null=True)
    safety = models.CharField(max_length=64, blank=True, null=True)
    # Embedding JSON (không hiện lên UI list)
    embedding = models.JSONField(blank=True, null=True)

    def __str__(self):
        return f"{self.city_name}, {self.country}"

# ===== 3) User (Tourist) =====
class Tourist(models.Model):
    tourist_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=128)
    country = models.CharField(max_length=128, blank=True, null=True)
    age = models.IntegerField(blank=True, null=True)
    gender = models.CharField(max_length=32, blank=True, null=True)
    destination_preferences = models.TextField(blank=True, null=True)
    mode_of_travel = models.CharField(max_length=128, blank=True, null=True)
    accommodation_preferences = models.TextField(blank=True, null=True)
    planning_methods = models.TextField(blank=True, null=True)
    tour_preferences = models.TextField(blank=True, null=True)
    travel_budget = models.CharField(max_length=128, blank=True, null=True)
    traveler_type = models.CharField(max_length=128, blank=True, null=True)
    interests = models.TextField(blank=True, null=True)
    site_name = models.CharField(max_length=255, blank=True, null=True)
    sites_visited = models.TextField(blank=True, null=True)
    tour_duration = models.CharField(max_length=64, blank=True, null=True)
    tourist_rating = models.FloatField(blank=True, null=True)
    satisfaction = models.CharField(max_length=64, blank=True, null=True)

    def __str__(self):
        return f"{self.name} ({self.tourist_id})"

# ===== 4) Employee =====
class Employee(models.Model):
    emp_id = models.AutoField(primary_key=True)
    emp_name = models.CharField(max_length=128)
    email = models.EmailField()
    bod = models.DateField(blank=True, null=True)
    sđt = models.CharField(max_length=32, blank=True, null=True)  # số điện thoại
    address = models.CharField(max_length=255, blank=True, null=True)
    # Đếm số consultation của employee (tự động cập nhật qua signal)
    count_consultation = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.emp_name} ({self.emp_id})"

# ===== 5) TourConsultation =====
class TourConsultation(models.Model):
    STATUS_CHOICES = [
        ("reject", "Reject"),
        ("pedding", "Pending"),
        ("done", "Done"),
    ]
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(Tourist, on_delete=models.CASCADE)
    des = models.ForeignKey(Destination, on_delete=models.SET_NULL, blank=True, null=True)
    hotel = models.ForeignKey(Accommodation, on_delete=models.SET_NULL, blank=True, null=True)
    created_date = models.DateTimeField(default=timezone.now)  # mặc định today
    travel_start = models.DateField(blank=True, null=True)
    people_num = models.IntegerField(blank=True, null=True)
    des_requirement = models.TextField(blank=True, null=True)
    expected_budget = models.CharField(max_length=128, blank=True, null=True)
    hotel_requirement = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=32, choices=STATUS_CHOICES, default="draft")
    emp = models.ForeignKey(Employee, on_delete=models.SET_NULL, blank=True, null=True)

    def __str__(self):
        return f"Consultation #{self.id} for {self.user}"
