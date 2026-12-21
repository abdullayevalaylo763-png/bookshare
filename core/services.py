"""Exchange state changes. Rows are locked so one book can't be promised twice."""
from django.db import transaction
from django.db.models import Q
from rest_framework.exceptions import PermissionDenied, ValidationError
from .models import Book, ExchangeRequest, Notification

def notify(user, message):
    Notification.objects.create(user=user, message=message[:300])

def lock_books(*ids):
    return {b.pk: b for b in Book.objects.select_for_update().filter(pk__in=ids).order_by("pk")}

@transaction.atomic
def create_request(user, requested_book, offered_book):
    books = lock_books(requested_book.pk, offered_book.pk)
    wanted, offered = books[requested_book.pk], books[offered_book.pk]
    if wanted.owner_id == user.pk or offered.owner_id != user.pk:
        raise ValidationError("Request another reader's book and offer one of your own.")
    if wanted.status != "available" or offered.status != "available":
        raise ValidationError("Both books must be available.")
    if ExchangeRequest.objects.filter(requested_book=wanted, offered_book=offered, status="pending").exists():
        raise ValidationError("You already sent this request.")
    ex = ExchangeRequest.objects.create(requester=user, requested_book=wanted, offered_book=offered)
    notify(wanted.owner, f"{user.username} wants to exchange for {wanted.title}.")
    return ex

@transaction.atomic
def act(pk, user, action):
    ex = ExchangeRequest.objects.select_for_update().get(pk=pk)
    books = lock_books(ex.requested_book_id, ex.offered_book_id)
    owner = books[ex.requested_book_id].owner
    is_owner = user.pk == owner.pk
    if not is_owner and user.pk != ex.requester_id:
        raise PermissionDenied()
    required = {"accept": ["pending"], "reject": ["pending"], "cancel": ["pending", "accepted"], "confirm": ["accepted"]}
    if ex.status not in required[action]:
        raise ValidationError(f"Cannot {action} a {ex.status} exchange.")
    if action in ("accept", "reject") and not is_owner:
        raise PermissionDenied("Only the book owner can do this.")
    if action == "cancel" and ex.status == "pending" and is_owner:
        raise ValidationError("Reject the request instead.")
    book_status = None
    if action == "accept":
        if any(b.status != "available" for b in books.values()):
            raise ValidationError("A book is no longer available.")
        ex.status, book_status = "accepted", "reserved"
        others = ExchangeRequest.objects.filter(
            Q(requested_book__in=books) | Q(offered_book__in=books), status="pending").exclude(pk=ex.pk)
        for other in others:
            notify(other.requester, "A request was closed because a book is no longer available.")
        others.update(status="rejected")
    elif action == "reject":
        ex.status = "rejected"
    elif action == "cancel":
        if ex.status == "accepted":
            book_status = "available"
        ex.status = "cancelled"
    else:
        setattr(ex, "owner_confirmed" if is_owner else "requester_confirmed", True)
        if ex.owner_confirmed and ex.requester_confirmed:
            ex.status, book_status = "completed", "exchanged"
    if book_status:
        Book.objects.filter(pk__in=books).update(status=book_status)
    ex.save()
    notify(ex.requester if is_owner else owner, f"Exchange #{ex.pk}: {action} by {user.username}.")
    return ex
