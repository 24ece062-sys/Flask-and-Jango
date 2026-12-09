
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from events.models import Event
from .models import Shift, ShiftRequest, Zone, Attendance
from django.utils import timezone
from .forms import ShiftForm


@login_required
def shift_list(request):

    if request.user.role == 'ADMIN':
        shifts = Shift.objects.select_related(
            'event', 'event__organizer', 'zone'
        ).all()

    elif request.user.role == 'ORGANIZER':
        shifts = Shift.objects.select_related(
            'event', 'zone'
        ).filter(
            event__organizer=request.user
        )

    else:
        return redirect('login')

    total_required = sum(
        shift.required_volunteers for shift in shifts
    )

    total_assigned = sum(
        shift.assigned_volunteers.count() for shift in shifts
    )

    total_events = shifts.values(
        'zone__event_id'
    ).distinct().count()

    return render(request, 'event_shifts/shift_list.html', {
        'shifts': shifts,
        'total_required': total_required,
        'total_assigned': total_assigned,
        'total_events': total_events,
    })


@login_required
def add_shift(request):

    if request.user.role != 'ORGANIZER':
        return redirect('login')

    if request.method == 'POST':
        form = ShiftForm(request.POST)

        form.fields['zone'].queryset = Zone.objects.filter(
            event__organizer=request.user
        )

        if form.is_valid():
            shift = form.save(commit=False)

            shift.event = shift.zone.event
            shift.save()

            messages.success(request, 'Shift created successfully!')
            return redirect('shift_list')

    else:
        form = ShiftForm()

        form.fields['zone'].queryset = Zone.objects.filter(
            event__organizer=request.user
        )

    return render(request, 'event_shifts/shift_form.html', {
        'form': form,
        'page_title': 'Add New Shift',
    })


@login_required
def add_shift_to_zone(request, zone_id):

    if request.user.role != 'ORGANIZER':
        return redirect('login')

    zone = get_object_or_404(
        Zone,
        id=zone_id,
        event__organizer=request.user
    )

    if request.method == 'POST':
        form = ShiftForm(request.POST)

        form.fields['zone'].queryset = Zone.objects.filter(
            id=zone.id
        )

        if form.is_valid():
            shift = form.save(commit=False)

            shift.zone = zone
            shift.event = zone.event
            shift.save()

            messages.success(request, 'Shift created successfully!')

            return redirect(
                'zones_by_event',
                event_id=zone.event.id
            )

    else:
        form = ShiftForm(initial={'zone': zone})

        form.fields['zone'].queryset = Zone.objects.filter(
            id=zone.id
        )

    return render(request, 'event_shifts/shift_form.html', {
        'form': form,
        'page_title': 'Add Shift to ' + zone.name,
        'selected_zone': zone,
    })


@login_required
def edit_shift(request, shift_id):

    shift = get_object_or_404(
        Shift.objects.select_related('zone', 'zone__event'),
        id=shift_id
    )

    if (
        request.user.role != 'ORGANIZER'
        or shift.zone is None
        or shift.zone.event.organizer != request.user
    ):
        return redirect('login')

    if request.method == 'POST':
        form = ShiftForm(request.POST, instance=shift)

        form.fields['zone'].queryset = Zone.objects.filter(
            event__organizer=request.user
        )

        if form.is_valid():
            updated_shift = form.save(commit=False)
            updated_shift.event = updated_shift.zone.event
            updated_shift.save()

            messages.success(request, 'Shift updated successfully!')
            return redirect('shift_list')

    else:
        form = ShiftForm(instance=shift)

        form.fields['zone'].queryset = Zone.objects.filter(
            event__organizer=request.user
        )

    return render(request, 'event_shifts/shift_form.html', {
        'form': form,
        'page_title': 'Edit Shift',
    })


@login_required
def delete_shift(request, shift_id):

    shift = get_object_or_404(
        Shift.objects.select_related('zone', 'zone__event'),
        id=shift_id
    )

    if (
        request.user.role != 'ORGANIZER'
        or shift.zone is None
        or shift.zone.event.organizer != request.user
    ):
        return redirect('login')

    if request.method == 'POST':
        event_id = shift.zone.event.id
        shift.delete()

        messages.success(request, 'Shift deleted successfully!')

        return redirect('zones_by_event', event_id=event_id)

    return redirect('shift_list')


@login_required
def available_shifts(request):

    if request.user.role != 'VOLUNTEER':
        return redirect('login')

    shifts = Shift.objects.select_related(
        'zone', 'zone__event'
    ).filter(
        zone__event__status='PUBLISHED',
        date__gte=timezone.localdate()
    ).order_by('date', 'start_time')

    available_shifts_list = []

    for shift in shifts:

        assigned_count = shift.assigned_volunteers.count()

        if assigned_count < shift.required_volunteers:
            available_shifts_list.append({
                'shift': shift,
                'assigned_count': assigned_count,
                'remaining_slots': (
                    shift.required_volunteers - assigned_count
                ),
                'my_request': ShiftRequest.objects.filter(
                    shift=shift,
                    volunteer=request.user
                ).first()
            })

    return render(request, 'event_shifts/available_shifts.html', {
        'available_shifts': available_shifts_list,
    })


@login_required
def request_shift(request, shift_id):

    if request.user.role != 'VOLUNTEER':
        return redirect('login')

    if request.user.volunteer_status != 'APPROVED':
        messages.warning(
            request,
            'Your volunteer account must be approved before requesting shifts.'
        )
        return redirect('available_shifts')

    if request.method != 'POST':
        return redirect('available_shifts')

    shift = get_object_or_404(
        Shift.objects.select_related('zone', 'zone__event'),
        id=shift_id
    )

    if shift.zone is None or shift.zone.event.status != 'PUBLISHED':
        messages.error(
            request,
            'This event is not available for registration.'
        )
        return redirect('available_shifts')

    if shift.date < timezone.localdate():
        messages.error(request, 'This shift has already passed.')
        return redirect('available_shifts')

    if shift.assigned_volunteers.count() >= shift.required_volunteers:
        messages.error(request, 'Sorry, this shift is already full.')
        return redirect('available_shifts')

    existing_request = ShiftRequest.objects.filter(
        shift=shift,
        volunteer=request.user
    ).first()

    if existing_request:
        messages.warning(
            request,
            'You have already requested this shift.'
        )
        return redirect('available_shifts')

    ShiftRequest.objects.create(
        shift=shift,
        volunteer=request.user
    )

    messages.success(
        request,
        'Your shift request has been submitted successfully!'
    )

    return redirect('available_shifts')



@login_required
def my_requests(request):

    if request.user.role != 'VOLUNTEER':
        return redirect('login')

    my_requests_list = ShiftRequest.objects.filter(
        volunteer=request.user
    ).select_related(
        'shift',
        'shift__zone',
        'shift__zone__event'
    ).order_by('-requested_at')

    context = {
        'my_requests': my_requests_list,
        'pending_count': my_requests_list.filter(
            status='PENDING'
        ).count(),
        'approved_count': my_requests_list.filter(
            status='APPROVED'
        ).count(),
        'rejected_count': my_requests_list.filter(
            status='REJECTED'
        ).count(),
    }

    return render(
        request,
        'event_shifts/my_requests.html',
        context
    )


@login_required
def my_attendance(request):

    if request.user.role != 'VOLUNTEER':
        return redirect('login')

    attendance_records = Attendance.objects.filter(
        volunteer=request.user
    ).select_related(
        'shift',
        'shift__zone',
        'shift__zone__event'
    ).order_by('-marked_at')

    context = {
        'attendance_records': attendance_records,
        'present_count': attendance_records.filter(
            status='PRESENT'
        ).count(),
        'absent_count': attendance_records.filter(
            status='ABSENT'
        ).count(),
        'late_count': attendance_records.filter(
            status='LATE'
        ).count(),
        'excused_count': attendance_records.filter(
            status='EXCUSED'
        ).count(),
    }

    return render(
        request,
        'event_shifts/my_attendance.html',
        context
    )
