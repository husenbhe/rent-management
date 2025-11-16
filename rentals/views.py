from datetime import timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.urls import reverse
from django.http import HttpResponse, JsonResponse
from .models import Item, Booking
from .forms import ItemForm, BookingForm
from .utils import is_item_available
from django.views.decorators.http import require_GET
from django.db import transaction
from .invoice import generate_invoice_pdf  # we'll create this
from django.contrib import messages
from django.db.models import Sum
def staff_required(view_func):
    return user_passes_test(lambda u: u.is_staff)(view_func)

@login_required
@staff_required
def dashboard(request):
    items = Item.objects.all()
    bookings = Booking.objects.order_by('-created_at')[:10]
    context = {'items': items, 'bookings': bookings}
    return render(request, 'rentals/dashboard.html', context)

def update_available_stock(item):
    booked_qty = Booking.objects.filter(
        item=item,
        status__in=['booked', 'ongoing']
    ).aggregate(total=Sum('quantity'))['total'] or 0
    item.available_stock = item.total_stock - booked_qty
    item.save()

@login_required
@staff_required
def item_list(request):
    category = request.GET.get('category')
    items = Item.objects.all()
    if category:
        items = items.filter(category=category)
    categories = Item.CATEGORY_CHOICES
    low_stock_items = items.filter(available_stock__lte=3)
    return render(request, 'rentals/item_list.html', {
        'items': items,
        'low_stock_items': low_stock_items,
        'categories': categories,
        'selected_category': category
        })


@login_required
@staff_required
def item_create(request):
    if request.method == 'POST':
        form = ItemForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('item_list')
    else:
        form = ItemForm()
    return render(request, 'rentals/item_form.html', {'form': form})
# --- Item Views ---

def item_create(request):
    form = ItemForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Item added successfully!")
        return redirect('item_list')
    return render(request, 'rentals/item_form.html', {'form': form})

def item_edit(request, pk):
    item = get_object_or_404(Item, pk=pk)
    form = ItemForm(request.POST or None, request.FILES or None, instance=item)
    if form.is_valid():
        form.save()
        messages.success(request, "Item updated successfully!")
        return redirect('item_list')
    return render(request, 'rentals/item_form.html', {'form': form})

def item_delete(request, pk):
    item = get_object_or_404(Item, pk=pk)
    if request.method == "POST":
        item.delete()
        messages.success(request, "Item deleted successfully!")
        return redirect('item_list')
    return render(request, 'rentals/item_confirm_delete.html', {'item': item})

@login_required
@staff_required
def booking_create(request):
    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            if not is_item_available(booking.item, booking.start_date, booking.end_date, booking.quantity):
                form.add_error(None, "Item not available for the selected dates/quantity.")
            else:
                booking.created_by = request.user
                with transaction.atomic():
                    booking.save()
                return redirect('booking_list')
    else:
        form = BookingForm()
    return render(request, 'rentals/booking_form.html', {'form': form})

@login_required
@staff_required
def booking_list(request):
    bookings = Booking.objects.order_by('-created_at')
    return render(request, 'rentals/booking_list.html', {'bookings': bookings})

@login_required
@staff_required
def booking_detail(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    return render(request, 'rentals/booking_detail.html', {'booking': booking})

# --- Booking Views ---
def booking_list(request):
    bookings = Booking.objects.all()
    return render(request, 'rentals/booking_list.html', {'bookings': bookings})

def booking_create(request):
    form = BookingForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Booking created successfully!")
        return redirect('booking_list')
    return render(request, 'rentals/booking_form.html', {'form': form})

def booking_edit(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    form = BookingForm(request.POST or None, instance=booking)
    if form.is_valid():
        form.save()
        messages.success(request, "Booking updated successfully!")
        return redirect('booking_list')
    return render(request, 'rentals/booking_form.html', {'form': form})

def booking_delete(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    if request.method == "POST":
        booking.delete()
        messages.success(request, "Booking deleted successfully!")
        return redirect('booking_list')
    return render(request, 'rentals/booking_confirm_delete.html', {'booking': booking})

@login_required
@staff_required
def generate_invoice(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    # returns HttpResponse with PDF
    return generate_invoice_pdf(booking)

# Calendar events endpoint
@login_required
@staff_required
@require_GET
def calendar_events(request):
    qs = Booking.objects.filter(status__in=['booked','ongoing'])
    events = []
    for b in qs:
        events.append({
            'id': b.id,
            'title': f"{b.item.name} x{b.quantity}",
            'start': b.start_date.isoformat(),
            'end': (b.end_date + timedelta(days=1)).isoformat(),  # FullCalendar end is exclusive
            'color': '#7F0951'  # shadow color from palette; could vary by category
        })
    return JsonResponse(events, safe=False)

