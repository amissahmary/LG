def user_roles(request):
    if request.user.is_authenticated:
        roles = set(request.user.groups.values_list('name', flat=True))
        if request.user.is_superuser:
            roles.add('Admin')
        return {'user_roles': roles}
    return {'user_roles': set()}