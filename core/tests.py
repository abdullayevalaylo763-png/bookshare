from rest_framework.test import APITestCase
from .models import Book, User

class ExchangeFlowTests(APITestCase):
    def setUp(self):
        self.a, self.b = [User.objects.create_user(n, f"{n}@x.com", "Str0ng-pass!9") for n in "ab"]
        self.mine, self.theirs = [Book.objects.create(owner=u, title=u.username, author="x",
            category="x", language="en", condition="good") for u in (self.a, self.b)]

    def post(self, user, url, data=None):
        self.client.force_authenticate(user)
        return self.client.post(url, data)

    def request(self):
        return self.post(self.a, "/api/exchanges/", {"requested_book": self.theirs.pk, "offered_book": self.mine.pk})

    def test_full_exchange(self):
        url = f"/api/exchanges/{self.request().data['id']}/"
        self.assertEqual(self.post(self.a, url + "accept/").status_code, 403)
        self.assertEqual(self.post(self.b, url + "accept/").data["status"], "accepted")
        self.assertEqual(self.post(self.a, url + "confirm/").data["status"], "accepted")
        self.assertEqual(self.post(self.b, url + "confirm/").data["status"], "completed")
        self.mine.refresh_from_db()
        self.assertEqual(self.mine.status, "exchanged")

    def test_cannot_offer_someone_elses_book(self):
        self.mine.owner = self.b
        self.mine.save()
        self.assertEqual(self.request().status_code, 400)

    def test_only_owner_edits(self):
        self.client.force_authenticate(self.a)
        r = self.client.patch(f"/api/books/{self.theirs.pk}/", {"title": "hijack"})
        self.assertEqual(r.status_code, 403)
