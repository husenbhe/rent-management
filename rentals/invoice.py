from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from io import BytesIO
from django.http import HttpResponse
from django.conf import settings

def generate_invoice_pdf(booking):
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    # Header
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, height - 50, "Bedding Rental Invoice")

    c.setFont("Helvetica", 10)
    c.drawString(50, height - 80, f"Invoice for Booking ID: {booking.id}")
    c.drawString(50, height - 95, f"Customer: {booking.customer_name}")
    c.drawString(50, height - 110, f"Item: {booking.item.name}")
    c.drawString(50, height - 125, f"Quantity: {booking.quantity}")
    c.drawString(50, height - 140, f"Period: {booking.start_date} to {booking.end_date}")
    c.drawString(50, height - 155, f"Rental days: {booking.rental_days()}")

    # Price details
    c.drawString(50, height - 185, f"Price per day: {booking.item.rent_price_per_day}")
    total = booking.total_price()
    c.drawString(50, height - 200, f"Total: {total}")

    # Footer
    c.setFont("Helvetica-Oblique", 9)
    c.drawString(50, 50, "Thank you for renting. Please return items on time.")

    c.showPage()
    c.save()

    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="invoice_booking_{booking.id}.pdf"'
    return response
