
from django.db import models
from django.conf import settings


class VolunteerProfile(models.Model):

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='volunteer_profile'
    )

    phone_number = models.CharField(max_length=15, blank=True)
    category = models.CharField(max_length=100, default='General Volunteer')

    STATUS_CHOICES = [
        ('ACTIVE', 'Active'),
        ('INACTIVE', 'Inactive'),
        ('PENDING', 'Pending'),
    ]

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='ACTIVE'
    )

    registered_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username
