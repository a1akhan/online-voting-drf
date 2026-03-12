from rest_framework.permissions import BasePermission


class IsAuthenticatedForPostOnly(BasePermission):
    def has_permission(self, request, view):
        if request.method == 'POST':
            return request.user and request.user.is_authenticated
        return True
