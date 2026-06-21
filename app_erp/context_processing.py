

# PERMITE GESTIONAR LOS PERMISOS EN TODOS LOS MODULOS: VER O EDITAR

from users.models import UserRole

def get_permissions(request):

    permissions = {
        'clientes': 0,
        'proveedores': 0,
        'materiales': 0,
        'compras': 0,
        'ventas': 0,
        'inventario': 0,
        'contabilidad': 0,
        'reportes': 0,
    }

    roles = []

    if request.user.is_authenticated:

        user_roles = UserRole.objects.filter(user_id = request.user.pk)

        # recorre los modulos y obtiene el permiso
        roles = [ur.role.role_name for ur in user_roles]
        for user_role in user_roles:
            role = user_role.role
            for module in permissions.keys():
                current_permissions = getattr(role,module,0)
                if current_permissions > permissions[module]:
                    permissions[module] = current_permissions
    return {'permissions': permissions, 'roles':roles}