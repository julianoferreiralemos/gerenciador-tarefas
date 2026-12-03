from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Task


class TaskAPITests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        users = get_user_model().objects
        cls.alice = users.create_user(username="alice", password="alice-test-password")
        cls.bob = users.create_user(username="bob", password="bob-test-password")

    def setUp(self):
        self.list_url = reverse("tasks-list")

    def authenticate(self, user):
        self.client.force_authenticate(user=user)

    def test_list_requires_authentication(self):
        self.assertEqual(
            self.client.get(self.list_url).status_code, status.HTTP_401_UNAUTHORIZED
        )

    def test_create_read_update_and_delete_task(self):
        self.authenticate(self.alice)
        created = self.client.post(self.list_url, {"title": "Organizar a API"}, format="json")
        self.assertEqual(created.status_code, status.HTTP_201_CREATED)
        task_id = created.data["id"]
        self.assertEqual(Task.objects.get(pk=task_id).user, self.alice)

        detail_url = reverse("tasks-detail", args=[task_id])
        detail = self.client.get(detail_url)
        self.assertEqual(detail.status_code, status.HTTP_200_OK)
        self.assertEqual(detail.data["title"], "Organizar a API")

        updated = self.client.patch(detail_url, {"completed": True}, format="json")
        self.assertEqual(updated.status_code, status.HTTP_200_OK)
        self.assertTrue(Task.objects.get(pk=task_id).completed)

        self.assertEqual(self.client.delete(detail_url).status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Task.objects.filter(pk=task_id).exists())

    def test_users_only_list_and_access_their_own_tasks(self):
        own = Task.objects.create(user=self.alice, title="Minha tarefa")
        other = Task.objects.create(user=self.bob, title="Outra tarefa")
        self.authenticate(self.alice)

        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([task["id"] for task in response.data["results"]], [own.pk])
        self.assertEqual(
            self.client.get(reverse("tasks-detail", args=[other.pk])).status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_search_and_completed_filter_can_be_combined(self):
        result = Task.objects.create(user=self.alice, title="Revisar API", completed=True)
        Task.objects.create(user=self.alice, title="Revisar API", completed=False)
        Task.objects.create(user=self.alice, title="Ler documentação", completed=True)
        self.authenticate(self.alice)

        response = self.client.get(self.list_url, {"search": "api", "completed": "true"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([task["id"] for task in response.data["results"]], [result.pk])

    def test_canonical_and_legacy_list_routes(self):
        self.assertEqual(self.list_url, "/api/tasks/")
        self.authenticate(self.alice)
        legacy = reverse("legacy-tasks:tasks-list")
        self.assertEqual(legacy, "/api/tasks/tasks/")
        self.assertEqual(self.client.get(legacy).status_code, status.HTTP_200_OK)
