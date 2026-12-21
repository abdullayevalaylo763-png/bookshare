from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    email = models.EmailField(unique=True)
    bio = models.TextField(blank=True)
    location = models.CharField(max_length=100, blank=True)
    avatar = models.ImageField(upload_to="avatars/", blank=True)

class Book(models.Model):
    Condition = models.TextChoices("Condition", "new like_new good acceptable")
    Status = models.TextChoices("Status", "available reserved exchanged unavailable")
    owner = models.ForeignKey(User, models.CASCADE, related_name="books")
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    isbn = models.CharField(max_length=17, blank=True)
    cover = models.ImageField(upload_to="covers/", blank=True)
    category = models.CharField(max_length=80)
    publication_year = models.PositiveSmallIntegerField(null=True, blank=True)
    publisher = models.CharField(max_length=200, blank=True)
    language = models.CharField(max_length=40)
    condition = models.CharField(max_length=12, choices=Condition.choices)
    status = models.CharField(max_length=12, choices=Status.choices, default="available")
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["-created_at", "-id"]
    def __str__(self):
        return self.title

class ExchangeRequest(models.Model):
    Status = models.TextChoices("Status", "pending accepted rejected cancelled completed")
    requester = models.ForeignKey(User, models.CASCADE, related_name="sent_requests")
    requested_book = models.ForeignKey(Book, models.PROTECT, related_name="requests")
    offered_book = models.ForeignKey(Book, models.PROTECT, related_name="offers")
    status = models.CharField(max_length=10, choices=Status.choices, default="pending")
    requester_confirmed = models.BooleanField(default=False)
    owner_confirmed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["-created_at", "-id"]

class Notification(models.Model):
    user = models.ForeignKey(User, models.CASCADE, related_name="notifications")
    message = models.CharField(max_length=300)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["-created_at", "-id"]
