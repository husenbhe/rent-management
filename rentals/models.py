from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from decimal import Decimal

User = get_user_model()

CATEGORY_CHOICES = [
    ('mattress', 'Mattress'),
    ('pillow', 'Pillow'),
    ('blanket', 'Blanket'),
    ('fan', 'Fan/Cooler'),
]


class Item(models.Model):
    CATEGORY_CHOICES = [
        ('pillow', 'Pillow'),
        ('mattress', 'Mattress'),
        ('blanket', 'Blanket'),
    ]
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    total_stock = models.PositiveIntegerField(default=0)
    available_stock = models.PositiveIntegerField(default=0)
    rent_price_per_day = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='items/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Booking(models.Model):
    STATUS_CHOICES = [
        ('booked', 'Booked'),
        ('ongoing', 'Ongoing'),
        ('returned', 'Returned'),
        ('cancelled', 'Cancelled'),
    ]
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='bookings')
    customer_name = models.CharField(max_length=200)
    start_date = models.DateField()
    end_date = models.DateField()
    quantity = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='booked')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)

    def rental_days(self):
        return (self.end_date - self.start_date).days + 1

    def total_price(self):
        return self.item.rent_price_per_day * Decimal(self.quantity) * Decimal(self.rental_days())

    def __str__(self):
        return f"Booking #{self.id} - {self.item.name} x{self.quantity} ({self.start_date} to {self.end_date})"
