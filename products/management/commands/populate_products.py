from django.core.management.base import BaseCommand
from products.models import Product, Category

class Command(BaseCommand):
    help = 'Populates the database with PC accessories'

    def handle(self, *args, **kwargs):
        category, created = Category.objects.get_or_create(name="PC Accessories", slug="pc-accessories")
        if created:
            self.stdout.write(self.style.SUCCESS('Created category "PC Accessories"'))

        products = [
            {
                "title": "Mechanical Keyboard",
                "description": "RGB backlit mechanical keyboard with blue switches for tactile feedback. Durable aluminum frame and customizable lighting effects.",
                "price": 129.99,
                "stock": 50
            },
            {
                "title": "Pro Gaming Mouse",
                "description": "High-precision 16000 DPI sensor with programmable buttons. Ergonomic design for long gaming sessions.",
                "price": 59.99,
                "stock": 100
            },
            {
                "title": "4K Ultra Monitor",
                "description": "27-inch IPS display with 144Hz refresh rate and HDR support. Perfect for gaming and content creation.",
                "price": 399.99,
                "stock": 20
            },
            {
                "title": "Gaming Headset",
                "description": "7.1 surround sound with noise-cancelling microphone. Memory foam ear cushions for ultimate comfort.",
                "price": 89.99,
                "stock": 75
            }
        ]

        for p_data in products:
            product, created = Product.objects.get_or_create(
                title=p_data["title"],
                defaults={
                    "category": category,
                    "description": p_data["description"],
                    "price": p_data["price"],
                    "stock": p_data["stock"]
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created product "{product.title}"'))
            else:
                self.stdout.write(self.style.WARNING(f'Product "{product.title}" already exists'))

        self.stdout.write(self.style.SUCCESS('Successfully populated database with PC accessories'))
