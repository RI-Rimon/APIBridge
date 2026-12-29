from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from rest_framework import status
from .models import Project, APIEndpoint


class APIBridgeTests(APITestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username='user1', password='password123')
        self.user2 = User.objects.create_user(username='user2', password='password123')
        self.project1 = Project.objects.create(name='Project One', slug='proj-one', owner=self.user1)
        self.endpoint1 = APIEndpoint.objects.create(
            project=self.project1,
            title='Get Items',
            method='GET',
            path='items/',
            status='ready',
            sample_response={'id': 1, 'name': 'Item 1'}
        )

    def test_unauthenticated_cannot_access_projects(self):
        response = self.client.get('/api/projects/')
        self.assertIn(response.status_code, [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN])


    def test_user_cannot_see_others_projects(self):
        self.client.force_authenticate(user=self.user2)
        response = self.client.get('/api/projects/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)


    def test_mock_endpoint_works_without_auth(self):
        response = self.client.get('/mock/proj-one/items/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, {'id': 1, 'name': 'Item 1'})


    def test_breaking_change_warning_triggered(self):
        self.client.force_authenticate(user=self.user1)
        response = self.client.patch(
            f'/api/endpoints/{self.endpoint1.id}/',
            {'sample_response': {'id': 1}},
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['has_breaking_change'])
        self.assertIn('name', response.data['breaking_change_warning'])            