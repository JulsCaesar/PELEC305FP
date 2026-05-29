import csv
from django.http import HttpResponse
from .models import Report
from rest_framework.permissions import IsAuthenticated
from accounts.permissions import IsAdminUser

def export_reports_csv(request):
    """
    Exports reports to CSV
    GET /api/reports/export/
    """
    # Only admins can export
    if not request.user.is_authenticated or request.user.role not in ['admin', 'staff']:
        return HttpResponse("Unauthorized", status=401)
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="campus_reports.csv"'
    
    writer = csv.writer(response)
    # Header row
    writer.writerow([
        'ID', 'Title', 'Category', 'Location', 'Status', 
        'Priority', 'Upvotes', 'Credibility Score', 'Created At', 'Resolved At'
    ])
    
    # Get reports (you can add filters here if needed)
    reports = Report.objects.all().order_by('-created_at')
    
    for report in reports:
        credibility = report.submitter.credibility_score if report.submitter and not report.is_anonymous else 'N/A'
        writer.writerow([
            report.id,
            report.title,
            report.category,
            report.location,
            report.status,
            report.priority,
            report.upvote_count,
            credibility,
            report.created_at,
            report.resolved_at or ''
        ])
    
    return response