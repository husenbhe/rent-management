from django.contrib import admin
from .models import Item, Booking

@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'total_stock', 'available_stock', 'rent_price_per_day')

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'item', 'customer_name', 'start_date', 'end_date', 'quantity', 'status')
    list_filter = ('status', 'item__category')
    search_fields = ('customer_name',)
