from django.urls import path
from . import views

urlpatterns = [

    path('', views.shift_list, name='shift_list'),

    path('add/', views.add_shift, name='add_shift'),

    # Add shift inside a particular zone
    path(
        'zone/<int:zone_id>/add/',
        views.add_shift_to_zone,
        name='add_shift_to_zone'
    ),

    path('edit/<int:shift_id>/', views.edit_shift, name='edit_shift'),

    path('delete/<int:shift_id>/', views.delete_shift, name='delete_shift'),

    path('available/', views.available_shifts, name='available_shifts'),

    path(
        'request/<int:shift_id>/',
        views.request_shift,
        name='request_shift'
    ),

    path(
        'my-requests/',
        views.my_requests,
        name='my_requests'

    ),

    path(
        'my-attendance/',
        views.my_attendance,
        name='my_attendance'
    ),
]