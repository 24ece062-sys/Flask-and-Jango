
from django.contrib import admin
from .models import Shift, ZoneLeadAssignment, ShiftRequest


@admin.register(Shift)
class ShiftAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'event',
        'zone',
        'date',
        'start_time',
        'end_time',
        'required_volunteers',
    )

    list_filter = ('date', 'event', 'zone')
    search_fields = ('title', 'event__title', 'zone__name')


@admin.register(ZoneLeadAssignment)
class ZoneLeadAssignmentAdmin(admin.ModelAdmin):
    list_display = (
        'zone_lead',
        'get_event',
        'get_zone',
        'shift',
        'get_shift_time',
        'assigned_at',
    )

    list_filter = ('shift__event', 'shift__zone')
    search_fields = (
        'zone_lead__username',
        'shift__title',
        'shift__event__title',
        'shift__zone__name',
    )

    @admin.display(description='Event')
    def get_event(self, obj):
        return obj.shift.event.title

    @admin.display(description='Zone')
    def get_zone(self, obj):
        return obj.shift.zone.name if obj.shift.zone else '-'

    @admin.display(description='Shift Time')
    def get_shift_time(self, obj):
        return (
            f"{obj.shift.start_time.strftime('%I:%M %p')} - "
            f"{obj.shift.end_time.strftime('%I:%M %p')}"
        )
@admin.register(ShiftRequest)
class ShiftRequestAdmin(admin.ModelAdmin):
    list_display = (
        'volunteer',
        'shift',
        'status',
        'requested_at',
    )

    list_filter = ('status', 'shift__event', 'shift__zone')

    search_fields = (
        'volunteer__username',
        'shift__title',
        'shift__event__title',
    )