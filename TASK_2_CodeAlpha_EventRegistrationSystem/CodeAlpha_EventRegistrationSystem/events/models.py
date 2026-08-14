from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError


class Event(models.Model):
    """An event created by an organizer that attendees can register for."""

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    location = models.CharField(max_length=200)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()

    # how many people are allowed to register, 0 = unlimited
    capacity = models.PositiveIntegerField(default=0)

    organizer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='events_organized',
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['start_time']

    def __str__(self):
        return self.title

    def clean(self):
        if self.end_time and self.start_time and self.end_time <= self.start_time:
            raise ValidationError("end_time must be after start_time")

    @property
    def seats_left(self):
        if self.capacity == 0:
            return None  # unlimited
        active_regs = self.registrations.filter(status='confirmed').count()
        return max(self.capacity - active_regs, 0)

    @property
    def is_full(self):
        if self.capacity == 0:
            return False
        return self.seats_left == 0


class Registration(models.Model):
    """Links a user to an event they signed up for."""

    STATUS_CHOICES = (
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
    )

    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='registrations')
    attendee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='registrations',
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='confirmed')
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # a user can only have ONE registration row per event
        # (we flip status to cancelled instead of deleting, so re-registering just updates it)
        unique_together = ('event', 'attendee')
        ordering = ['-registered_at']

    def __str__(self):
        return f"{self.attendee.username} -> {self.event.title} ({self.status})"
