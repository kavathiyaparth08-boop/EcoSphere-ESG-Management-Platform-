from django.core.management.base import BaseCommand
from django.utils import timezone

from esg.models import ComplianceIssue, Notification


class Command(BaseCommand):
    help = (
        'Finds Compliance Issues that are open/in-progress and past their '
        'due date, notifies each issue owner once, and marks them as flagged.'
    )

    def handle(self, *args, **options):
        today = timezone.now().date()
        overdue_issues = ComplianceIssue.objects.filter(
            status__in=['open', 'in_progress'],
            due_date__lt=today,
            overdue_notified=False,
        ).select_related('owner', 'department')

        count = 0
        for issue in overdue_issues:
            Notification.objects.create(
                recipient=issue.owner,
                title='Compliance Issue Overdue',
                message=(
                    f'"{issue.title}" ({issue.get_severity_display()}) in '
                    f'{issue.department.name} was due on {issue.due_date} and is still {issue.get_status_display()}.'
                ),
                notification_type='compliance'
            )
            issue.overdue_notified = True
            issue.save(update_fields=['overdue_notified'])
            count += 1

        self.stdout.write(self.style.SUCCESS(f'Flagged {count} overdue compliance issue(s).'))
