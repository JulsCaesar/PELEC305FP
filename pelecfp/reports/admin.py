from django.contrib import admin
from .models import Report, Vote, Comment

@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'category', 'status', 'priority', 'upvote_count', 'created_at')
    list_filter = ('status', 'priority', 'category')
    search_fields = ('title', 'description')
    readonly_fields = ('created_at', 'updated_at')

@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):
    list_display = ('report', 'user', 'created_at')

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('report', 'author', 'created_at')

    