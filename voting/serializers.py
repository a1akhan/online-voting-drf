from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework import serializers

from .models import Candidate, Election, Vote


class CandidateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Candidate
        fields = ['id', 'full_name', 'program', 'photo']


class ElectionListSerializer(serializers.ModelSerializer):
    candidates_count = serializers.IntegerField(source='candidates.count', read_only=True)
    is_open = serializers.BooleanField(read_only=True)

    class Meta:
        model = Election
        fields = [
            'id', 'title', 'description', 'start_date', 'end_date',
            'is_active', 'is_open', 'candidates_count'
        ]


class ElectionDetailSerializer(serializers.ModelSerializer):
    candidates = CandidateSerializer(many=True, read_only=True)
    is_open = serializers.BooleanField(read_only=True)

    class Meta:
        model = Election
        fields = [
            'id', 'title', 'description', 'start_date', 'end_date',
            'is_active', 'is_open', 'candidates'
        ]


class VoteCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vote
        fields = ['election', 'candidate']

    def validate(self, attrs):
        request = self.context['request']
        user = request.user
        election = attrs['election']
        candidate = attrs['candidate']
        now = timezone.now()

        if not user or not user.is_authenticated:
            raise serializers.ValidationError('Требуется авторизация.')

        if not election.is_active:
            raise serializers.ValidationError('Голосование неактивно.')

        if not (election.start_date <= now <= election.end_date):
            raise serializers.ValidationError('Сейчас голосование недоступно.')

        if candidate.election_id != election.id:
            raise serializers.ValidationError('Кандидат не относится к этим выборам.')

        if Vote.objects.filter(user=user, election=election).exists():
            raise serializers.ValidationError('Вы уже голосовали в этих выборах.')

        return attrs

    def create(self, validated_data):
        user = self.context['request'].user
        try:
            with transaction.atomic():
                return Vote.objects.create(user=user, **validated_data)
        except IntegrityError:
            raise serializers.ValidationError('Вы уже голосовали в этих выборах.')
