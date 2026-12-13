from django import forms
from django.utils import timezone
from .models import Booking


class OrderDetails(forms.Form):
    name = forms.CharField(max_length=100, required=False, label="Name")
    phone = forms.CharField(max_length=35, required=False, label="Phone")
    notes = forms.CharField(max_length=250, required=False, label="Order notes")


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ("name", "phone", "guests", "starts")
        labels = {"starts": "Arrival time"}
        widgets = {"starts": forms.DateTimeInput(attrs={"type": "datetime-local"})}

    def clean_starts(self):
        starts = self.cleaned_data["starts"]
        if starts <= timezone.now():
            raise forms.ValidationError("Choose an arrival time in the future.")
        return starts


class StockForm(forms.Form):
    delta = forms.DecimalField(label="Quantity change", max_digits=12, decimal_places=3)
    reason = forms.CharField(max_length=100)

    def clean_delta(self):
        delta = self.cleaned_data["delta"]
        if not delta:
            raise forms.ValidationError("Enter a nonzero quantity.")
        return delta

