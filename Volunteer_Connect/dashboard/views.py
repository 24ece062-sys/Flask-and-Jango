
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.shortcuts import render, redirect
from django.db.models import Count, Sum, F
from django.utils import timezone

from events.models import Event
from event_shifts.models import (
    Shift,
    ShiftRequest,
    ZoneLeadAssignment,
    Attendance
)
User = get_user_model()


@login_required
def admin_dashboard(request):

    if request.user.role != 'ADMIN':
        return redirect('login')

    User = get_user_model()

    # Dashboard Statistics
    total_events = Event.objects.count()

    total_volunteers = User.objects.filter(
        role='VOLUNTEER'
    ).count()

    # Shift Statistics
    shifts = Shift.objects.annotate(
        assigned_count=Count('assigned_volunteers')
    )

    total_shifts = shifts.count()

    available_shifts = shifts.filter(
        date__gte=timezone.localdate(),
        assigned_count__lt=F('required_volunteers')
    ).count()

    total_required = shifts.aggregate(
        total=Sum('required_volunteers')
    )['total'] or 0

    total_assigned = sum(
        shift.assigned_count for shift in shifts
    )

    registrations = total_assigned

    shift_capacity = round(
        (total_assigned / total_required) * 100
    ) if total_required else 0

    # Recent Activities
    recent_activities = []

    # Volunteer Registrations
    for volunteer in User.objects.filter(
        role='VOLUNTEER'
    ).order_by('-date_joined')[:5]:

        recent_activities.append({
            'title': 'New Volunteer Registration',
            'description': f"{volunteer.username} joined the volunteer community.",
            'timestamp': volunteer.date_joined,
            'icon': '♧',
            'icon_class': 'activity-green',
        })

    # Recently Created Events
    for event in Event.objects.order_by('-created_at')[:5]:

        recent_activities.append({
            'title': 'New Event Created',
            'description': f"{event.title} was added.",
            'timestamp': event.created_at,
            'icon': '▤',
            'icon_class': 'activity-yellow',
        })

    # Recently Created Shifts
    for shift in Shift.objects.select_related(
        'event'
    ).order_by('-created_at')[:5]:

        recent_activities.append({
            'title': 'New Shift Created',
            'description': f"{shift.title} was added to {shift.event.title}.",
            'timestamp': shift.created_at,
            'icon': '◷',
            'icon_class': 'activity-sage',
        })

    # Sort activities by latest date
    recent_activities.sort(
        key=lambda activity: activity['timestamp'],
        reverse=True
    )

    recent_activities = recent_activities[:6]

    # Display Dashboard
    return render(request, 'dashboard/home.html', {
        'role_name': 'Administrator',
        'total_events': total_events,
        'total_volunteers': total_volunteers,
        'total_shifts': total_shifts,
        'available_shifts': available_shifts,
        'registrations': registrations,
        'shift_capacity': shift_capacity,
        'total_assigned': total_assigned,
        'total_required': total_required,
        'recent_activities': recent_activities,
    })
    # Recent events
    for event in Event.objects.order_by('-created_at')[:5]:

        recent_activities.append({
            'title': 'New Event Created',
            'description': f"{event.title} was added.",
            'timestamp': event.created_at,
            'icon': '▤',
            'icon_class': 'activity-yellow',
        })

    # Recent shifts
    for shift in Shift.objects.select_related(
        'event'
    ).order_by('-created_at')[:5]:

        recent_activities.append({
            'title': 'New Shift Created',
            'description': f"{shift.title} was added to {shift.event.title}.",
            'timestamp': shift.created_at,
            'icon': '◷',
            'icon_class': 'activity-sage',
        })

    recent_activities.sort(
        key=lambda activity: activity['timestamp'],
        reverse=True
    )

    recent_activities = recent_activities[:6]
    total_volunteers = User.objects.filter(role='VOLUNTEER').count()

    shifts = Shift.objects.annotate(
        assigned_count=Count('assigned_volunteers')
    )

    total_shifts = shifts.count()

    available_shifts = shifts.filter(
        date__gte=timezone.localdate(),
        assigned_count__lt=F('required_volunteers')
    ).count()

    total_required = shifts.aggregate(
        total=Sum('required_volunteers')
    )['total'] or 0

    total_assigned = sum(
        shift.assigned_count for shift in shifts
    )

    registrations = total_assigned

    shift_capacity = round(
        (total_assigned / total_required) * 100
    ) if total_required else 0

    return render(request, 'dashboard/home.html', {
        'role_name': 'Administrator',
        'total_events': total_events,
        'total_volunteers': total_volunteers,
        'available_shifts': available_shifts,
        'registrations': registrations,
        'shift_capacity': shift_capacity,
        'total_assigned': total_assigned,
        'total_required': total_required,
        'recent_activities': recent_activities,
    })

@login_required
def organizer_dashboard(request):
    if request.user.role != 'ORGANIZER':
        return redirect('login')

    my_events = Event.objects.filter(
        organizer=request.user
    )

    my_shifts = Shift.objects.filter(
        event__organizer=request.user
    ).select_related('event', 'zone')

    if request.method == 'POST':
        zone_lead_id = request.POST.get('zone_lead')
        shift_id = request.POST.get('shift')

        zone_lead = User.objects.filter(
            id=zone_lead_id,
            role='ZONE_LEAD'
        ).first()

        shift = my_shifts.filter(id=shift_id).first()

        if zone_lead and shift:
            ZoneLeadAssignment.objects.get_or_create(
                zone_lead=zone_lead,
                shift=shift
            )

        return redirect('organizer_dashboard')

    assignments = ZoneLeadAssignment.objects.filter(
        shift__event__organizer=request.user
    ).select_related(
        'zone_lead',
        'shift',
        'shift__event',
        'shift__zone'
    ).order_by('-assigned_at')

    context = {
        'total_events': my_events.count(),
        'total_shifts': my_shifts.count(),
        'total_requests': ShiftRequest.objects.filter(
            shift__event__organizer=request.user
        ).count(),
        'zone_leads': User.objects.filter(
            role='ZONE_LEAD'
        ).order_by('username'),
        'shifts': my_shifts.order_by(
            'event__title', 'date', 'start_time'
        ),
        'assignments': assignments,
    }

    return render(
        request,
        'dashboard/organizer_home.html',
        context
    )

@login_required
def volunteer_dashboard(request):
    if request.user.role != 'VOLUNTEER':
        return redirect('login')

    my_requests = ShiftRequest.objects.filter(
        volunteer=request.user
    )

    context = {
        'available_shifts': Shift.objects.filter(
            event__status='PUBLISHED',
            date__gte=timezone.localdate()
        ).count(),

        'pending_requests': my_requests.filter(
            status='PENDING'
        ).count(),

        'approved_requests': my_requests.filter(
            status='APPROVED'
        ).count(),

        'rejected_requests': my_requests.filter(
            status='REJECTED'
        ).count(),
    }

    return render(
        request,
        'dashboard/volunteer_home.html',
        context
    )

@login_required
def zone_lead_dashboard(request):
    if request.user.role != 'ZONE_LEAD':
        return redirect('login')

    assigned_shifts = Shift.objects.filter(
        zone_lead_assignments__zone_lead=request.user
    )

    shift_ids = assigned_shifts.values_list('id', flat=True)

    context = {
        'total_events': Event.objects.filter(
            shifts__id__in=shift_ids
        ).distinct().count(),

        'total_zones': assigned_shifts.exclude(
            zone__isnull=True
        ).values('zone_id').distinct().count(),

        'pending_requests': ShiftRequest.objects.filter(
            shift_id__in=shift_ids,
            status='PENDING'
        ).count(),

        'assigned_volunteers': ShiftRequest.objects.filter(
            shift_id__in=shift_ids,
            status='APPROVED'
        ).values('volunteer').distinct().count(),
    }

    return render(
        request,
        'dashboard/zone_lead_home.html',
        context
    )

@login_required
def zone_lead_events(request):
    if request.user.role != 'ZONE_LEAD':
        return redirect('login')

    assigned_events = Event.objects.filter(
        shifts__zone_lead_assignments__zone_lead=request.user
    ).distinct().order_by('title')

    return render(
        request,
        'dashboard/zone_lead_events.html',
        {
            'events': assigned_events,
        }
    )

@login_required
def zone_lead_my_zones(request):
    if request.user.role != 'ZONE_LEAD':
        return redirect('login')

    assigned_shifts = Shift.objects.filter(
        zone_lead_assignments__zone_lead=request.user
    ).select_related(
        'event', 'zone'
    ).order_by(
        'event__title', 'zone__name', 'date', 'start_time'
    )

    return render(
        request,
        'dashboard/zone_lead_my_zones.html',
        {
            'shifts': assigned_shifts,
        }
    )


@login_required
def zone_lead_requests(request):
    if request.user.role != 'ZONE_LEAD':
        return redirect('login')

    assigned_shift_ids = Shift.objects.filter(
        zone_lead_assignments__zone_lead=request.user
    ).values_list('id', flat=True)

    if request.method == 'POST':
        request_id = request.POST.get('request_id')
        action = request.POST.get('action')

        volunteer_request = ShiftRequest.objects.filter(
            id=request_id,
            shift_id__in=assigned_shift_ids,
            status='PENDING'
        ).first()

        if volunteer_request and action in ['APPROVED', 'REJECTED']:

            shift = volunteer_request.shift

            if action == 'APPROVED':
                if shift.assigned_volunteers.count() >= shift.required_volunteers:
                    messages.error(
                        request,
                        f"{shift.title} is full. No more volunteers can be approved."
                    )
                else:
                    volunteer_request.status = 'APPROVED'
                    volunteer_request.save(update_fields=['status'])

                    shift.assigned_volunteers.add(
                        volunteer_request.volunteer
                    )

            elif action == 'REJECTED':
                volunteer_request.status = 'REJECTED'
                volunteer_request.save(update_fields=['status'])

                shift.assigned_volunteers.remove(
                    volunteer_request.volunteer
                )

        return redirect('zone_lead_requests')

    requests_list = ShiftRequest.objects.filter(
        shift_id__in=assigned_shift_ids
    ).select_related(
        'volunteer',
        'shift',
        'shift__event',
        'shift__zone'
    ).order_by('-requested_at')

    return render(
        request,
        'dashboard/zone_lead_requests.html',
        {
            'requests': requests_list,
        }
    )



@login_required
def zone_lead_volunteers(request):
    if request.user.role != 'ZONE_LEAD':
        return redirect('login')

    assigned_shift_ids = Shift.objects.filter(
        zone_lead_assignments__zone_lead=request.user
    ).values_list('id', flat=True)

    approved_volunteers = ShiftRequest.objects.filter(
        shift_id__in=assigned_shift_ids,
        status='APPROVED'
    ).select_related(
        'volunteer',
        'shift',
        'shift__event',
        'shift__zone'
    ).order_by(
        'volunteer__username',
        'shift__date',
        'shift__start_time'
    )

    return render(
        request,
        'dashboard/zone_lead_volunteers.html',
        {
            'approved_volunteers': approved_volunteers,
        }
    )



@login_required
def zone_lead_attendance(request):
    if request.user.role != 'ZONE_LEAD':
        return redirect('login')

    assigned_shift_ids = Shift.objects.filter(
        zone_lead_assignments__zone_lead=request.user
    ).values_list('id', flat=True)

    if request.method == 'POST':
        request_id = request.POST.get('request_id')
        status = request.POST.get('status')
        remarks = request.POST.get('remarks', '').strip()

        approved_request = ShiftRequest.objects.filter(
            id=request_id,
            shift_id__in=assigned_shift_ids,
            status='APPROVED'
        ).select_related('shift', 'volunteer').first()

        valid_statuses = [
            'PRESENT', 'ABSENT', 'LATE', 'EXCUSED'
        ]

        if approved_request and status in valid_statuses:
            Attendance.objects.update_or_create(
                shift=approved_request.shift,
                volunteer=approved_request.volunteer,
                defaults={
                    'status': status,
                    'remarks': remarks,
                    'marked_by': request.user,
                }
            )

        return redirect('zone_lead_attendance')

    approved_requests = list(
        ShiftRequest.objects.filter(
            shift_id__in=assigned_shift_ids,
            status='APPROVED'
        ).select_related(
            'volunteer',
            'shift',
            'shift__event',
            'shift__zone'
        ).order_by(
            'shift__date',
            'shift__start_time',
            'volunteer__username'
        )
    )

    for item in approved_requests:
        item.attendance = Attendance.objects.filter(
            shift=item.shift,
            volunteer=item.volunteer
        ).first()

    return render(
        request,
        'dashboard/zone_lead_attendance.html',
        {
            'approved_requests': approved_requests,
            'attendance_choices': Attendance.Status.choices,
        }
    )



@login_required
def zone_lead_reports(request):
    if request.user.role != 'ZONE_LEAD':
        return redirect('login')

    assigned_shifts = Shift.objects.filter(
        zone_lead_assignments__zone_lead=request.user
    ).select_related(
        'event', 'zone'
    ).distinct()

    shift_ids = assigned_shifts.values_list('id', flat=True)

    attendance_records = Attendance.objects.filter(
        shift_id__in=shift_ids
    )

    context = {
        'total_events': Event.objects.filter(
            shifts__id__in=shift_ids
        ).distinct().count(),

        'total_shifts': assigned_shifts.count(),

        'total_volunteers': ShiftRequest.objects.filter(
            shift_id__in=shift_ids,
            status='APPROVED'
        ).values('volunteer').distinct().count(),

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

        'shift_reports': assigned_shifts,
    }

    return render(
        request,
        'dashboard/zone_lead_reports.html',
        context
    )


@login_required
def volunteers(request):
    if request.user.role != 'ADMIN':
        return redirect('login')

    volunteer_list = User.objects.filter(
        role='VOLUNTEER'
    ).order_by('-date_joined')

    return render(request, 'dashboard/volunteers.html', {
        'role_name': 'Administrator',
        'volunteers': volunteer_list,
        'total_volunteers': volunteer_list.count(),
        'pending_volunteers': volunteer_list.filter(
            volunteer_status='PENDING'
        ).count(),
        'approved_volunteers': volunteer_list.filter(
            volunteer_status='APPROVED'
        ).count(),
        'rejected_volunteers': volunteer_list.filter(
            volunteer_status='REJECTED'
        ).count(),
    })

@login_required
def volunteer_detail(request, user_id):
    if request.user.role != 'ADMIN':
        return redirect('login')

    volunteer = User.objects.filter(
        id=user_id,
        role='VOLUNTEER'
    ).first()

    if volunteer is None:
        return redirect('volunteers')

    return render(request, 'dashboard/volunteer_detail.html', {
        'role_name': 'Administrator',
        'volunteer': volunteer,
    })


@login_required
def approve_volunteer(request, user_id):
    if request.user.role != 'ADMIN':
        return redirect('login')

    if request.method == 'POST':
        volunteer = User.objects.filter(
            id=user_id,
            role='VOLUNTEER'
        ).first()

        if volunteer:
            volunteer.volunteer_status = 'APPROVED'
            volunteer.save()

    return redirect('volunteers')


@login_required
def reject_volunteer(request, user_id):
    if request.user.role != 'ADMIN':
        return redirect('login')

    if request.method == 'POST':
        volunteer = User.objects.filter(
            id=user_id,
            role='VOLUNTEER'
        ).first()

        if volunteer:
            volunteer.volunteer_status = 'REJECTED'
            volunteer.save()

    return redirect('volunteers')

@login_required
def add_volunteer(request):
    if request.user.role != 'ADMIN':
        return redirect('login')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        if User.objects.filter(username=username).exists():
            return render(request, 'dashboard/add_volunteer.html', {
                'error': 'Username already exists. Please choose another.'
            })

        User.objects.create_user(
            username=username,
            password=password,
            first_name=request.POST.get('first_name'),
            last_name=request.POST.get('last_name'),
            email=request.POST.get('email'),
            phone_number=request.POST.get('phone_number'),
            role='VOLUNTEER',
            volunteer_status='PENDING',
            volunteer_category=request.POST.get('volunteer_category')
        )

        return redirect('volunteers')

    return render(request, 'dashboard/add_volunteer.html')

@login_required
def zone_lead_assignments(request):
    if request.user.role != 'ADMIN':
        return redirect('login')

    if request.method == 'POST':
        zone_lead_id = request.POST.get('zone_lead')
        shift_id = request.POST.get('shift')

        zone_lead = User.objects.filter(
            id=zone_lead_id,
            role='ZONE_LEAD'
        ).first()

        shift = Shift.objects.filter(
            id=shift_id
        ).first()

        if zone_lead and shift:
            ZoneLeadAssignment.objects.get_or_create(
                zone_lead=zone_lead,
                shift=shift
            )

        return redirect('zone_lead_assignments')

    zone_leads = User.objects.filter(
        role='ZONE_LEAD'
    ).order_by('username')

    shifts = Shift.objects.select_related(
        'event', 'zone'
    ).order_by('event__title', 'date', 'start_time')

    assignments = ZoneLeadAssignment.objects.select_related(
        'zone_lead',
        'shift',
        'shift__event',
        'shift__zone'
    ).order_by('-assigned_at')

    return render(request, 'dashboard/zone_lead_assignments.html', {
        'zone_leads': zone_leads,
        'shifts': shifts,
        'assignments': assignments,
    })
