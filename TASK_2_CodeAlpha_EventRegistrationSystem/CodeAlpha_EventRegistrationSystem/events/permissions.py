from rest_framework import permissions


class IsOrganizerOrReadOnly(permissions.BasePermission):
    """
    Anyone (even logged out) can view events (GET/HEAD/OPTIONS).
    Only the organizer who created an event can edit/delete it.
    Creating a new event requires being logged in as an organizer.
    """

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True

        if not request.user or not request.user.is_authenticated:
            return False

        # only organizers are allowed to create events
        if view.action == 'create':
            return hasattr(request.user, 'profile') and request.user.profile.role == 'organizer'

        return True

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        # only the event's own organizer can update/delete it
        return obj.organizer_id == request.user.id


class IsOwnerOfRegistration(permissions.BasePermission):
    """A user can only view/cancel their own registrations."""

    def has_object_permission(self, request, view, obj):
        return obj.attendee_id == request.user.id
