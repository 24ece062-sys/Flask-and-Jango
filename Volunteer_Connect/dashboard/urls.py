from django.urls import path
from . import views

urlpatterns = [
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('organizer/', views.organizer_dashboard, name='organizer_dashboard'),
    path('volunteer/', views.volunteer_dashboard, name='volunteer_dashboard'),
    path('zone-lead/', views.zone_lead_dashboard, name='zone_lead_dashboard'),
    path('zone-lead/events/', views.zone_lead_events, name='zone_lead_events'),
    path('zone-lead/my-zones/', views.zone_lead_my_zones, name='zone_lead_my_zones'),
    path('volunteers/add/', views.add_volunteer, name='add_volunteer'),

    path(
    'zone-lead-assignments/',
    views.zone_lead_assignments,
    name='zone_lead_assignments'
    ),

    path(
    'zone-lead/requests/',
    views.zone_lead_requests,
    name='zone_lead_requests'
    ),

    path(
    'zone-lead/volunteers/',
    views.zone_lead_volunteers,
    name='zone_lead_volunteers'
    ),

    path(
    'zone-lead/attendance/',
    views.zone_lead_attendance,
    name='zone_lead_attendance'
    ),

    path(
    'zone-lead/reports/',
    views.zone_lead_reports,
    name='zone_lead_reports'
    ),

    path('volunteers/', views.volunteers, name='volunteers'),
    path('volunteers/<int:user_id>/', views.volunteer_detail, name='volunteer_detail'),

    path('volunteers/<int:user_id>/approve/', views.approve_volunteer, name='approve_volunteer'),
    path('volunteers/<int:user_id>/reject/', views.reject_volunteer, name='reject_volunteer'),
]
