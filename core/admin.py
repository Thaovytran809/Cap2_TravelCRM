from django.contrib import admin
from .models import Accommodation, Destination, Tourist, Employee, TourConsultation

@admin.register(Accommodation)
class AccommodationAdmin(admin.ModelAdmin):
    list_display = ("hotel_id","hotel_name","city","country","average_score","price_avg","currency","total_reviews")

@admin.register(Destination)
class DestinationAdmin(admin.ModelAdmin):
    list_display = ("des_id","city_name","region","country","best_season","safety")

@admin.register(Tourist)
class TouristAdmin(admin.ModelAdmin):
    list_display = ("tourist_id","name","country","age","gender","tour_duration","tourist_rating","satisfaction")

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ("emp_id","emp_name","email","sđt","count_consultation")

@admin.register(TourConsultation)
class TourConsultationAdmin(admin.ModelAdmin):
    list_display = ("id","user","des","hotel","created_date","status","emp")
