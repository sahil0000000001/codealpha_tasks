from django.utils import timezone
from rest_framework import viewsets, permissions, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Event, Registration
from .serializers import EventSerializer, RegistrationSerializer
from .permissions import IsOrganizerOrReadOnly, IsOwnerOfRegistration


class EventViewSet(viewsets.ModelViewSet):
    """
    /api/events/                -> list, create
    /api/events/<id>/            -> retrieve, update, delete
    /api/events/<id>/register/   -> POST: attendee registers for this event
    /api/events/<id>/attendees/  -> GET: organizer sees who registered (their own event only)
    """
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [IsOrganizerOrReadOnly]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'location', 'description']
    ordering_fields = ['start_time', 'created_at']

    def get_queryset(self):
        qs = Event.objects.all()
        # simple query param filters, e.g. /api/events/?upcoming=true
        if self.request.query_params.get('upcoming') == 'true':
            qs = qs.filter(start_time__gte=timezone.now())
        return qs

    def perform_create(self, serializer):
        serializer.save(organizer=self.request.user)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def register(self, request, pk=None):
        event = self.get_object()

        if event.is_full:
            return Response({'detail': 'This event is already full.'}, status=status.HTTP_400_BAD_REQUEST)

        reg, created = Registration.objects.get_or_create(
            event=event,
            attendee=request.user,
            defaults={'status': 'confirmed'},
        )

        if not created:
            if reg.status == 'confirmed':
                return Response({'detail': 'You are already registered for this event.'},
                                 status=status.HTTP_400_BAD_REQUEST)
            # they had cancelled earlier, let them rejoin
            reg.status = 'confirmed'
            reg.save()

        return Response(RegistrationSerializer(reg).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def attendees(self, request, pk=None):
        event = self.get_object()

        if event.organizer_id != request.user.id:
            return Response({'detail': 'Only the organizer can view attendees for this event.'},
                             status=status.HTTP_403_FORBIDDEN)

        regs = event.registrations.filter(status='confirmed')
        return Response(RegistrationSerializer(regs, many=True).data)


class RegistrationViewSet(viewsets.ReadOnlyModelViewSet):
    """
    /api/registrations/            -> GET: my registrations only
    /api/registrations/<id>/cancel/ -> POST: cancel one of my registrations
    """
    serializer_class = RegistrationSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOfRegistration]

    def get_queryset(self):
        # users should only ever see their own registrations here
        return Registration.objects.filter(attendee=self.request.user)

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        reg = self.get_object()

        if reg.status == 'cancelled':
            return Response({'detail': 'This registration is already cancelled.'},
                             status=status.HTTP_400_BAD_REQUEST)

        reg.status = 'cancelled'
        reg.save()
        return Response(RegistrationSerializer(reg).data)
