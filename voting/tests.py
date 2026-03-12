from datetime import timedelta

from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Candidate, Election, Vote


class VotingAPITestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='user1', password='testpass123')
        self.user2 = User.objects.create_user(username='user2', password='testpass123')

        self.election = Election.objects.create(
            title='Выборы председателя',
            description='Учебное голосование',
            start_date=timezone.now() - timedelta(hours=1),
            end_date=timezone.now() + timedelta(days=1),
            is_active=True,
        )

        self.candidate1 = Candidate.objects.create(
            election=self.election,
            full_name='Иван Иванов',
            program='Программа 1',
        )
        self.candidate2 = Candidate.objects.create(
            election=self.election,
            full_name='Пётр Петров',
            program='Программа 2',
        )

    def test_get_elections_list(self):
        url = reverse('elections-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_authenticated_user_can_vote_once(self):
        token_response = self.client.post(reverse('token_obtain_pair'), {
            'username': 'user1',
            'password': 'testpass123',
        }, format='json')
        token = token_response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

        response = self.client.post(reverse('vote-create'), {
            'election': self.election.id,
            'candidate': self.candidate1.id,
        }, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Vote.objects.count(), 1)

    def test_user_cannot_vote_twice_in_same_election(self):
        token_response = self.client.post(reverse('token_obtain_pair'), {
            'username': 'user1',
            'password': 'testpass123',
        }, format='json')
        token = token_response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

        first_response = self.client.post(reverse('vote-create'), {
            'election': self.election.id,
            'candidate': self.candidate1.id,
        }, format='json')
        second_response = self.client.post(reverse('vote-create'), {
            'election': self.election.id,
            'candidate': self.candidate2.id,
        }, format='json')

        self.assertEqual(first_response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(second_response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Vote.objects.count(), 1)

    def test_unauthorized_user_cannot_vote(self):
        response = self.client.post(reverse('vote-create'), {
            'election': self.election.id,
            'candidate': self.candidate1.id,
        }, format='json')

        self.assertIn(response.status_code, [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN])
        self.assertEqual(Vote.objects.count(), 0)

    def test_results_endpoint(self):
        Vote.objects.create(user=self.user, election=self.election, candidate=self.candidate1)
        Vote.objects.create(user=self.user2, election=self.election, candidate=self.candidate2)

        response = self.client.get(reverse('election-results', kwargs={'election_id': self.election.id}))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total_votes'], 2)
        self.assertEqual(len(response.data['results']), 2)
