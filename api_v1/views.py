from rest_framework import viewsets, status, permissions
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework_extensions.cache.decorators import cache_response

from .models import Author, Book, Comment
from .serializers import AuthorSerializer, BookSerializer, CommentSerializer
from .permissions import CommentPermission


class AuthorViewSet(viewsets.ModelViewSet):
    """Представление для работы с авторами.
    
    Поддерживает все CRUD-операции, включая массовое создание,
    обновление и удаление. GET-запросы кешируются на 15 минут.
    Фильтрация списка возможна по GET-параметру `name` (поиск по подстроке).
    """
    serializer_class = AuthorSerializer
    queryset = Author.objects.all()
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        """Фильтрация авторов по имени."""
        qs = super().get_queryset()
        name = self.request.query_params.get('name')
        if name:
            qs = qs.filter(name__icontains=name)
        return qs

    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @cache_response(60 * 15)
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    def create(self, request, *args, **kwargs):
        """POST-создание одного или нескольких авторов."""
        many = isinstance(request.data, list)
        serializer = self.get_serializer(data=request.data, many=many)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def update(self, request, *args, **kwargs):
        """PUT-обновление одного автора или списка (каждый объект требует `id`)."""
        many = isinstance(request.data, list)
        if many:
            instances = [Author.objects.get(pk=item['id']) for item in request.data]
            serializer = self.get_serializer(instances, data=request.data, many=True)
        else:
            instance = self.get_object()
            serializer = self.get_serializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)

    def partial_update(self, request, *args, **kwargs):
        """PATCH-частичное обновление одного или нескольких авторов."""
        many = isinstance(request.data, list)
        if many:
            instances = [Author.objects.get(pk=item['id']) for item in request.data]
            serializer = self.get_serializer(instances, data=request.data, partial=True, many=True)
        else:
            instance = self.get_object()
            serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)

    def destroy(self, request, *args, **kwargs):
        """DELETE-удаление одного автора."""
        return super().destroy(request, *args, **kwargs)

    @action(detail=False, methods=['delete'], url_path='batch')
    def batch_delete(self, request):
        """Массовое удаление авторов через параметр ids в запросе."""
        ids = request.query_params.get('ids')
        if not ids:
            return Response(
                {'error': 'ids parameter required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        ids_list = [int(pk) for pk in ids.split(',')]
        self.queryset.filter(pk__in=ids_list).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class BookViewSet(viewsets.ModelViewSet):
    """Представление для работы с книгами.
    
    Поддерживает все CRUD-операции, включая массовые создание, обновление,
    удаление. GET-запросы кешируются. Можно фильтровать по автору и названию.
    """
    serializer_class = BookSerializer
    queryset = Book.objects.all()
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        """Фильтрация книг по `author_id` и `title`."""
        qs = super().get_queryset()
        author_id = self.request.query_params.get('author_id')
        title = self.request.query_params.get('title')
        if author_id:
            qs = qs.filter(author_id=author_id)
        if title:
            qs = qs.filter(title__icontains=title)
        return qs

    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @cache_response(60 * 15)
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    def create(self, request, *args, **kwargs):
        """POST-создание одной или нескольких книг."""
        many = isinstance(request.data, list)
        serializer = self.get_serializer(data=request.data, many=many)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def update(self, request, *args, **kwargs):
        """PUT-обновление одной книги или списка (каждый объект требует `id`)."""
        many = isinstance(request.data, list)
        if many:
            instances = [Book.objects.get(pk=item['id']) for item in request.data]
            serializer = self.get_serializer(instances, data=request.data, many=True)
        else:
            instance = self.get_object()
            serializer = self.get_serializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)

    def partial_update(self, request, *args, **kwargs):
        """PATCH-частичное обновление одной или нескольких книг."""
        many = isinstance(request.data, list)
        if many:
            instances = [Book.objects.get(pk=item['id']) for item in request.data]
            serializer = self.get_serializer(instances, data=request.data, partial=True, many=True)
        else:
            instance = self.get_object()
            serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)

    def destroy(self, request, *args, **kwargs):
        """DELETE-удаление одной книги."""
        return super().destroy(request, *args, **kwargs)

    @action(detail=False, methods=['delete'], url_path='batch')
    def batch_delete(self, request):
        """Массовое удаление книг через параметр ids в запросе."""
        ids = request.query_params.get('ids')
        if not ids:
            return Response({'error': 'ids parameter required'}, status=400)
        ids_list = [int(pk) for pk in ids.split(',')]
        self.queryset.filter(pk__in=ids_list).delete()
        return Response(status=204)


class CommentViewSet(viewsets.ModelViewSet):
    """Представление для работы с комментариями.
    
    Поддерживает все CRUD-операции с массовыми действиями.
    GET-запросы кешируются, фильтрация по `book_id`.
    Создание доступно всем (анонимам), редактирование и удаление — только авторизованным.
    """
    serializer_class = CommentSerializer
    queryset = Comment.objects.all()
    permission_classes = [CommentPermission]

    def get_queryset(self):
        """Фильтрация комментариев по книге."""
        qs = super().get_queryset()
        book_id = self.request.query_params.get('book_id')
        if book_id:
            qs = qs.filter(book_id=book_id)
        return qs

    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @cache_response(60 * 15)
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    def create(self, request, *args, **kwargs):
        """POST-создание одного или нескольких комментариев."""
        many = isinstance(request.data, list)
        serializer = self.get_serializer(data=request.data, many=many)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def perform_create(self, serializer):
        """Сохраняет комментарий, подставляя авторизованного пользователя, если он есть."""
        user = self.request.user if self.request.user.is_authenticated else None
        serializer.save(user=user)

    def update(self, request, *args, **kwargs):
        """PUT-обновление одного комментария или списка (каждый объект требует `id`)."""
        many = isinstance(request.data, list)
        if many:
            instances = [Comment.objects.get(pk=item['id']) for item in request.data]
            serializer = self.get_serializer(instances, data=request.data, many=True)
        else:
            instance = self.get_object()
            serializer = self.get_serializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)

    def partial_update(self, request, *args, **kwargs):
        """PATCH-частичное обновление одного или нескольких комментариев."""
        many = isinstance(request.data, list)
        if many:
            instances = [Comment.objects.get(pk=item['id']) for item in request.data]
            serializer = self.get_serializer(instances, data=request.data, partial=True, many=True)
        else:
            instance = self.get_object()
            serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)

    def destroy(self, request, *args, **kwargs):
        """DELETE-удаление одного комментария."""
        return super().destroy(request, *args, **kwargs)

    @action(detail=False, methods=['delete'], url_path='batch')
    def batch_delete(self, request):
        """Массовое удаление комментариев через параметр ids в запросе."""
        ids = request.query_params.get('ids')
        if not ids:
            return Response({'error': 'Parameter "ids" is required'}, status=status.HTTP_400_BAD_REQUEST)
        ids_list = [int(pk) for pk in ids.split(',')]
        deleted, _ = self.queryset.filter(pk__in=ids_list).delete()
        return Response({'deleted': deleted}, status=status.HTTP_204_NO_CONTENT)