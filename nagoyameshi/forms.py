from django import forms
from django_flatpickr.widgets import DatePickerInput

class DatePickForm(forms.Form):
  date = forms.DateField(widget=DatePickerInput())