from django.contrib import admin
from .models import (
    Crop, Location, WeatherData, FarmingPlan,
    YieldPrediction, CropAdvisory, DiseaseDetection, SystemLog
)


@admin.register(Crop)
class CropAdmin(admin.ModelAdmin):
    list_display = ['name', 'growing_period', 'ideal_temp_min', 'ideal_temp_max']
    search_fields = ['name']
    fieldsets = (
        ('Basic Info', {'fields': ('name', 'description')}),
        ('Temperature Requirements', {'fields': ('ideal_temp_min', 'ideal_temp_max')}),
        ('Humidity Requirements', {'fields': ('ideal_humidity_min', 'ideal_humidity_max')}),
        ('Rainfall Requirements', {'fields': ('min_rainfall', 'max_rainfall')}),
        ('Growing Parameters', {'fields': ('growing_period', 'soil_ph_min', 'soil_ph_max')}),
        ('Nutrient Requirements', {'fields': ('nitrogen_requirement', 'phosphorus_requirement', 'potassium_requirement')}),
    )


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ['location_name', 'district', 'state', 'latitude', 'longitude']
    search_fields = ['location_name', 'district', 'state']
    list_filter = ['state', 'district']


@admin.register(WeatherData)
class WeatherDataAdmin(admin.ModelAdmin):
    list_display = ['location', 'temperature', 'humidity', 'rainfall', 'recorded_at']
    list_filter = ['recorded_at', 'location']
    search_fields = ['location__location_name']
    readonly_fields = ['recorded_at']
    date_hierarchy = 'recorded_at'


@admin.register(FarmingPlan)
class FarmingPlanAdmin(admin.ModelAdmin):
    list_display = ['crop', 'location', 'planting_date', 'expected_harvest_date', 'status']
    list_filter = ['status', 'crop', 'planting_date']
    search_fields = ['crop__name', 'location__location_name']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Location & Crop', {'fields': ('location', 'crop')}),
        ('Area & Soil', {'fields': ('area_in_hectares', 'soil_type', 'soil_fertility')}),
        ('Dates', {'fields': ('planting_date', 'expected_harvest_date')}),
        ('Management', {'fields': ('irrigation_available', 'fertilizer_used', 'status')}),
        ('Notes', {'fields': ('notes',)}),
        ('Metadata', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )


@admin.register(YieldPrediction)
class YieldPredictionAdmin(admin.ModelAdmin):
    list_display = ['farming_plan', 'predicted_yield', 'confidence_score', 'predicted_at']
    list_filter = ['predicted_at']
    search_fields = ['farming_plan__crop__name']
    readonly_fields = ['predicted_at']


@admin.register(CropAdvisory)
class CropAdvisoryAdmin(admin.ModelAdmin):
    list_display = ['title', 'advisory_type', 'priority', 'farming_plan', 'created_at']
    list_filter = ['priority', 'advisory_type', 'created_at', 'action_required']
    search_fields = ['title', 'description', 'farming_plan__crop__name']
    readonly_fields = ['created_at']
    fieldsets = (
        ('Advisory Details', {'fields': ('title', 'description', 'advisory_type')}),
        ('Recommendation', {'fields': ('recommendation',)}),
        ('Priority & Action', {'fields': ('priority', 'action_required')}),
        ('Timing', {'fields': ('created_at', 'expires_at')}),
    )


@admin.register(DiseaseDetection)
class DiseaseDetectionAdmin(admin.ModelAdmin):
    list_display = ['disease_name', 'farming_plan', 'severity', 'is_active', 'detected_date']
    list_filter = ['severity', 'is_active', 'detected_date']
    search_fields = ['disease_name', 'farming_plan__crop__name']
    readonly_fields = ['detected_date']
    actions = ['mark_resolved']
    
    def mark_resolved(self, request, queryset):
        queryset.update(is_active=False)
    mark_resolved.short_description = "Mark selected diseases as resolved"


@admin.register(SystemLog)
class SystemLogAdmin(admin.ModelAdmin):
    list_display = ['action', 'timestamp']
    list_filter = ['timestamp']
    search_fields = ['action', 'description']
    readonly_fields = ['timestamp']
    date_hierarchy = 'timestamp'
