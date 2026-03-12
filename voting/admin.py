from django.contrib import admin

from .models import Candidate, Election, Vote


class CandidateInline(admin.TabularInline):
    model = Candidate
    extra = 1


@admin.register(Election)
class ElectionAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'start_date', 'end_date', 'is_active')
    list_filter = ('is_active', 'start_date', 'end_date')
    search_fields = ('title',)
    inlines = [CandidateInline]


@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = ('id', 'full_name', 'election')
    list_filter = ('election',)
    search_fields = ('full_name',)


@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'election', 'candidate', 'created_at')
    list_filter = ('election', 'candidate', 'created_at')
    search_fields = ('user__username', 'candidate__full_name', 'election__title')
