
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Event
from .forms import EventForm
from django.utils import timezone
from django.db.models import Q
from event_shifts.models import Zone
from event_shifts.forms import ZoneForm



@login_required
def event_list(request):

    if request.user.role == 'ADMIN':
        events = Event.objects.select_related('organizer').all()

    elif request.user.role == 'ORGANIZER':
        events = Event.objects.select_related('organizer').filter(
            organizer=request.user
        )

    else:
        return redirect('login')

    now = timezone.localtime()
    today = now.date()
    current_time = now.time()

    total_events = events.count()

    upcoming_events = events.filter(
        status=Event.Status.PUBLISHED
    ).filter(
        Q(event_date__gt=today) |
        Q(event_date=today, start_time__gt=current_time)
    ).count()

    ongoing_events = events.filter(
        status=Event.Status.PUBLISHED,
        event_date=today,
        start_time__lte=current_time,
        end_time__gte=current_time
    ).count()

    completed_events = events.filter(
        status=Event.Status.COMPLETED
    ).count() + events.filter(
        status=Event.Status.PUBLISHED,
        event_date__lt=today
    ).count()

    return render(request, 'events/event_list.html', {
        'events': events,
        'total_events': total_events,
        'upcoming_events': upcoming_events,
        'ongoing_events': ongoing_events,
        'completed_events': completed_events,
    })



@login_required
def add_event(request):

    if request.user.role != 'ORGANIZER':
        return redirect('login')

    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES)

        if form.is_valid():
            event = form.save(commit=False)
            event.organizer = request.user
            event.save()

            messages.success(request, 'Event created successfully!')
            return redirect('event_list')

    else:
        form = EventForm()

    return render(request, 'events/event_form.html', {
        'form': form,
        'page_title': 'Create New Event',
    })


@login_required
def edit_event(request, event_id):

    event = get_object_or_404(Event, id=event_id)

    if request.user.role != 'ORGANIZER' or event.organizer != request.user:
        return redirect('login')

    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES, instance=event)

        if form.is_valid():
            form.save()
            messages.success(request, 'Event updated successfully!')
            return redirect('event_list')

    else:
        form = EventForm(instance=event)

    return render(request, 'events/event_form.html', {
        'form': form,
        'page_title': 'Edit Event',
    })

@login_required
def zones_by_event(request, event_id):

    event = get_object_or_404(Event, id=event_id)

    if request.user.role != 'ORGANIZER' or event.organizer != request.user:
        return redirect('login')

    zones = event.zones.all()

    return render(request, 'events/zone_list.html', {
        'event': event,
        'zones': zones,
    })


@login_required
def add_zone(request, event_id):

    event = get_object_or_404(Event, id=event_id)

    if request.user.role != 'ORGANIZER' or event.organizer != request.user:
        return redirect('login')

    if request.method == 'POST':
        form = ZoneForm(request.POST)

        if form.is_valid():
            zone = form.save(commit=False)
            zone.event = event
            zone.save()

            messages.success(request, 'Zone created successfully!')
            return redirect('zones_by_event', event_id=event.id)

    else:
        form = ZoneForm()

    return render(request, 'events/zone_form.html', {
        'form': form,
        'event': event,
        'page_title': 'Create New Zone',
    })


@login_required
def edit_zone(request, event_id, zone_id):

    event = get_object_or_404(Event, id=event_id)

    if request.user.role != 'ORGANIZER' or event.organizer != request.user:
        return redirect('login')

    zone = get_object_or_404(Zone, id=zone_id, event=event)

    if request.method == 'POST':
        form = ZoneForm(request.POST, instance=zone)

        if form.is_valid():
            form.save()

            messages.success(request, 'Zone updated successfully!')
            return redirect('zones_by_event', event_id=event.id)

    else:
        form = ZoneForm(instance=zone)

    return render(request, 'events/zone_form.html', {
        'form': form,
        'event': event,
        'page_title': 'Edit Zone',
    })


@login_required
def delete_zone(request, event_id, zone_id):

    event = get_object_or_404(Event, id=event_id)

    if request.user.role != 'ORGANIZER' or event.organizer != request.user:
        return redirect('login')

    zone = get_object_or_404(Zone, id=zone_id, event=event)

    if request.method == 'POST':
        zone.delete()
        messages.success(request, 'Zone deleted successfully!')

    return redirect('zones_by_event', event_id=event.id)
