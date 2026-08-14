from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class Profile(models.Model):
    """
    Extra info attached to Django's built in User model.
    role decides what a user can do:
      - organizer -> can create/update/delete events
      - attendee  -> can browse events and register for them
    """

    ROLE_CHOICES = (
        ('organizer', 'Organizer'),
        ('attendee', 'Attendee'),
    )

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='attendee')
    phone = models.CharField(max_length=15, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} ({self.role})"


# auto create a Profile whenever a new User is created
# (saves us from having to remember to make one manually every time)
@receiver(post_save, sender=User)
def create_or_update_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)
    else:
        # if profile somehow doesn't exist yet, don't crash
        if hasattr(instance, 'profile'):
            instance.profile.save()
