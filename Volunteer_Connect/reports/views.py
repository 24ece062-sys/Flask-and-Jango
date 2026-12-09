
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.db.models import Count, Sum

from events.models import Event
from event_shifts.models import Shift


@login_required
def reports_dashboard(request):

    if request.user.role != 'ADMIN':
        return redirect('login')

    User = get_user_model()

    # Event Reports
    total_events = Event.objects.count()

    published_events = Event.objects.filter(
        status='PUBLISHED'
    ).count()

    draft_events = Event.objects.filter(
        status='DRAFT'
    ).count()

    completed_events = Event.objects.filter(
        status='COMPLETED'
    ).count()

    cancelled_events = Event.objects.filter(
        status='CANCELLED'
    ).count()

    # Volunteer Reports
    total_volunteers = User.objects.filter(
        role='VOLUNTEER'
    ).count()

    pending_volunteers = User.objects.filter(
        role='VOLUNTEER',
        volunteer_status='PENDING'
    ).count()

    approved_volunteers = User.objects.filter(
        role='VOLUNTEER',
        volunteer_status='APPROVED'
    ).count()

    rejected_volunteers = User.objects.filter(
        role='VOLUNTEER',
        volunteer_status='REJECTED'
    ).count()

    # Shift Reports
    shifts = Shift.objects.annotate(
        assigned_count=Count('assigned_volunteers')
    )

    total_shifts = shifts.count()

    total_required = shifts.aggregate(
        total=Sum('required_volunteers')
    )['total'] or 0

    total_assigned = sum(
        shift.assigned_count for shift in shifts
    )

    shift_capacity = round(
        (total_assigned / total_required) * 100
    ) if total_required else 0

    return render(request, 'reports/reports_dashboard.html', {
        'total_events': total_events,
        'published_events': published_events,
        'draft_events': draft_events,
        'completed_events': completed_events,
        'cancelled_events': cancelled_events,
        'total_volunteers': total_volunteers,
        'pending_volunteers': pending_volunteers,
        'approved_volunteers': approved_volunteers,
        'rejected_volunteers': rejected_volunteers,
        'total_shifts': total_shifts,
        'total_required': total_required,
        'total_assigned': total_assigned,
        'shift_capacity': shift_capacity,
    })
