from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenBlacklistView, TokenObtainPairView, TokenRefreshView
from . import views
router = DefaultRouter()
router.register("books", views.BookViewSet, basename="book")
router.register("exchanges", views.ExchangeViewSet, basename="exchange")
router.register("notifications", views.NotificationViewSet, basename="notification")
urlpatterns = [
    path("auth/register/", views.Register.as_view()),
    path("auth/login/", TokenObtainPairView.as_view()),
    path("auth/refresh/", TokenRefreshView.as_view()),
    path("auth/logout/", TokenBlacklistView.as_view()),
    path("users/me/", views.Me.as_view()),
    path("users/<int:pk>/", views.PublicProfile.as_view()),
    path("", include(router.urls)),
]
