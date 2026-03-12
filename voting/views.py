from django.db.models import Count
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Candidate, Election
from .serializers import ElectionDetailSerializer, ElectionListSerializer, VoteCreateSerializer


class ElectionListAPIView(generics.ListAPIView):
    queryset = Election.objects.all()
    serializer_class = ElectionListSerializer
    permission_classes = [AllowAny]


class ElectionDetailAPIView(generics.RetrieveAPIView):
    queryset = Election.objects.prefetch_related('candidates')
    serializer_class = ElectionDetailSerializer
    permission_classes = [AllowAny]


class VoteCreateAPIView(generics.CreateAPIView):
    serializer_class = VoteCreateSerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({'message': 'Ваш голос успешно принят'}, status=status.HTTP_201_CREATED)


class ElectionResultsAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, election_id):
        election = get_object_or_404(Election, id=election_id)

        candidates = Candidate.objects.filter(election=election).annotate(
            votes_count=Count('votes')
        ).order_by('-votes_count', 'full_name')

        results = []
        total_votes = 0
        for candidate in candidates:
            results.append({
                'candidate_id': candidate.id,
                'candidate': candidate.full_name,
                'votes_count': candidate.votes_count,
            })
            total_votes += candidate.votes_count

        return Response({
            'election_id': election.id,
            'election': election.title,
            'total_votes': total_votes,
            'results': results,
        })
