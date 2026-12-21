import django_filters
from django.db.models import Count, Q
from rest_framework import filters, generics, mixins, permissions, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from . import services
from .models import Book, ExchangeRequest, User
from .serializers import *

class OwnerOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, book):
        return request.method in permissions.SAFE_METHODS or book.owner == request.user or request.user.is_staff

class BookFilter(django_filters.FilterSet):
    author = django_filters.CharFilter(lookup_expr="icontains")
    category = django_filters.CharFilter(lookup_expr="iexact")
    language = django_filters.CharFilter(lookup_expr="iexact")
    location = django_filters.CharFilter(field_name="owner__location", lookup_expr="icontains")
    class Meta:
        model = Book
        fields = ["condition", "status", "owner"]

class BookViewSet(viewsets.ModelViewSet):
    serializer_class = BookSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, OwnerOrReadOnly]
    filter_backends = [django_filters.rest_framework.DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = BookFilter
    search_fields = ["title", "author", "isbn", "category"]
    ordering_fields = ["created_at", "popularity"]
    def get_queryset(self):
        return Book.objects.select_related("owner").annotate(popularity=Count("requests")).order_by("-created_at", "-id")
    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)
    def check_editable(self, book):
        if book.status in ("reserved", "exchanged"):
            raise ValidationError("Reserved or exchanged books can't be changed.")
    def perform_update(self, serializer):
        self.check_editable(serializer.instance)
        serializer.save()
    def perform_destroy(self, book):
        self.check_editable(book)
        if book.requests.exists() or book.offers.exists():
            raise ValidationError("This book has exchange history. Mark it unavailable instead.")
        book.delete()

class ExchangeViewSet(mixins.CreateModelMixin, viewsets.ReadOnlyModelViewSet):
    serializer_class = ExchangeSerializer
    def get_queryset(self):
        u = self.request.user
        return ExchangeRequest.objects.filter(Q(requester=u) | Q(requested_book__owner=u))
    def perform_create(self, serializer):
        serializer.instance = services.create_request(self.request.user, **serializer.validated_data)
    def run(self, name):
        ex = services.act(self.get_object().pk, self.request.user, name)
        return Response(self.get_serializer(ex).data)
    @action(detail=True, methods=["post"])
    def accept(self, request, pk=None): return self.run("accept")
    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None): return self.run("reject")
    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None): return self.run("cancel")
    @action(detail=True, methods=["post"])
    def confirm(self, request, pk=None): return self.run("confirm")

class NotificationViewSet(mixins.UpdateModelMixin, mixins.ListModelMixin, viewsets.GenericViewSet):
    serializer_class = NotificationSerializer
    def get_queryset(self):
        return self.request.user.notifications.all()

class Register(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

class Me(generics.RetrieveUpdateAPIView):
    serializer_class = ProfileSerializer
    def get_object(self): return self.request.user

class PublicProfile(generics.RetrieveAPIView):
    queryset = User.objects.filter(is_active=True)
    serializer_class = PublicUserSerializer
    permission_classes = [permissions.AllowAny]
