from django.db import models

# Create your models here.

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):

    class Role(models.TextChoices):
        ADMIN = 'ADMIN', 'Administrator'
        ORGANIZER = 'ORGANIZER', 'Organizer'
        VOLUNTEER = 'VOLUNTEER', 'Volunteer'
        ZONE_LEAD = 'ZONE_LEAD', 'Zone Lead'


    class VolunteerStatus(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        APPROVED = 'APPROVED', 'Approved'
        REJECTED = 'REJECTED', 'Rejected'

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.VOLUNTEER
    )

    phone_number = models.CharField(
        max_length=15,
        blank=True,
        null=True
    )


    volunteer_status = models.CharField(
        max_length=20,
        choices=VolunteerStatus.choices,
        default=VolunteerStatus.PENDING
    )

    class VolunteerCategory(models.TextChoices):
        GENERAL = 'GENERAL', 'General Volunteer'
        EVENT = 'EVENT', 'Event Volunteer'
        ZONE = 'ZONE', 'Zone Volunteer'

    volunteer_category = models.CharField(
        max_length=20,
        choices=VolunteerCategory.choices,
        default=VolunteerCategory.GENERAL
    )
    def __str__(self):
        return f"{self.username} - {self.get_role_display()}"
