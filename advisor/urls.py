from django.urls import path
from . import views

urlpatterns = [
    # Landing page (home)
    path('', views.LandingView.as_view(), name='landing'),
    
    # Dashboard
    path('dashboard/', views.DashboardView.as_view(), name='dashboard'),
    
    # Locations
    path('locations/', views.LocationListView.as_view(), name='location-list'),
    path('locations/add/', views.LocationCreateView.as_view(), name='location-create'),
    path('locations/<int:pk>/', views.LocationDetailView.as_view(), name='location-detail'),
    
    # Farming Plans
    path('farms/', views.FarmingPlanListView.as_view(), name='farming-plan-list'),
    path('farms/add/', views.FarmingPlanCreateView.as_view(), name='farming-plan-create'),
    path('farms/<int:pk>/', views.FarmingPlanDetailView.as_view(), name='farming-plan-detail'),
    
    # Crops
    path('crops/', views.CropListView.as_view(), name='crop-list'),
    path('crops/<int:pk>/', views.CropDetailView.as_view(), name='crop-detail'),
    
    # Weather
    path('locations/<int:location_id>/weather/add/', views.WeatherDataCreateView.as_view(), name='weather-add'),
    
    # Advisories
    path('advisories/', views.AdvisoryListView.as_view(), name='advisory-list'),
    
    # Disease Detection
    path('diseases/', views.DiseaseDetectionListView.as_view(), name='disease-list'),
    
    # Reports
    path('reports/', views.ReportView.as_view(), name='report'),
]
