from django.db import models
from .models import Booking
from datetime import date

def is_item_available(item, start_date, end_date, quantity):
    """
    Check if the requested quantity of an item is available 
    between start_date and end_date (inclusive).
    """
    # Count overlapping bookings (booked or ongoing)
    overlapping = Booking.objects.filter(
        item=item,
        status__in=['booked', 'ongoing'],
        start_date__lte=end_date,
        end_date__gte=start_date
    ).aggregate(total=models.Sum('quantity'))['total'] or 0

    # Available stock after considering overlapping bookings
    available = item.available_stock - overlapping
    return available >= quantity
