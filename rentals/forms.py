from django import forms
from .models import Item, Booking
from django.forms import DateInput

class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = '__all__'

class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['item', 'customer_name', 'start_date', 'end_date', 'quantity', 'notes']
        widgets = {'start_date': DateInput(attrs={'type':'date'}), 'end_date': DateInput(attrs={'type':'date'})}
