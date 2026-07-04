from rest_framework import permissions


class CommentPermission(permissions.BasePermission):
    """
    Разрешение для комментариев:
    - создавать могут все (даже анонимы);
    - изменять и удалять — только авторизованные пользователи.
    """

    def has_permission(self, request, view):
        # GET, HEAD, OPTIONS — разрешены всем
        if request.method in permissions.SAFE_METHODS:
            return True
        # POST (создание) — разрешено всем (анонимы могут комментировать)
        if view.action == 'create':
            return True
        # PUT, PATCH, DELETE — только авторизованным
        return request.user and request.user.is_authenticated