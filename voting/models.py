from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class Election(models.Model):
    title = models.CharField(max_length=255, verbose_name='Название выборов')
    description = models.TextField(blank=True, verbose_name='Описание')
    start_date = models.DateTimeField(verbose_name='Дата начала')
    end_date = models.DateTimeField(verbose_name='Дата окончания')
    is_active = models.BooleanField(default=True, verbose_name='Активно')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Выборы'
        verbose_name_plural = 'Выборы'

    def __str__(self):
        return self.title

    @property
    def is_open(self):
        now = timezone.now()
        return self.is_active and self.start_date <= now <= self.end_date


class Candidate(models.Model):
    election = models.ForeignKey(
        Election,
        on_delete=models.CASCADE,
        related_name='candidates',
        verbose_name='Выборы'
    )
    full_name = models.CharField(max_length=255, verbose_name='ФИО')
    program = models.TextField(blank=True, verbose_name='Программа')
    photo = models.ImageField(upload_to='candidates/', blank=True, null=True, verbose_name='Фото')

    class Meta:
        ordering = ['id']
        verbose_name = 'Кандидат'
        verbose_name_plural = 'Кандидаты'

    def __str__(self):
        return f'{self.full_name} ({self.election.title})'


class Vote(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='votes')
    election = models.ForeignKey(Election, on_delete=models.CASCADE, related_name='votes')
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE, related_name='votes')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Голос'
        verbose_name_plural = 'Голоса'
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'election'],
                name='unique_user_vote_per_election'
            )
        ]

    def __str__(self):
        return f'{self.user.username} -> {self.candidate.full_name}'

    def clean(self):
        if self.candidate.election_id != self.election_id:
            raise ValidationError('Кандидат не относится к указанным выборам.')

        if not self.election.is_active:
            raise ValidationError('Голосование неактивно.')

        now = timezone.now()
        if not (self.election.start_date <= now <= self.election.end_date):
            raise ValidationError('Голосование сейчас недоступно.')

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
