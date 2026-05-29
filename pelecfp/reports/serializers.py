from rest_framework import serializers
from .models import Report, Vote, Comment
from accounts.serializers import UserSerializer

class VoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vote
        fields = ['id', 'user', 'created_at']

class CommentSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.username', read_only=True)
    
    class Meta:
        model = Comment
        fields = ['id', 'author_name', 'content', 'created_at', 'is_system_notification']

class ReportSerializer(serializers.ModelSerializer):
    # Use MethodField to safely handle AnonymousUser and Anonymous Submissions
    submitter = serializers.SerializerMethodField()
    vote_count = serializers.IntegerField(source='upvote_count', read_only=True)
    has_voted = serializers.SerializerMethodField()

    class Meta:
        model = Report
        fields = [
            'id', 'title', 'description', 'category', 'location', 
            'status', 'priority', 'is_anonymous', 'submitter', 
            'vote_count', 'has_voted', 'created_at', 'resolved_at'
        ]

    def get_submitter(self, obj):
        # 1. If the report is marked anonymous, hide the user details (Wireframe 4)
        if obj.is_anonymous:
            return {"username": "Anonymous Student", "role": "student"}
        
        # 2. If submitter is not a valid user, return safe fallback
        if not obj.submitter or not hasattr(obj.submitter, 'id'):
            return {"username": "Unknown", "role": "unknown"}
            
        # 3. Otherwise return the full user object
        return UserSerializer(obj.submitter).data

    def get_has_voted(self, obj):
        request = self.context.get('request')
        # Only check votes if the user is actually logged in (Fixes AnonymousUser crash)
        if request and request.user.is_authenticated:
            return Vote.objects.filter(report=obj, user=request.user).exists()
        return False