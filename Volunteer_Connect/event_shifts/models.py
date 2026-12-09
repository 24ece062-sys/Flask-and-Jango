from django.db import models
from django.conf import settings
from events.models import Event


class Zone(models.Model):

    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name='zones'
    )

    name = models.CharField(max_length=150)

    description = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['event', 'name'],
                name='unique_zone_name_per_event'
            )
        ]

    def __str__(self):
        return f"{self.name} - {self.event.title}"


class Shift(models.Model):

    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name='shifts'
    )

    zone = models.ForeignKey(
         Zone,
        on_delete=models.CASCADE,
        related_name='shifts',
        null=True,
        blank=True
    )

    title = models.CharField(max_length=150)

    description = models.TextField(blank=True)

    date = models.DateField()

    start_time = models.TimeField()

    end_time = models.TimeField()

    required_volunteers = models.PositiveIntegerField(default=10)

    assigned_volunteers = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name='assigned_shifts'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.event.title}"


class ShiftRequest(models.Model):

    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        APPROVED = 'APPROVED', 'Approved'
        REJECTED = 'REJECTED', 'Rejected'

    shift = models.ForeignKey(
        Shift,
        on_delete=models.CASCADE,
        related_name='requests'
    )

    volunteer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='shift_requests'
    )

    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING
    )

    requested_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['shift', 'volunteer'],
                name='unique_volunteer_shift_request'
            )
        ]

    def __str__(self):
        return f"{self.volunteer.username} - {self.shift.title}"


class Attendance(models.Model):

    class Status(models.TextChoices):
        PRESENT = 'PRESENT', 'Present'
        ABSENT = 'ABSENT', 'Absent'
        LATE = 'LATE', 'Late'
        EXCUSED = 'EXCUSED', 'Excused / Leave'

    shift = models.ForeignKey(
        Shift,
        on_delete=models.CASCADE,
        related_name='attendance_records'
    )

    volunteer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='attendance_records'
    )

    status = models.CharField(
        max_length=10,
        choices=Status.choices
    )

    remarks = models.TextField(blank=True)

    marked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='marked_attendance'
    )

    marked_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['shift', 'volunteer'],
                name='unique_attendance_per_volunteer_shift'
            )
        ]


class ZoneLeadAssignment(models.Model):

    zone_lead = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='zone_lead_assignments'
    )

    shift = models.ForeignKey(
        Shift,
        on_delete=models.CASCADE,
        related_name='zone_lead_assignments'
    )

    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['zone_lead', 'shift'],
                name='unique_zone_lead_shift_assignment'
            )
        ]

    def __str__(self):
        return (
            f"{self.zone_lead.username} - "
            f"{self.shift.title}"
        )
