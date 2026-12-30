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

    def test_idor_prevention_cannot_create_endpoint_or_note_on_others_project(self):
        self.client.force_authenticate(user=self.user2)

        endpoint_resp = self.client.post(
            '/api/endpoints/',
            {
                'project': self.project1.id,
                'title': 'Unauthorized Endpoint',
                'method': 'GET',
                'path': 'secret/',
                'status': 'planned',
                'sample_response': {'ok': True},
            },
            format='json',
        )
        self.assertEqual(endpoint_resp.status_code, status.HTTP_400_BAD_REQUEST)

        note_resp = self.client.post(
            '/api/notes/',
            {
                'endpoint': self.endpoint1.id,
                'message': 'Unauthorized note',
            },
            format='json',
        )
        self.assertEqual(note_resp.status_code, status.HTTP_400_BAD_REQUEST)

    def test_team_member_can_view_project_and_create_endpoint_and_note(self):
        self.project1.members.add(self.user2)
        self.client.force_authenticate(user=self.user2)

        projects_resp = self.client.get('/api/projects/')
        self.assertEqual(projects_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(projects_resp.data), 1)
        self.assertEqual(projects_resp.data[0]['id'], self.project1.id)

        endpoint_resp = self.client.post(
            '/api/endpoints/',
            {
                'project': self.project1.id,
                'title': 'Member Endpoint',
                'method': 'POST',
                'path': 'orders/',
                'status': 'building',
                'sample_response': {'order_id': 42},
            },
            format='json',
        )
        self.assertEqual(endpoint_resp.status_code, status.HTTP_201_CREATED)

        note_resp = self.client.post(
            '/api/notes/',
            {
                'endpoint': endpoint_resp.data['id'],
                'message': 'Added by team member',
            },
            format='json',
        )
        self.assertEqual(note_resp.status_code, status.HTTP_201_CREATED)

    def test_nested_key_removal_and_type_change_trigger_breaking_change(self):
        nested_endpoint = APIEndpoint.objects.create(
            project=self.project1,
            title='User Profile',
            method='GET',
            path='profile/',
            status='ready',
            sample_response={'id': 10, 'user': {'email': 'a@b.com', 'role': 'admin'}},
        )
        self.client.force_authenticate(user=self.user1)

        # Remove nested key 'user.role'
        resp_removed = self.client.patch(
            f'/api/endpoints/{nested_endpoint.id}/',
            {'sample_response': {'id': 10, 'user': {'email': 'a@b.com'}}},
            format='json',
        )
        self.assertEqual(resp_removed.status_code, status.HTTP_200_OK)
        self.assertTrue(resp_removed.data['has_breaking_change'])
        self.assertIn('user.role', resp_removed.data['breaking_change_warning'])

        # Change field type 'id': int -> str
        resp_type = self.client.patch(
            f'/api/endpoints/{nested_endpoint.id}/',
            {'sample_response': {'id': '10', 'user': {'email': 'a@b.com'}}},
            format='json',
        )
        self.assertEqual(resp_type.status_code, status.HTTP_200_OK)
        self.assertTrue(resp_type.data['has_breaking_change'])
        self.assertIn('int -> str', resp_type.data['breaking_change_warning'])
