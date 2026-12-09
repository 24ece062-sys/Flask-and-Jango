from django.urls import path
from . import views

urlpatterns = [
    path('', views.event_list, name='event_list'),
    path('add/', views.add_event, name='add_event'),
    path('edit/<int:event_id>/', views.edit_event, name='edit_event'),

    # Zone Management
    path('<int:event_id>/zones/', views.zones_by_event, name='zones_by_event'),
    path('<int:event_id>/zones/add/', views.add_zone, name='add_zone'),
    path('<int:event_id>/zones/edit/<int:zone_id>/', views.edit_zone, name='edit_zone'),
    path('<int:event_id>/zones/delete/<int:zone_id>/', views.delete_zone, name='delete_zone'),
]