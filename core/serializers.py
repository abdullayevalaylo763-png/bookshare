from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from .models import Book, ExchangeRequest, Notification, User

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    class Meta:
        model = User
        fields = ["id", "username", "email", "password"]
    def validate(self, data):
        validate_password(data["password"], User(username=data["username"], email=data["email"]))
        return data
    def create(self, data):
        return User.objects.create_user(**data)

class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email", "bio", "location", "avatar"]

class PublicUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "bio", "location", "avatar", "last_login"]

class BookSerializer(serializers.ModelSerializer):
    owner = PublicUserSerializer(read_only=True)
    class Meta:
        model = Book
        fields = "__all__"
    def validate_status(self, value):
        if value not in ("available", "unavailable"):
            raise serializers.ValidationError("This status is set by the exchange process.")
        return value

class ExchangeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExchangeRequest
        fields = "__all__"
        read_only_fields = ["requester", "status", "requester_confirmed", "owner_confirmed"]

class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ["id", "message", "is_read", "created_at"]
        read_only_fields = ["message"]
