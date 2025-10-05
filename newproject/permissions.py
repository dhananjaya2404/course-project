from rest_framework.permissions import BasePermission

class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and (
            hasattr(request.user, 'role') and request.user.role == 'admin' or 
            request.user.is_superuser
        )

class IsInstructor(BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and (
            hasattr(request.user, 'role') and request.user.role == 'instructor' or 
            request.user.is_staff
        )

class IsStudent(BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and (
            not hasattr(request.user, 'role') or 
            request.user.role == 'student'
        )