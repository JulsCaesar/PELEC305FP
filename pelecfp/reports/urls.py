from django.urls import path
from .views import (
    ReportListCreateView, ReportDetailView, VoteView, 
    CommentListCreateView, AdminStatsView
)
from .export import export_reports_csv

urlpatterns = [
    path('reports/', ReportListCreateView.as_view(), name='report-list-create'),
    path('reports/export/', export_reports_csv, name='export-reports'),
    path('reports/<int:pk>/', ReportDetailView.as_view(), name='report-detail'),
    path('reports/<int:report_id>/vote/', VoteView.as_view(), name='report-vote'),
    path('reports/<int:report_id>/comments/', CommentListCreateView.as_view(), name='report-comments'),
    path('admin/stats/', AdminStatsView.as_view(), name='admin-stats'),
]