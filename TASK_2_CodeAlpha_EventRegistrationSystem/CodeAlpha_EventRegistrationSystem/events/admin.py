from django.contrib import admin
from .models import Event, Registration


class RegistrationInline(admin.TabularInline):
    model = Registration
    extra = 0
    readonly_fields = ['attendee', 'status', 'registered_at']
    can_delete = False


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ['title', 'organizer', 'location', 'start_time', 'capacity', 'seats_left']
    list_filter = ['location', 'start_time']
    search_fields = ['title', 'location']
    inlines = [RegistrationInline]


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ['attendee', 'event', 'status', 'registered_at']
    list_filter = ['status']
    search_fields = ['attendee__username', 'event__title']
