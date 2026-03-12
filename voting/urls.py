from django.urls import path

from .views import (
    ElectionDetailAPIView,
    ElectionListAPIView,
    ElectionResultsAPIView,
    VoteCreateAPIView,
)

urlpatterns = [
    path('elections/', ElectionListAPIView.as_view(), name='elections-list'),
    path('elections/<int:pk>/', ElectionDetailAPIView.as_view(), name='elections-detail'),
    path('votes/', VoteCreateAPIView.as_view(), name='vote-create'),
    path('results/<int:election_id>/', ElectionResultsAPIView.as_view(), name='election-results'),
]
