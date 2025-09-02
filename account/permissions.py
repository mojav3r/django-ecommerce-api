from rest_framework import permissions, serializers
from rest_framework.permissions import BasePermission, IsAuthenticated


class IsUser(permissions.BasePermission):

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.id == request.user.id



class HasSessionPermission(permissions.BasePermission):
    """
    Custom permission to check if the user has an active session.
    """

    def has_permission(self, request, view):
        """
        Check if the user has an active session.

        Returns:
            bool: True if the user has an active session, False otherwise.
        """
        if 'registration_data' in request.session:
            registration_data = request.session['registration_data']
            if registration_data.get('step-tow', False):
                raise serializers.ValidationError({"error": "Access denied. You have already completed step two."})
            return True
        return False


class HasCompletedStepsPermission(BasePermission):
    """
    Custom permission to check if the user has complete previous steps
    """

    def has_permission(self, request, view):
        if 'registration_data' in request.session:
            return True
        raise serializers.ValidationError({"data": "شما به این صفحه دسترسی ندارید"})



class IsUnauthenticated(IsAuthenticated):
    """
    Custom permission to allow only unauthenticated users.
    """
    def has_permission(self, request, view):
        if request.user.is_authenticated:
            raise serializers.ValidationError({"data": "شما به این صفحه دسترسی ندارید"})
        return True


class IsAuthenticated(IsAuthenticated):
    """
    Custom permission to allow only authenticated users.
    """
    def has_permission(self, request, view):
        if request.user.is_authenticated:
            return True
        raise serializers.ValidationError({"data": "شما به این صفحه دسترسی ندارید"})



class HasLoginSessionPermission(permissions.BasePermission):
    """
    Custom permission to check if the user has an active session.
    """

    def has_permission(self, request, view):
        """
        Check if the user has an active session.

        Returns:
            bool: True if the user has an active session, False otherwise.
        """
        if 'login_data' in request.session:
            return True
        raise serializers.ValidationError({"data": "شما به این صفحه دسترسی ندارید"})


class HasResetPassSessionPermission(permissions.BasePermission):
    """
    Custom permission to check if the user has an active session.
    """

    def has_permission(self, request, view):
        """
        Check if the user has an active session.

        Returns:
            bool: True if the user has an active session, False otherwise.
        """
        if 'reset_pass' in request.session:
            return True
        raise serializers.ValidationError({"data": "شما به این صفحه دسترسی ندارید"})
