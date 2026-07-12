from django.contrib import admin
from .models import (
    Department, Category, EmissionFactor, ProductESGProfile, EnvironmentalGoal,
    ESGPolicy, Badge, Reward, CarbonTransaction, CSRActivity, EmployeeParticipation,
    Challenge, ChallengeParticipation, PolicyAcknowledgement, Audit, ComplianceIssue,
    DepartmentScore, EmployeeProfile, EmployeeBadge, RewardRedemption,
    ESGConfiguration, Notification
)


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'head', 'employee_count', 'status', 'parent_department']
    list_filter = ['status']
    search_fields = ['name', 'code', 'head']


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'type', 'status']
    list_filter = ['type', 'status']


@admin.register(EmissionFactor)
class EmissionFactorAdmin(admin.ModelAdmin):
    list_display = ['name', 'factor_value', 'unit', 'status']
    list_filter = ['status']
    search_fields = ['name']


@admin.register(ProductESGProfile)
class ProductESGProfileAdmin(admin.ModelAdmin):
    list_display = ['name', 'carbon_footprint', 'sustainability_rating', 'recyclable', 'status']
    list_filter = ['sustainability_rating', 'recyclable', 'organic', 'fair_trade', 'status']


@admin.register(EnvironmentalGoal)
class EnvironmentalGoalAdmin(admin.ModelAdmin):
    list_display = ['name', 'department', 'target_co2', 'current_co2', 'progress_percentage', 'deadline', 'status']
    list_filter = ['status', 'department']
    search_fields = ['name']


@admin.register(ESGPolicy)
class ESGPolicyAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'version', 'effective_date', 'status']
    list_filter = ['category', 'status']
    search_fields = ['title']


@admin.register(Badge)
class BadgeAdmin(admin.ModelAdmin):
    list_display = ['name', 'points_required', 'challenges_required', 'status']
    list_filter = ['status']


@admin.register(Reward)
class RewardAdmin(admin.ModelAdmin):
    list_display = ['name', 'points_required', 'stock', 'status', 'is_available']
    list_filter = ['status']


@admin.register(CarbonTransaction)
class CarbonTransactionAdmin(admin.ModelAdmin):
    list_display = ['transaction_id', 'source_type', 'department', 'total_emission', 'transaction_date', 'is_auto_calculated']
    list_filter = ['source_type', 'is_auto_calculated', 'transaction_date']
    search_fields = ['transaction_id']


@admin.register(CSRActivity)
class CSRActivityAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'department', 'points', 'participant_count', 'status']
    list_filter = ['status', 'category', 'department']
    search_fields = ['title']


@admin.register(EmployeeParticipation)
class EmployeeParticipationAdmin(admin.ModelAdmin):
    list_display = ['employee', 'activity', 'approval_status', 'points_earned', 'created_at']
    list_filter = ['approval_status']
    search_fields = ['employee__username', 'activity__title']


@admin.register(Challenge)
class ChallengeAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'xp_reward', 'difficulty', 'deadline', 'status']
    list_filter = ['status', 'difficulty', 'category']
    search_fields = ['title']


@admin.register(ChallengeParticipation)
class ChallengeParticipationAdmin(admin.ModelAdmin):
    list_display = ['challenge', 'employee', 'progress', 'status', 'xp_awarded']
    list_filter = ['status']


@admin.register(Audit)
class AuditAdmin(admin.ModelAdmin):
    list_display = ['title', 'department', 'auditor', 'audit_date', 'status', 'issue_count']
    list_filter = ['status', 'department']


@admin.register(ComplianceIssue)
class ComplianceIssueAdmin(admin.ModelAdmin):
    list_display = ['title', 'severity', 'department', 'owner', 'due_date', 'status', 'is_overdue']
    list_filter = ['severity', 'status', 'department']
    search_fields = ['title']


@admin.register(DepartmentScore)
class DepartmentScoreAdmin(admin.ModelAdmin):
    list_display = ['department', 'environmental_score', 'social_score', 'governance_score', 'total_score']
    ordering = ['-total_score']


@admin.register(EmployeeProfile)
class EmployeeProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'employee_id', 'department', 'total_xp', 'total_points', 'is_department_head']
    list_filter = ['is_department_head', 'department']
    search_fields = ['user__username', 'user__first_name', 'user__last_name', 'employee_id']


@admin.register(EmployeeBadge)
class EmployeeBadgeAdmin(admin.ModelAdmin):
    list_display = ['employee', 'badge', 'earned_at']
    list_filter = ['badge']


@admin.register(RewardRedemption)
class RewardRedemptionAdmin(admin.ModelAdmin):
    list_display = ['employee', 'reward', 'points_used', 'status', 'requested_at']
    list_filter = ['status']


@admin.register(ESGConfiguration)
class ESGConfigurationAdmin(admin.ModelAdmin):
    list_display = ['organization_name', 'auto_emission_calculation', 'require_evidence_csr', 'auto_award_badges']


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['recipient', 'title', 'notification_type', 'is_read', 'created_at']
    list_filter = ['notification_type', 'is_read']
