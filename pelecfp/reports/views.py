from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Report, Vote, Comment
from .serializers import ReportSerializer, CommentSerializer
from accounts.permissions import IsAdminUser
from django.db.models import Count, Q
from django.utils import timezone

# --- 1. Reports List & Create ---
from rest_framework import generics, permissions, filters
from rest_framework.pagination import PageNumberPagination
from django_filters.rest_framework import DjangoFilterBackend

class StandardResultsSetPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 50

class ReportListCreateView(generics.ListCreateAPIView):
    serializer_class = ReportSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    
    # Enable search and filtering
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'status', 'priority']
    search_fields = ['title', 'description', 'location']
    ordering_fields = ['created_at', 'upvote_count', 'priority']
    ordering = ['-created_at']
    
    # Enable pagination
    pagination_class = StandardResultsSetPagination
    
    def get_queryset(self):
        queryset = Report.objects.all()
        # Optional: Filter by anonymous for privacy
        if self.request.user.is_authenticated and self.request.user.role not in ['admin', 'staff']:
            # Students can only see reports that are not anonymous or are their own
            queryset = queryset.filter(
                is_anonymous=False
            ) | queryset.filter(submitter=self.request.user)
        return queryset

    def perform_create(self, serializer):
        serializer.save(submitter=self.request.user)

# --- 2. Report Details & Status Workflow ---
class ReportDetailView(generics.RetrieveUpdateAPIView):
    queryset = Report.objects.all()
    serializer_class = ReportSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_update(self, serializer):
        report = self.get_object()
        old_status = report.status
        new_status = self.request.data.get('status')
        
        # Handle status change
        if new_status and new_status != old_status:
            report.update_submitter_credibility(new_status)
            if new_status == 'resolved':
                serializer.save(resolved_at=timezone.now())
            else:
                serializer.save(resolved_at=None)
        else:
            serializer.save()

# --- 3. Voting (Optimized with F() to prevent race conditions) ---
class VoteView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, report_id):
        report = generics.get_object_or_404(Report, id=report_id)
        existing_vote = Vote.objects.filter(user=request.user, report=report).first()

        if existing_vote:
            existing_vote.delete()
            report.upvote_count = F('upvote_count') - 1
            report.save()
            return Response({'status': 'Vote removed', 'current_votes': report.upvote_count - 1})
        else:
            Vote.objects.create(user=request.user, report=report)
            report.upvote_count = F('upvote_count') + 1
            report.save()
            # Check if priority should escalate
            report.refresh_from_db()
            if report.upvote_count >= 50 and report.priority != 'high':
                report.priority = 'high'
                report.save()
            return Response({'status': 'Vote added', 'current_votes': report.upvote_count})

# --- 4. Comments & Updates ---
class CommentListCreateView(generics.ListCreateAPIView):
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        return Comment.objects.filter(report_id=self.kwargs['report_id'])

    def perform_create(self, serializer):
        is_admin = self.request.user.role in ['admin', 'staff']
        # Only admins can post system notifications
        is_system = self.request.data.get('is_system_notification', False) and is_admin
        serializer.save(report_id=self.kwargs['report_id'], author=self.request.user, is_system_notification=is_system)

# --- 5. Admin Stats (Wireframe 3) ---
class AdminStatsView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        today = timezone.now().date()
        stats = {
            'total_pending': Report.objects.filter(status='submitted').count(),
            'high_priority': Report.objects.filter(priority='high', status__in=['submitted', 'reviewing']).count(),
            'resolved_today': Report.objects.filter(status='resolved', resolved_at__date=today).count(),
            'active_reports': Report.objects.exclude(status='resolved').count()
        }
        return Response(stats)