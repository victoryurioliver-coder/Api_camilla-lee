from rest_framework.permissions import SAFE_METHODS, BasePermission


def _eh_admin(user):
    return bool(user and user.is_authenticated and getattr(user, "eh_admin", False))


class IsAdminPerfil(BasePermission):
    """Somente usuários com perfil ADMIN."""

    message = "Apenas administradores podem acessar este recurso."

    def has_permission(self, request, view):
        return _eh_admin(request.user)


class IsAdminOrReadOnly(BasePermission):
    """Leitura pública; escrita somente para ADMIN."""

    message = "Apenas administradores podem alterar este recurso."

    def has_permission(self, request, view):
        return request.method in SAFE_METHODS or _eh_admin(request.user)


class IsOwnerOrAdmin(BasePermission):
    """Objeto acessível ao dono (campo `usuario`) ou a um ADMIN."""

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        return _eh_admin(request.user) or obj.usuario_id == request.user.id
