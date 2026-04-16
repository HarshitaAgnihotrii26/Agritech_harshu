from django.core.management.base import BaseCommand
from advisor.models import FarmingPlan, Location, Crop
from datetime import date, timedelta


class Command(BaseCommand):
    help = 'Load showcase farming plan examples into database'

    def handle(self, *args, **options):
        # Get existing locations and crops
        try:
            delhi = Location.objects.get(location_name='New Delhi')
            mumbai = Location.objects.get(location_name='Mumbai')
            chennai = Location.objects.get(location_name='Chennai')
            kolkata = Location.objects.get(location_name='Kolkata')
            bangalore = Location.objects.get(location_name='Bangalore')
        except Location.DoesNotExist:
            self.stdout.write(
                self.style.ERROR('Locations not found. Please run load_locations command first.')
            )
            return

        try:
            rice = Crop.objects.get(name='rice')
            wheat = Crop.objects.get(name='wheat')
            corn = Crop.objects.get(name='corn')
            cotton = Crop.objects.get(name='cotton')
            sugarcane = Crop.objects.get(name='sugarcane')
            tomato = Crop.objects.get(name='tomato')
        except Crop.DoesNotExist:
            self.stdout.write(
                self.style.ERROR('Crops not found. Please run load_crops command first.')
            )
            return

        farming_plans_data = [
            {
                'location': delhi,
                'crop': rice,
                'area_in_hectares': 2.5,
                'soil_type': 'Alluvial Soil',
                'soil_fertility': 'high',
                'planting_date': date(2026, 6, 15),
                'expected_harvest_date': date(2026, 11, 15),
                'status': 'active',
                'irrigation_available': True,
                'fertilizer_used': 'NPK 20-20-20, Urea',
                'notes': 'Premium basmati rice cultivation with drip irrigation system. Expected yield: 6-7 tons/hectare. Regular pest monitoring scheduled.',
            },
            {
                'location': mumbai,
                'crop': tomato,
                'area_in_hectares': 1.2,
                'soil_type': 'Lateritic Soil',
                'soil_fertility': 'medium',
                'planting_date': date(2026, 10, 1),
                'expected_harvest_date': date(2027, 1, 15),
                'status': 'active',
                'irrigation_available': True,
                'fertilizer_used': 'Organic compost, Potassium nitrate',
                'notes': 'Hybrid tomato variety for urban farming. Greenhouse setup with climate control. Target market: Local supermarkets.',
            },
            {
                'location': chennai,
                'crop': sugarcane,
                'area_in_hectares': 5.0,
                'soil_type': 'Black Cotton Soil',
                'soil_fertility': 'high',
                'planting_date': date(2026, 1, 15),
                'expected_harvest_date': date(2027, 1, 15),
                'status': 'active',
                'irrigation_available': True,
                'fertilizer_used': 'SSP, MOP, Urea',
                'notes': 'Commercial sugarcane farming for jaggery production. Irrigation through canal system. Partnership with local sugar mill.',
            },
            {
                'location': kolkata,
                'crop': wheat,
                'area_in_hectares': 3.8,
                'soil_type': 'Alluvial Soil',
                'soil_fertility': 'medium',
                'planting_date': date(2026, 11, 20),
                'expected_harvest_date': date(2027, 3, 20),
                'status': 'planning',
                'irrigation_available': True,
                'fertilizer_used': 'DAP, Urea, Zinc sulfate',
                'notes': 'Rabi season wheat cultivation. Soil testing shows zinc deficiency - corrective measures applied. Expected yield: 4-5 tons/hectare.',
            },
            {
                'location': bangalore,
                'crop': corn,
                'area_in_hectares': 2.0,
                'soil_type': 'Red Sandy Loam',
                'soil_fertility': 'low',
                'planting_date': date(2026, 5, 1),
                'expected_harvest_date': date(2026, 8, 15),
                'status': 'completed',
                'irrigation_available': False,
                'fertilizer_used': 'Vermicompost, Bio-fertilizers',
                'notes': 'Organic corn cultivation for local market. Rain-fed farming with soil amendment program. Achieved 3.2 tons/hectare yield.',
            },
            {
                'location': delhi,
                'crop': cotton,
                'area_in_hectares': 4.5,
                'soil_type': 'Sandy Loam',
                'soil_fertility': 'medium',
                'planting_date': date(2026, 4, 15),
                'expected_harvest_date': date(2026, 10, 15),
                'status': 'active',
                'irrigation_available': True,
                'fertilizer_used': 'NPK 10-26-26, Urea, Potash',
                'notes': 'Bt cotton variety with integrated pest management. Drip irrigation system installed. Export quality production target.',
            },
            {
                'location': mumbai,
                'crop': rice,
                'area_in_hectares': 1.8,
                'soil_type': 'Clay Loam',
                'soil_fertility': 'high',
                'planting_date': date(2026, 7, 1),
                'expected_harvest_date': date(2026, 12, 1),
                'status': 'active',
                'irrigation_available': True,
                'fertilizer_used': 'Green manure, NPK 15-15-15',
                'notes': 'Traditional rice variety for niche market. Water management through SRI method. Organic certification in progress.',
            },
            {
                'location': chennai,
                'crop': tomato,
                'area_in_hectares': 0.8,
                'soil_type': 'Red Soil',
                'soil_fertility': 'low',
                'planting_date': date(2026, 8, 15),
                'expected_harvest_date': date(2026, 11, 30),
                'status': 'planning',
                'irrigation_available': True,
                'fertilizer_used': 'Organic manure, Micronutrients',
                'notes': 'Off-season tomato cultivation in polyhouse. Soil pH correction with lime application. Hydroponic backup system available.',
            },
        ]

        created_count = 0
        for plan_data in farming_plans_data:
            plan, created = FarmingPlan.objects.get_or_create(
                location=plan_data['location'],
                crop=plan_data['crop'],
                planting_date=plan_data['planting_date'],
                defaults=plan_data
            )
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'Created farming plan: {plan.crop.get_name_display()} at {plan.location.location_name}')
                )
            else:
                self.stdout.write(
                    f'Farming plan already exists: {plan.crop.get_name_display()} at {plan.location.location_name}'
                )

        self.stdout.write(
            self.style.SUCCESS(f'Successfully processed {len(farming_plans_data)} farming plans. Created {created_count} new plans.')
        )