from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from .models import Service, Order

class OrderAccessTests(TestCase):
    def setUp(self):
        self.service = Service.objects.create(title="Окна", slug="okna", short_description="Окна", description="Описание", price_from=1000)
        self.user1 = User.objects.create_user(username="client1", password="StrongPass123!")
        self.user2 = User.objects.create_user(username="client2", password="StrongPass123!")
        Order.objects.create(customer=self.user1, service=self.service, name="Клиент 1", phone="+79990000000")
    def test_account_requires_login(self):
        response = self.client.get(reverse("account"))
        self.assertEqual(response.status_code, 302)
    def test_client_sees_only_own_orders(self):
        self.client.login(username="client2", password="StrongPass123!")
        response = self.client.get(reverse("account"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["orders"]), 0)
