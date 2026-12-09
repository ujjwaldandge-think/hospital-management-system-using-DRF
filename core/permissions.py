from rest_framework.permissions import BasePermission,SAFE_METHODS



def get_role(user): 
    if not user.is_authenticated:
        return None
    profile = getattr(user, 'profile', None)
    return profile.role if profile else None

class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return get_role(request.user) == 'admin'
    
class IsAdminOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        role = get_role(request.user)
        if role == 'admin':
            return True
        return role is not None and request.method in SAFE_METHODS

class IsAdminOrDoctorSelfEdit(BasePermission):
    
    def has_permission(self, request, view):
        
        role = get_role(request.user)
        
        if role == 'admin':
            return True
        if role == "doctor":
            return request.method in SAFE_METHODS or request.method in ('PUT','PATCH')
        
        return role == "patient" and request.method in SAFE_METHODS
    

class IsAdminOrSelfUpdate(BasePermission):
    """Admin: sab. Doctor/Patient: read + PUT/PATCH (sirf apni row, queryset filter se)."""
    def has_permission(self, request, view):
        role = get_role(request.user)
        if role == 'admin':
            return True
        if role in ('doctor', 'patient'):
            return request.method in SAFE_METHODS or request.method in ('PUT', 'PATCH')
        return False