
from django import forms
from .models import Event


class EventForm(forms.ModelForm):

    class Meta:
        model = Event

        fields = [
            'title',
            'description',
            'image',
            'location',
            'event_date',
            'start_time',
            'end_time',
            'capacity',
            'status',
        ]

        widgets = {
            'event_date': forms.DateInput(
                attrs={'type': 'date'}
            ),
            'start_time': forms.TimeInput(
                attrs={'type': 'time'}
            ),
            'end_time': forms.TimeInput(
                attrs={'type': 'time'}
            ),
            'description': forms.Textarea(
                attrs={'rows': 4}
            ),
        }
