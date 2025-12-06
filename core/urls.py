from django.urls import path
from . import views

urlpatterns = [
    # List pages
    path("", views.destination_list, name="home"),
    path("accommodations/", views.accommodation_list, name="accommodation_list"),
    path("destinations/", views.destination_list, name="destination_list"),
    path("tourists/", views.tourist_list, name="tourist_list"),
    path("employees/", views.employee_list, name="employee_list"),
    path("consultations/", views.consultation_list, name="consultation_list"),

    # Upload
    path("upload/accommodation/", views.upload_accommodation, name="upload_accommodation"),
    path("upload/destination/", views.upload_destination, name="upload_destination"),
    path("upload/tourist/", views.upload_tourist, name="upload_tourist"),
    path("upload/employee/", views.upload_employee, name="upload_employee"),

    # Create consultation
    path("consultations/new/", views.create_consultation, name="create_consultation"),
    path("consultations/export-now/", views.export_consultations_now, name="export_consultations_now"),
    path("consultations/import-gsheet/", views.import_consultations_from_gsheet, name="import_consultations_from_gsheet"),

    # Chatbot
    path("chatbot/", views.chatbot, name="chatbot"),
    # create record
    path("accommodations/new/", views.create_accommodation, name="create_accommodation"),
    path("destinations/new/", views.create_destination, name="create_destination"),
    path("tourists/new/", views.create_tourist, name="create_tourist"),
    path("employees/new/", views.create_employee, name="create_employee"),
    # AJAX search endpoints
    path("api/search/tourists/", views.api_search_tourists, name="api_search_tourists"),
    path("api/search/employees/", views.api_search_employees, name="api_search_employees"),
    path("api/search/destinations/", views.api_search_destinations, name="api_search_destinations"),
    path("api/search/hotels/", views.api_search_hotels, name="api_search_hotels"),
    # Small tables
    path("exports/small/<str:table>/<str:flavor>/", views.download_export_small, name="download_export_small"),
    # TourConsultation theo tháng
    path("exports/consultation/<str:ym>/", views.download_export_consultation_month, name="download_export_consultation_month"),
    # Tourist chunk
    path("exports/tourist/<str:part>/", views.download_export_tourist_chunk, name="download_export_tourist_chunk"),
    # Trực quan
    # Accommodation analytics
    path("accommodations/dashboard/", views.accommodation_dashboard, name="accommodation_dashboard"),
    
    # Destination analytics
    #path("destinations/dashboard/", views.destination_dashboard, name="destination_dashboard"),
    #path("api/analytics/destination/kpis/", views.destination_kpis, name="destination_kpis"),
    path("api/analytics/destination/choropleth/", views.destination_country_counts, name="destination_country_counts"),
    path("api/analytics/destination/regions/", views.destination_region_counts, name="destination_region_counts"),
    path("api/analytics/destination/budget/", views.destination_budget_distribution, name="destination_budget_distribution"),
    path("api/analytics/destination/best-season/", views.destination_best_season, name="destination_best_season"),
    path("api/analytics/destination/languages/", views.destination_language_counts, name="destination_language_counts"),
    path("api/analytics/destination/foods-top10/", views.destination_food_top10, name="destination_food_top10"),
    # Tourist analytics
    path("tourists/dashboard/", views.tourist_dashboard, name="tourist_dashboard"),
    path("api/analytics/traveler-type-counts/", views.traveler_type_counts, name="traveler_type_counts"),
    path("api/analytics/traveler-age-distribution/", views.traveler_age_distribution, name="traveler_age_distribution"),
    path("api/analytics/accommodation-preferences/", views.accommodation_preferences_distribution, name="accommodation_preferences_distribution"),
    path("api/analytics/mode-of-travel/",views.mode_of_travel_distribution,name="mode_of_travel_distribution"),
    path("api/analytics/site-name/", views.site_name_distribution, name="site_name_distribution"),
    path("api/analytics/destination-preferences/", views.destination_preferences_distribution, name="destination_preferences_distribution"),
    path("api/analytics/tourist-summary/", views.tourist_summary, name="tourist_summary"),
    # Trực quan employee dashboard
    path("employees/dashboard/", views.employee_dashboard, name="employee_dashboard"),
    path("api/analytics/employee-age/", views.employee_age_distribution, name="employee_age_distribution"),
    path("api/analytics/employee-summary/", views.employee_consultation_summary, name="employee_summary"),
    path("api/analytics/employee-city/", views.employee_city_distribution, name="employee_city_distribution"),
    path("api/analytics/age_vs_consultation/", views.employee_age_vs_consultation, name="age_vs_consultation"),
    # Trực quan tourconsultation dashboard
    path("tourconsultation/dashboard/", views.tourconsultation_dashboard, name="tourconsultation_dashboard"),
    path("api/analytics/popular-destinations/", views.popular_destinations_summary, name="popular_destinations_summary"),
    path("api/analytics/consultation-status/",views.consultation_status_summary,name="consultation_status_summary"),
    path('api/analytics/consultation-trend-summary/', views.consultation_trend_summary, name='consultation_trend_summary'),
    path('api/analytics/cost-distribution-by-people/', views.cost_distribution_by_people, name='cost_distribution_by_people'),
    path('api/analytics/consultation-summary/', views.consultation_summary, name='consultation_summary'),


    # Dashboard pages
    # path("dashboard/accommodations/", views.accommodation_dashboard, name="accommodation_dashboard"),
    path("dashboard/destinations/", views.destination_dashboard, name="destination_dashboard"),

    #path("api/analytics/accommodation/kpis/", views.accommodation_kpis, name="accommodation_kpis"),
    path("api/analytics/accommodation/top10-scatter/", views.accommodation_top10_scatter, name="accommodation_top10_scatter"),
    path("api/analytics/accommodation/city-avgs/", views.accommodation_city_avgs, name="accommodation_city_avgs"),
    path("api/analytics/accommodation/city-sentiment/", views.accommodation_city_sentiment, name="accommodation_city_sentiment"),
    path("api/analytics/accommodation/country-negative/", views.accommodation_country_negative, name="accommodation_country_negative"),
    path("api/analytics/accommodation/kpis/", views.accommodation_kpis, name="accommodation_kpis"),
    path("api/analytics/destination/kpis/", views.destination_kpis, name="destination_kpis"),

    path("dashboard/", views.tableau_dashboard, name="tableau_dashboard"),

    # 🔹 Endpoint nội bộ cho Cloud Scheduler gọi để build lại exports
    path("internal/cron/build-exports/", views.cron_build_exports, name="cron_build_exports"),
]

