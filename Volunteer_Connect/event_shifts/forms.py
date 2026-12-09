from django import forms
from .models import Shift, Zone


class ShiftForm(forms.ModelForm):

    class Meta:
        model = Shift

        fields = [
            'zone',
            'title',
            'description',
            'date',
            'start_time',
            'end_time',
            'required_volunteers',
        ]

        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'start_time': forms.TimeInput(attrs={'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'type': 'time'}),
            'description': forms.Textarea(attrs={'rows': 4}),
        }


class ZoneForm(forms.ModelForm):

    class Meta:
        model = Zone
        fields = [
            'name',
            'description',
        ]

        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }