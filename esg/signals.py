"""
Signal handlers that keep DepartmentScore in sync with the underlying
operational data (environmental goals, CSR participation, compliance
issues). Whenever one of those changes, the affected department's E/S/G
scores are recalculated so dashboards and reports stay accurate without
needing a manual "recalculate" step.
"""
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

from .models import (
    Department, EnvironmentalGoal, EmployeeParticipation, ComplianceIssue,
    DepartmentScore, CSRActivity,
)


def _recalc(department):
    if department is not None:
        DepartmentScore.recalculate_for_department(department)


@receiver(post_save, sender=Department)
def on_department_created(sender, instance, created, **kwargs):
    if created:
        _recalc(instance)


@receiver(post_save, sender=EnvironmentalGoal)
@receiver(post_delete, sender=EnvironmentalGoal)
def on_environmental_goal_change(sender, instance, **kwargs):
    _recalc(instance.department)


@receiver(post_save, sender=EmployeeParticipation)
@receiver(post_delete, sender=EmployeeParticipation)
def on_employee_participation_change(sender, instance, **kwargs):
    try:
        _recalc(instance.activity.department)
    except CSRActivity.DoesNotExist:
        pass


@receiver(post_save, sender=ComplianceIssue)
@receiver(post_delete, sender=ComplianceIssue)
def on_compliance_issue_change(sender, instance, **kwargs):
    _recalc(instance.department)
