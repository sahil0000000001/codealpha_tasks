from rest_framework import serializers
from .models import Event, Registration


class EventSerializer(serializers.ModelSerializer):
    organizer_name = serializers.ReadOnlyField(source='organizer.username')
    seats_left = serializers.ReadOnlyField()
    is_full = serializers.ReadOnlyField()

    class Meta:
        model = Event
        fields = [
            'id', 'title', 'description', 'location',
            'start_time', 'end_time', 'capacity',
            'organizer', 'organizer_name',
            'seats_left', 'is_full',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['organizer']

    def validate(self, data):
        start = data.get('start_time', getattr(self.instance, 'start_time', None))
        end = data.get('end_time', getattr(self.instance, 'end_time', None))
        if start and end and end <= start:
            raise serializers.ValidationError("end_time must be after start_time.")
        return data


class RegistrationSerializer(serializers.ModelSerializer):
    event_title = serializers.ReadOnlyField(source='event.title')
    attendee_username = serializers.ReadOnlyField(source='attendee.username')

    class Meta:
        model = Registration
        fields = [
            'id', 'event', 'event_title',
            'attendee', 'attendee_username',
            'status', 'registered_at',
        ]
        read_only_fields = ['attendee', 'status']
