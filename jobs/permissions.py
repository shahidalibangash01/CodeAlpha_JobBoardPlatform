from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsEmployer(BasePermission):
    """Allow access only to users who have an employer profile."""
    message = "You must be registered as an employer to perform this action."

    def has_permission(self, request, view):
        return (
            request.user and
            request.user.is_authenticated and
            hasattr(request.user, 'employer_profile')
        )


class IsCandidate(BasePermission):
    """Allow access only to users who have a candidate profile."""
    message = "You must be registered as a candidate to perform this action."

    def has_permission(self, request, view):
        return (
            request.user and
            request.user.is_authenticated and
            hasattr(request.user, 'candidate_profile')
        )


class IsOwnerOrReadOnly(BasePermission):
    """Object-level: allow writes only by the object's owner."""

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        # Check against different owner fields
        if hasattr(obj, 'user'):
            return obj.user == request.user
        if hasattr(obj, 'employer'):
            return obj.employer.user == request.user
        if hasattr(obj, 'candidate'):
            return obj.candidate.user == request.user
        return False


class IsApplicationOwnerOrEmployer(BasePermission):
    """Allow candidate who applied OR the employer whose job it is."""

    def has_object_permission(self, request, view, obj):
        user = request.user
        if hasattr(user, 'candidate_profile'):
            return obj.candidate == user.candidate_profile
        if hasattr(user, 'employer_profile'):
            return obj.job.employer == user.employer_profile
        return False