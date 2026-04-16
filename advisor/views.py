from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.views.generic import ListView, DetailView, CreateView, UpdateView
from django.urls import reverse_lazy
from django.contrib import messages
from django.db.models import Q, Avg
from datetime import datetime, timedelta
import requests

from .models import (
    Crop, Location, FarmingPlan, WeatherData, 
    YieldPrediction, CropAdvisory, DiseaseDetection, WeatherAlert
)
from .forms import LocationForm, FarmingPlanForm, WeatherDataForm, CropAdvisoryForm
from .ml_models.yield_predictor import YieldPredictor
from .ml_models.advisory_engine import AdvisoryEngine
from .ml_models.disease_detector import DiseaseDetector


class LandingView(View):
    """Landing page with app overview"""
    template_name = 'advisor/landing.html'
    
    def get(self, request):
        context = {
            'total_crops': Crop.objects.count(),
            'total_plans': FarmingPlan.objects.count(),
            'total_locations': Location.objects.count(),
            'critical_advisories': CropAdvisory.objects.filter(priority='urgent').count(),
        }
        return render(request, self.template_name, context)


class DashboardView(View):
    """Dashboard home page"""
    template_name = 'advisor/dashboard.html'
    
    def get(self, request):
        context = {
            'total_plans': FarmingPlan.objects.count(),
            'active_plans': FarmingPlan.objects.filter(status='active').count(),
            'total_locations': Location.objects.count(),
            'critical_advisories': CropAdvisory.objects.filter(priority='urgent').count(),
            'weather_alerts': WeatherAlert.objects.filter(is_active=True)[:5],  # Show latest 5 active alerts
        }
        return render(request, self.template_name, context)


class LocationListView(ListView):
    """List all locations"""
    model = Location
    template_name = 'advisor/location_list.html'
    context_object_name = 'locations'
    paginate_by = 10


class LocationCreateView(CreateView):
    """Create a new location"""
    model = Location
    form_class = LocationForm
    template_name = 'advisor/location_form.html'
    success_url = reverse_lazy('location-list')
    
    def form_valid(self, form):
        messages.success(self.request, 'Location added successfully!')
        return super().form_valid(form)


class LocationDetailView(DetailView):
    """View location details"""
    model = Location
    template_name = 'advisor/location_detail.html'
    context_object_name = 'location'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        location = self.get_object()
        context['plans'] = FarmingPlan.objects.filter(location=location)
        context['weather_data'] = WeatherData.objects.filter(location=location).order_by('-recorded_at')[:10]
        context['recent_advisories'] = CropAdvisory.objects.filter(
            farming_plan__location=location
        ).order_by('-created_at')[:5]
        return context


class FarmingPlanListView(ListView):
    """List all farming plans"""
    model = FarmingPlan
    template_name = 'advisor/farming_plan_list.html'
    context_object_name = 'plans'
    paginate_by = 10
    
    def get_queryset(self):
        queryset = FarmingPlan.objects.all()
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(status=status)
        return queryset


class FarmingPlanCreateView(CreateView):
    """Create a new farming plan"""
    model = FarmingPlan
    form_class = FarmingPlanForm
    template_name = 'advisor/farming_plan_form.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['locations'] = Location.objects.all()
        return context
    
    def post(self, request, *args, **kwargs):
        location_id = request.POST.get('location')
        location = get_object_or_404(Location, pk=location_id)
        form = self.get_form()
        
        if form.is_valid():
            plan = form.save(commit=False)
            plan.location = location
            plan.save()
            
            # Generate initial prediction and advisories
            self._generate_predictions_and_advisories(plan)
            
            messages.success(request, f'Farming plan for {plan.crop.get_name_display()} created successfully!')
            return redirect('farming-plan-detail', pk=plan.pk)
        
        return self.form_invalid(form)
    
    def _generate_predictions_and_advisories(self, plan):
        """Generate yield predictions and advisories for new plan"""
        try:
            # Generate yield prediction
            predictor = YieldPredictor()
            prediction = predictor.predict_yield(plan)
            
            # Generate advisories
            engine = AdvisoryEngine()
            advisories = engine.generate_advisories(plan)
        except Exception as e:
            messages.warning(self.request, f'Could not generate initial predictions: {str(e)}')


class FarmingPlanDetailView(DetailView):
    """View farming plan details"""
    model = FarmingPlan
    template_name = 'advisor/farming_plan_detail.html'
    context_object_name = 'plan'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        plan = self.get_object()
        context['yield_prediction'] = YieldPrediction.objects.filter(farming_plan=plan).first()
        context['advisories'] = CropAdvisory.objects.filter(farming_plan=plan).order_by('-priority')
        context['disease_detections'] = DiseaseDetection.objects.filter(farming_plan=plan, is_active=True)
        context['weather_data'] = WeatherData.objects.filter(location=plan.location).order_by('-recorded_at')[:5]
        return context


class CropListView(ListView):
    """List all crops"""
    model = Crop
    template_name = 'advisor/crop_list.html'
    context_object_name = 'crops'


class CropDetailView(DetailView):
    """View crop details and recommendations"""
    model = Crop
    template_name = 'advisor/crop_detail.html'
    context_object_name = 'crop'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        crop = self.get_object()
        context['plans'] = FarmingPlan.objects.filter(crop=crop).count()
        context['avg_yield'] = YieldPrediction.objects.filter(
            farming_plan__crop=crop
        ).aggregate(Avg('predicted_yield'))['predicted_yield__avg']
        return context


class WeatherDataCreateView(CreateView):
    """Add weather data for a location"""
    model = WeatherData
    form_class = WeatherDataForm
    template_name = 'advisor/weather_form.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        location_id = self.kwargs.get('location_id')
        context['location'] = get_object_or_404(Location, pk=location_id)
        return context
    
    def post(self, request, *args, **kwargs):
        location_id = kwargs.get('location_id')
        location = get_object_or_404(Location, pk=location_id)
        form = self.get_form()
        
        if form.is_valid():
            weather = form.save(commit=False)
            weather.location = location
            weather.save()
            
            # Trigger advisory updates based on weather
            self._update_advisories_based_on_weather(location)
            
            messages.success(request, 'Weather data recorded successfully!')
            return redirect('location-detail', pk=location.pk)
        
        return self.form_invalid(form)
    
    def _update_advisories_based_on_weather(self, location):
        """Update advisories based on new weather data"""
        try:
            plans = FarmingPlan.objects.filter(location=location, status='active')
            engine = AdvisoryEngine()
            for plan in plans:
                advisories = engine.generate_advisories(plan)
        except Exception as e:
            print(f"Error updating advisories: {str(e)}")


class AdvisoryListView(ListView):
    """List all advisories"""
    model = CropAdvisory
    template_name = 'advisor/advisory_list.html'
    context_object_name = 'advisories'
    paginate_by = 15
    
    def get_queryset(self):
        queryset = CropAdvisory.objects.all().order_by('-priority', '-created_at')
        advisory_type = self.request.GET.get('type')
        priority = self.request.GET.get('priority')
        
        if advisory_type:
            queryset = queryset.filter(advisory_type=advisory_type)
        if priority:
            queryset = queryset.filter(priority=priority)
        
        return queryset


class DiseaseDetectionListView(ListView):
    """List diseases and pests"""
    model = DiseaseDetection
    template_name = 'advisor/disease_list.html'
    context_object_name = 'diseases'
    paginate_by = 10
    
    def get_queryset(self):
        return DiseaseDetection.objects.filter(is_active=True).order_by('-detected_date')


class ReportView(View):
    """Generate reports and analytics"""
    template_name = 'advisor/report.html'
    
    def get(self, request):
        context = {
            'total_plans': FarmingPlan.objects.count(),
            'completed_plans': FarmingPlan.objects.filter(status='completed').count(),
            'active_plans': FarmingPlan.objects.filter(status='active').count(),
            'crops': Crop.objects.all(),
            'avg_yield': YieldPrediction.objects.aggregate(Avg('predicted_yield'))['predicted_yield__avg'],
            'critical_issues': CropAdvisory.objects.filter(priority='urgent').count(),
        }
        return render(request, self.template_name, context)
