STAFF = {'Admin', 'Pastor', 'Secretary', 'Department Leader'}
FINANCE = {'Admin', 'Pastor', 'Finance'}

def user_roles(request):
    if request.user.is_authenticated:
        roles = set(request.user.groups.values_list('name', flat=True))
        if request.user.is_superuser:
            roles.add('Admin')
        return {
            'user_roles': roles,
            'is_staff_role': bool(roles & STAFF),
            'is_finance_role': bool(roles & FINANCE),
        }
    return {'user_roles': set(), 'is_staff_role': False, 'is_finance_role': False}