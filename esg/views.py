from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Sum, Count, Avg, Q
from django.http import JsonResponse, HttpResponse
from django.utils import timezone
from django.core.paginator import Paginator
from django.db import transaction

from .models import (
    Department, Category, EmissionFactor, ProductESGProfile, EnvironmentalGoal,
    ESGPolicy, Badge, Reward, CarbonTransaction, CSRActivity, EmployeeParticipation,
    Challenge, ChallengeParticipation, PolicyAcknowledgement, Audit, ComplianceIssue,
    DepartmentScore, EmployeeProfile, EmployeeBadge, RewardRedemption,
    ESGConfiguration, Notification
)
from .forms import (
    DepartmentForm, CategoryForm, EmissionFactorForm, ProductESGProfileForm, EnvironmentalGoalForm,
    CSRActivityForm, EmployeeParticipationForm, ParticipationApprovalForm,
    ChallengeForm, ChallengeParticipationForm, ESGPolicyForm, AuditForm,
    ComplianceIssueForm, CarbonTransactionForm, RewardForm, BadgeForm,
    ESGConfigurationForm, UserProfileForm, ReportFilterForm
)

import json
from datetime import datetime, timedelta
from decimal import Decimal


# ==================== AUTHENTICATION VIEWS ====================

def login_view(request):
    if request.user.is_authenticated:
        return redirect('esg:dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            # Ensure profile exists
            EmployeeProfile.objects.get_or_create(user=user, defaults={'employee_id': f'EMP{user.id:04d}'})
            return redirect('esg:dashboard')
        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'esg/auth/login.html')


def logout_view(request):
    logout(request)
    return redirect('esg:login')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('esg:dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
        elif User.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists.')
        else:
            user = User.objects.create_user(
                username=username, email=email, password=password,
                first_name=first_name, last_name=last_name
            )
            EmployeeProfile.objects.create(user=user, employee_id=f'EMP{user.id:04d}')
            messages.success(request, 'Account created successfully! Please login.')
            return redirect('esg:login')

    return render(request, 'esg/auth/register.html')


# ==================== DASHBOARD VIEWS ====================

@login_required
def dashboard(request):
    # Get or create default configuration
    config, _ = ESGConfiguration.objects.get_or_create(
        pk=1,
        defaults={'organization_name': 'EcoSphere Organization'}
    )

    # Calculate overall ESG scores
    dept_scores = DepartmentScore.objects.all()

    env_score = dept_scores.aggregate(avg=Avg('environmental_score'))['avg'] or 0
    social_score = dept_scores.aggregate(avg=Avg('social_score'))['avg'] or 0
    gov_score = dept_scores.aggregate(avg=Avg('governance_score'))['avg'] or 0
    total_score = dept_scores.aggregate(avg=Avg('total_score'))['avg'] or 0

    # Recent activity
    recent_activities = []

    # Recent CSR participations
    recent_csr = EmployeeParticipation.objects.filter(approval_status='approved').select_related('employee', 'activity').order_by('-approved_at')[:5]
    for p in recent_csr:
        recent_activities.append({
            'type': 'csr',
            'message': f"{p.employee.get_full_name()} completed '{p.activity.title}'",
            'time': p.approved_at,
            'icon': '🌱'
        })

    # Recent compliance issues
    recent_issues = ComplianceIssue.objects.filter(status='open').select_related('department').order_by('-created_at')[:3]
    for issue in recent_issues:
        recent_activities.append({
            'type': 'compliance',
            'message': f"New compliance issue in {issue.department.name}",
            'time': issue.created_at,
            'icon': '⚠️'
        })

    # Recent carbon transactions
    recent_carbon = CarbonTransaction.objects.select_related('department').order_by('-created_at')[:3]
    for ct in recent_carbon:
        recent_activities.append({
            'type': 'carbon',
            'message': f"{ct.total_emission} kg CO2e logged in {ct.department.name}",
            'time': ct.created_at,
            'icon': '🌍'
        })

    # Recent policy acknowledgements
    recent_policies = PolicyAcknowledgement.objects.filter(acknowledged=True).select_related('employee', 'policy').order_by('-acknowledged_at')[:3]
    for pa in recent_policies:
        recent_activities.append({
            'type': 'policy',
            'message': f"{pa.employee.get_full_name()} acknowledged {pa.policy.title}",
            'time': pa.acknowledged_at,
            'icon': '📋'
        })

    recent_activities.sort(key=lambda x: x['time'] or timezone.now(), reverse=True)

    # Department rankings
    dept_rankings = DepartmentScore.objects.select_related('department').order_by('-total_score')[:5]

    # Emissions trend (last 12 months)
    today = timezone.now().date()
    months = []
    emissions_data = []
    for i in range(11, -1, -1):
        month_date = today - timedelta(days=i*30)
        month_start = month_date.replace(day=1)
        month_emissions = CarbonTransaction.objects.filter(
            transaction_date__year=month_start.year,
            transaction_date__month=month_start.month
        ).aggregate(total=Sum('total_emission'))['total'] or 0
        months.append(month_start.strftime('%b'))
        emissions_data.append(float(month_emissions))

    # Quick actions
    quick_actions = [
        {'name': 'Log Carbon Data', 'url': 'esg:add_carbon_transaction', 'icon': '➕', 'color': 'success'},
        {'name': 'Start Challenge', 'url': 'esg:challenges', 'icon': '🏆', 'color': 'warning'},
        {'name': 'View Reports', 'url': 'esg:reports', 'icon': '📊', 'color': 'info'},
    ]

    # Notifications count
    unread_notifications = Notification.objects.filter(recipient=request.user, is_read=False).count()

    context = {
        'env_score': round(env_score, 1),
        'social_score': round(social_score, 1),
        'gov_score': round(gov_score, 1),
        'total_score': round(total_score, 1),
        'recent_activities': recent_activities[:8],
        'dept_rankings': dept_rankings,
        'months': json.dumps(months),
        'emissions_data': json.dumps(emissions_data),
        'quick_actions': quick_actions,
        'unread_notifications': unread_notifications,
        'config': config,
    }
    return render(request, 'esg/dashboard.html', context)


# ==================== ENVIRONMENTAL VIEWS ====================

@login_required
def environmental_dashboard(request):
    # Emission factors count
    emission_factors_count = EmissionFactor.objects.filter(status='active').count()

    # Carbon transactions this month
    today = timezone.now().date()
    month_start = today.replace(day=1)
    monthly_emissions = CarbonTransaction.objects.filter(
        transaction_date__gte=month_start
    ).aggregate(total=Sum('total_emission'))['total'] or 0

    # Active goals
    active_goals = EnvironmentalGoal.objects.filter(status__in=['active', 'on_track']).count()

    # Goals list
    goals = EnvironmentalGoal.objects.select_related('department').all()[:10]

    # Recent carbon transactions
    recent_transactions = CarbonTransaction.objects.select_related('department', 'emission_factor').order_by('-transaction_date')[:10]

    context = {
        'emission_factors_count': emission_factors_count,
        'monthly_emissions': round(float(monthly_emissions), 2),
        'active_goals': active_goals,
        'goals': goals,
        'recent_transactions': recent_transactions,
    }
    return render(request, 'esg/environmental/dashboard.html', context)


@login_required
def emission_factors(request):
    factors = EmissionFactor.objects.select_related('category').all()
    return render(request, 'esg/environmental/emission_factors.html', {'factors': factors})


@login_required
def add_emission_factor(request):
    if request.method == 'POST':
        form = EmissionFactorForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Emission factor added successfully!')
            return redirect('esg:emission_factors')
    else:
        form = EmissionFactorForm()
    return render(request, 'esg/environmental/emission_factor_form.html', {'form': form, 'title': 'Add Emission Factor'})


@login_required
def edit_emission_factor(request, pk):
    factor = get_object_or_404(EmissionFactor, pk=pk)
    if request.method == 'POST':
        form = EmissionFactorForm(request.POST, instance=factor)
        if form.is_valid():
            form.save()
            messages.success(request, 'Emission factor updated successfully!')
            return redirect('esg:emission_factors')
    else:
        form = EmissionFactorForm(instance=factor)
    return render(request, 'esg/environmental/emission_factor_form.html', {'form': form, 'title': 'Edit Emission Factor'})


@login_required
def delete_emission_factor(request, pk):
    factor = get_object_or_404(EmissionFactor, pk=pk)
    if request.method == 'POST':
        factor.delete()
        messages.success(request, 'Emission factor deleted successfully!')
    return redirect('esg:emission_factors')


@login_required
def carbon_transactions(request):
    transactions = CarbonTransaction.objects.select_related('department', 'emission_factor').order_by('-transaction_date')
    paginator = Paginator(transactions, 20)
    page = request.GET.get('page')
    transactions = paginator.get_page(page)
    return render(request, 'esg/environmental/carbon_transactions.html', {'transactions': transactions})


@login_required
def add_carbon_transaction(request):
    if request.method == 'POST':
        form = CarbonTransactionForm(request.POST)
        if form.is_valid():
            transaction = form.save(commit=False)
            if transaction.emission_factor and transaction.quantity:
                transaction.total_emission = transaction.emission_factor.factor_value * transaction.quantity
            transaction.save()
            messages.success(request, 'Carbon transaction logged successfully!')
            return redirect('esg:carbon_transactions')
    else:
        form = CarbonTransactionForm()
    return render(request, 'esg/environmental/carbon_transaction_form.html', {'form': form})


@login_required
def environmental_goals(request):
    goals = EnvironmentalGoal.objects.select_related('department').all()
    return render(request, 'esg/environmental/goals.html', {'goals': goals})


@login_required
def add_environmental_goal(request):
    if request.method == 'POST':
        form = EnvironmentalGoalForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Environmental goal added successfully!')
            return redirect('esg:environmental_goals')
    else:
        form = EnvironmentalGoalForm()
    return render(request, 'esg/environmental/goal_form.html', {'form': form, 'title': 'Add Environmental Goal'})


@login_required
def edit_environmental_goal(request, pk):
    goal = get_object_or_404(EnvironmentalGoal, pk=pk)
    if request.method == 'POST':
        form = EnvironmentalGoalForm(request.POST, instance=goal)
        if form.is_valid():
            form.save()
            messages.success(request, 'Environmental goal updated successfully!')
            return redirect('esg:environmental_goals')
    else:
        form = EnvironmentalGoalForm(instance=goal)
    return render(request, 'esg/environmental/goal_form.html', {'form': form, 'title': 'Edit Environmental Goal'})


@login_required
def delete_environmental_goal(request, pk):
    goal = get_object_or_404(EnvironmentalGoal, pk=pk)
    if request.method == 'POST':
        goal.delete()
        messages.success(request, 'Environmental goal deleted successfully!')
    return redirect('esg:environmental_goals')


@login_required
def product_profiles(request):
    profiles = ProductESGProfile.objects.all()
    return render(request, 'esg/environmental/product_profiles.html', {'profiles': profiles})


@login_required
def add_product_profile(request):
    if request.method == 'POST':
        form = ProductESGProfileForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product ESG profile added successfully!')
            return redirect('esg:product_profiles')
    else:
        form = ProductESGProfileForm()
    return render(request, 'esg/environmental/product_profile_form.html', {'form': form, 'title': 'Add Product ESG Profile'})


@login_required
def edit_product_profile(request, pk):
    profile = get_object_or_404(ProductESGProfile, pk=pk)
    if request.method == 'POST':
        form = ProductESGProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product ESG profile updated successfully!')
            return redirect('esg:product_profiles')
    else:
        form = ProductESGProfileForm(instance=profile)
    return render(request, 'esg/environmental/product_profile_form.html', {'form': form, 'title': 'Edit Product ESG Profile'})


@login_required
def delete_product_profile(request, pk):
    profile = get_object_or_404(ProductESGProfile, pk=pk)
    if request.method == 'POST':
        profile.delete()
        messages.success(request, 'Product ESG profile deleted successfully!')
    return redirect('esg:product_profiles')


# ==================== SOCIAL VIEWS ====================

@login_required
def social_dashboard(request):
    # CSR stats
    total_activities = CSRActivity.objects.count()
    active_activities = CSRActivity.objects.filter(status='open').count()
    total_participants = EmployeeParticipation.objects.filter(approval_status='approved').count()

    # Pending approvals
    pending_approvals = EmployeeParticipation.objects.filter(approval_status='pending').select_related('employee', 'activity').order_by('-created_at')[:10]

    # Recent activities
    recent_activities = CSRActivity.objects.select_related('department').order_by('-created_at')[:8]

    context = {
        'total_activities': total_activities,
        'active_activities': active_activities,
        'total_participants': total_participants,
        'pending_approvals': pending_approvals,
        'recent_activities': recent_activities,
    }
    return render(request, 'esg/social/dashboard.html', context)


@login_required
def csr_activities(request):
    activities = CSRActivity.objects.select_related('department', 'category').all()
    return render(request, 'esg/social/csr_activities.html', {'activities': activities})


@login_required
def add_csr_activity(request):
    if request.method == 'POST':
        form = CSRActivityForm(request.POST)
        if form.is_valid():
            activity = form.save(commit=False)
            activity.created_by = request.user
            activity.save()
            messages.success(request, 'CSR activity created successfully!')
            return redirect('esg:csr_activities')
    else:
        form = CSRActivityForm()
    return render(request, 'esg/social/csr_activity_form.html', {'form': form, 'title': 'Add CSR Activity'})


@login_required
def edit_csr_activity(request, pk):
    activity = get_object_or_404(CSRActivity, pk=pk)
    if request.method == 'POST':
        form = CSRActivityForm(request.POST, instance=activity)
        if form.is_valid():
            form.save()
            messages.success(request, 'CSR activity updated successfully!')
            return redirect('esg:csr_activities')
    else:
        form = CSRActivityForm(instance=activity)
    return render(request, 'esg/social/csr_activity_form.html', {'form': form, 'title': 'Edit CSR Activity'})


@login_required
def delete_csr_activity(request, pk):
    activity = get_object_or_404(CSRActivity, pk=pk)
    if request.method == 'POST':
        activity.delete()
        messages.success(request, 'CSR activity deleted successfully!')
    return redirect('esg:csr_activities')


@login_required
def join_csr_activity(request, pk):
    activity = get_object_or_404(CSRActivity, pk=pk)

    if activity.is_full:
        messages.error(request, 'This activity is already full.')
        return redirect('esg:csr_activities')

    participation, created = EmployeeParticipation.objects.get_or_create(
        employee=request.user,
        activity=activity,
        defaults={'approval_status': 'pending'}
    )

    if created:
        messages.success(request, f'You have joined "{activity.title}". Waiting for approval.')
    else:
        messages.info(request, 'You have already joined this activity.')

    return redirect('esg:csr_activities')


@login_required
def employee_participations(request):
    participations = EmployeeParticipation.objects.select_related('employee', 'activity').order_by('-created_at')
    return render(request, 'esg/social/participations.html', {'participations': participations})


@login_required
def approve_participation(request, pk):
    participation = get_object_or_404(EmployeeParticipation, pk=pk)
    if request.method == 'POST':
        config = ESGConfiguration.objects.first()
        evidence_required = participation.activity.evidence_required or (config and config.require_evidence_csr)
        if evidence_required and not participation.proof_file:
            messages.error(request, 'This participation cannot be approved without an attached proof file.')
            return redirect('esg:employee_participations')

        participation.approval_status = 'approved'
        participation.approved_by = request.user
        participation.approved_at = timezone.now()
        participation.points_earned = participation.activity.points
        participation.save()

        # Update employee profile
        profile = participation.employee.profile
        profile.total_points += participation.points_earned
        profile.save()

        # Create notification
        Notification.objects.create(
            recipient=participation.employee,
            title='CSR Participation Approved',
            message=f'Your participation in "{participation.activity.title}" has been approved. You earned {participation.points_earned} points!',
            notification_type='csr_approval'
        )

        messages.success(request, 'Participation approved successfully!')
    return redirect('esg:employee_participations')


@login_required
def reject_participation(request, pk):
    participation = get_object_or_404(EmployeeParticipation, pk=pk)
    if request.method == 'POST':
        participation.approval_status = 'rejected'
        participation.approved_by = request.user
        participation.approved_at = timezone.now()
        participation.save()

        Notification.objects.create(
            recipient=participation.employee,
            title='CSR Participation Rejected',
            message=f'Your participation in "{participation.activity.title}" has been rejected.',
            notification_type='csr_approval'
        )

        messages.success(request, 'Participation rejected.')
    return redirect('esg:employee_participations')


@login_required
def diversity_dashboard(request):
    # Diversity metrics
    departments = Department.objects.filter(status='active')

    # Employee distribution
    total_employees = EmployeeProfile.objects.count()
    dept_distribution = []
    for dept in departments:
        count = EmployeeProfile.objects.filter(department=dept).count()
        if total_employees > 0:
            percentage = (count / total_employees) * 100
        else:
            percentage = 0
        dept_distribution.append({
            'name': dept.name,
            'count': count,
            'percentage': round(percentage, 1)
        })

    context = {
        'total_employees': total_employees,
        'dept_distribution': dept_distribution,
    }
    return render(request, 'esg/social/diversity.html', context)


# ==================== GOVERNANCE VIEWS ====================

def _flag_overdue_compliance_issues():
    """Notify owners of open/in-progress issues that just went overdue.
    overdue_notified keeps this idempotent, so it's cheap to call from a
    view on every page load (there's no cron job in this deployment)."""
    today = timezone.now().date()
    overdue = ComplianceIssue.objects.filter(
        status__in=['open', 'in_progress'], due_date__lt=today, overdue_notified=False
    ).select_related('owner', 'department')
    for issue in overdue:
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


@login_required
def governance_dashboard(request):
    _flag_overdue_compliance_issues()

    # Stats
    total_policies = ESGPolicy.objects.filter(status='active').count()
    total_audits = Audit.objects.count()
    open_issues = ComplianceIssue.objects.filter(status__in=['open', 'in_progress']).count()
    overdue_issues = ComplianceIssue.objects.filter(due_date__lt=timezone.now().date(), status__in=['open', 'in_progress']).count()

    # Recent audits
    recent_audits = Audit.objects.select_related('department').order_by('-audit_date')[:5]

    # Open compliance issues
    compliance_issues = ComplianceIssue.objects.select_related('department', 'owner').filter(
        status__in=['open', 'in_progress']
    ).order_by('due_date')[:10]

    context = {
        'total_policies': total_policies,
        'total_audits': total_audits,
        'open_issues': open_issues,
        'overdue_issues': overdue_issues,
        'recent_audits': recent_audits,
        'compliance_issues': compliance_issues,
    }
    return render(request, 'esg/governance/dashboard.html', context)


@login_required
def policies(request):
    policies_list = ESGPolicy.objects.all()

    # Get acknowledgement status for current user
    for policy in policies_list:
        policy.is_acknowledged = PolicyAcknowledgement.objects.filter(
            employee=request.user, policy=policy, acknowledged=True
        ).exists()

    return render(request, 'esg/governance/policies.html', {'policies': policies_list})


@login_required
def add_policy(request):
    if request.method == 'POST':
        form = ESGPolicyForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Policy added successfully!')
            return redirect('esg:policies')
    else:
        form = ESGPolicyForm()
    return render(request, 'esg/governance/policy_form.html', {'form': form, 'title': 'Add Policy'})


@login_required
def edit_policy(request, pk):
    policy = get_object_or_404(ESGPolicy, pk=pk)
    if request.method == 'POST':
        form = ESGPolicyForm(request.POST, request.FILES, instance=policy)
        if form.is_valid():
            form.save()
            messages.success(request, 'Policy updated successfully!')
            return redirect('esg:policies')
    else:
        form = ESGPolicyForm(instance=policy)
    return render(request, 'esg/governance/policy_form.html', {'form': form, 'title': 'Edit Policy'})


@login_required
def delete_policy(request, pk):
    policy = get_object_or_404(ESGPolicy, pk=pk)
    if request.method == 'POST':
        policy.delete()
        messages.success(request, 'Policy deleted successfully!')
    return redirect('esg:policies')


@login_required
def acknowledge_policy(request, pk):
    policy = get_object_or_404(ESGPolicy, pk=pk)
    acknowledgement, created = PolicyAcknowledgement.objects.get_or_create(
        employee=request.user,
        policy=policy,
        defaults={'acknowledged': True, 'acknowledged_at': timezone.now()}
    )
    if not created:
        acknowledgement.acknowledged = True
        acknowledgement.acknowledged_at = timezone.now()
        acknowledgement.save()

    messages.success(request, f'You have acknowledged "{policy.title}".')
    return redirect('esg:policies')


@login_required
def policy_acknowledgements(request):
    acknowledgements = PolicyAcknowledgement.objects.select_related('employee', 'policy').all()

    policy_id = request.GET.get('policy')
    status = request.GET.get('status')
    if policy_id:
        acknowledgements = acknowledgements.filter(policy_id=policy_id)
    if status == 'acknowledged':
        acknowledgements = acknowledgements.filter(acknowledged=True)
    elif status == 'pending':
        acknowledgements = acknowledgements.filter(acknowledged=False)

    context = {
        'acknowledgements': acknowledgements,
        'policies': ESGPolicy.objects.all(),
        'selected_policy': policy_id,
        'selected_status': status,
    }
    return render(request, 'esg/governance/policy_acknowledgements.html', context)


@login_required
def audits(request):
    audits_list = Audit.objects.select_related('department').order_by('-audit_date')
    return render(request, 'esg/governance/audits.html', {'audits': audits_list})


@login_required
def add_audit(request):
    if request.method == 'POST':
        form = AuditForm(request.POST, request.FILES)
        if form.is_valid():
            audit = form.save(commit=False)
            audit.created_by = request.user
            audit.save()
            messages.success(request, 'Audit created successfully!')
            return redirect('esg:audits')
    else:
        form = AuditForm()
    return render(request, 'esg/governance/audit_form.html', {'form': form, 'title': 'Add Audit'})


@login_required
def edit_audit(request, pk):
    audit = get_object_or_404(Audit, pk=pk)
    if request.method == 'POST':
        form = AuditForm(request.POST, request.FILES, instance=audit)
        if form.is_valid():
            form.save()
            messages.success(request, 'Audit updated successfully!')
            return redirect('esg:audits')
    else:
        form = AuditForm(instance=audit)
    return render(request, 'esg/governance/audit_form.html', {'form': form, 'title': 'Edit Audit'})


@login_required
def delete_audit(request, pk):
    audit = get_object_or_404(Audit, pk=pk)
    if request.method == 'POST':
        audit.delete()
        messages.success(request, 'Audit deleted successfully!')
    return redirect('esg:audits')


@login_required
def compliance_issues(request):
    issues = ComplianceIssue.objects.select_related('department', 'owner', 'audit').order_by('-created_at')
    return render(request, 'esg/governance/compliance_issues.html', {'issues': issues})


@login_required
def add_compliance_issue(request):
    if request.method == 'POST':
        form = ComplianceIssueForm(request.POST)
        if form.is_valid():
            issue = form.save()

            # Create notification for owner
            Notification.objects.create(
                recipient=issue.owner,
                title='New Compliance Issue Assigned',
                message=f'You have been assigned a new compliance issue: "{issue.title}". Due date: {issue.due_date}',
                notification_type='compliance'
            )

            messages.success(request, 'Compliance issue created successfully!')
            return redirect('esg:compliance_issues')
    else:
        form = ComplianceIssueForm()
    return render(request, 'esg/governance/compliance_issue_form.html', {'form': form, 'title': 'Add Compliance Issue'})


@login_required
def edit_compliance_issue(request, pk):
    issue = get_object_or_404(ComplianceIssue, pk=pk)
    if request.method == 'POST':
        form = ComplianceIssueForm(request.POST, instance=issue)
        if form.is_valid():
            form.save()
            messages.success(request, 'Compliance issue updated successfully!')
            return redirect('esg:compliance_issues')
    else:
        form = ComplianceIssueForm(instance=issue)
    return render(request, 'esg/governance/compliance_issue_form.html', {'form': form, 'title': 'Edit Compliance Issue'})


@login_required
def resolve_compliance_issue(request, pk):
    issue = get_object_or_404(ComplianceIssue, pk=pk)
    if request.method == 'POST':
        issue.status = 'resolved'
        issue.resolved_at = timezone.now()
        issue.save()
        messages.success(request, 'Compliance issue resolved!')
    return redirect('esg:compliance_issues')


# ==================== GAMIFICATION VIEWS ====================

@login_required
def gamification_dashboard(request):
    # Stats
    active_challenges = Challenge.objects.filter(status='active').count()
    total_badges = Badge.objects.filter(status='active').count()
    total_rewards = Reward.objects.filter(status='active').count()

    # User stats
    user_profile = request.user.profile
    user_badges = EmployeeBadge.objects.filter(employee=request.user).count()

    # Active challenges
    challenges_list = Challenge.objects.filter(status='active').select_related('category').order_by('deadline')[:6]

    # Leaderboard
    leaderboard = EmployeeProfile.objects.select_related('user', 'department').order_by('-total_xp')[:10]

    # User's badges
    badges = EmployeeBadge.objects.filter(employee=request.user).select_related('badge')[:8]

    context = {
        'active_challenges': active_challenges,
        'total_badges': total_badges,
        'total_rewards': total_rewards,
        'user_xp': user_profile.total_xp,
        'user_points': user_profile.total_points,
        'user_badges': user_badges,
        'challenges': challenges_list,
        'leaderboard': leaderboard,
        'badges': badges,
    }
    return render(request, 'esg/gamification/dashboard.html', context)


@login_required
def challenges(request):
    status_filter = request.GET.get('status', '')
    challenges_list = Challenge.objects.select_related('category')

    if status_filter:
        challenges_list = challenges_list.filter(status=status_filter)

    # Check if user has joined each challenge
    for challenge in challenges_list:
        challenge.user_participation = ChallengeParticipation.objects.filter(
            challenge=challenge, employee=request.user
        ).first()

    return render(request, 'esg/gamification/challenges.html', {
        'challenges': challenges_list,
        'status_filter': status_filter
    })


@login_required
def add_challenge(request):
    if request.method == 'POST':
        form = ChallengeForm(request.POST)
        if form.is_valid():
            challenge = form.save(commit=False)
            challenge.created_by = request.user
            challenge.save()
            messages.success(request, 'Challenge created successfully!')
            return redirect('esg:challenges')
    else:
        form = ChallengeForm()
    return render(request, 'esg/gamification/challenge_form.html', {'form': form, 'title': 'Add Challenge'})


@login_required
def edit_challenge(request, pk):
    challenge = get_object_or_404(Challenge, pk=pk)
    if request.method == 'POST':
        form = ChallengeForm(request.POST, instance=challenge)
        if form.is_valid():
            form.save()
            messages.success(request, 'Challenge updated successfully!')
            return redirect('esg:challenges')
    else:
        form = ChallengeForm(instance=challenge)
    return render(request, 'esg/gamification/challenge_form.html', {'form': form, 'title': 'Edit Challenge'})


@login_required
def delete_challenge(request, pk):
    challenge = get_object_or_404(Challenge, pk=pk)
    if request.method == 'POST':
        challenge.delete()
        messages.success(request, 'Challenge deleted successfully!')
    return redirect('esg:challenges')


@login_required
def join_challenge(request, pk):
    challenge = get_object_or_404(Challenge, pk=pk)

    if challenge.status != 'active':
        messages.error(request, 'This challenge is not active.')
        return redirect('esg:challenges')

    participation, created = ChallengeParticipation.objects.get_or_create(
        challenge=challenge,
        employee=request.user,
        defaults={'status': 'joined'}
    )

    if created:
        messages.success(request, f'You have joined "{challenge.title}"!')
    else:
        messages.info(request, 'You have already joined this challenge.')

    return redirect('esg:challenges')


@login_required
def submit_challenge(request, pk):
    challenge = get_object_or_404(Challenge, pk=pk)
    participation = get_object_or_404(ChallengeParticipation, challenge=challenge, employee=request.user)

    if request.method == 'POST':
        form = ChallengeParticipationForm(request.POST, request.FILES, instance=participation)
        if form.is_valid():
            participation = form.save(commit=False)
            participation.status = 'submitted'
            participation.submitted_at = timezone.now()
            participation.save()
            messages.success(request, 'Challenge submission received! Waiting for approval.')
            return redirect('esg:challenges')
    else:
        form = ChallengeParticipationForm(instance=participation)

    return render(request, 'esg/gamification/submit_challenge.html', {
        'form': form,
        'challenge': challenge,
        'participation': participation
    })


@login_required
def challenge_participations(request):
    participations = ChallengeParticipation.objects.select_related('challenge', 'employee').order_by('-created_at')
    return render(request, 'esg/gamification/challenge_participations.html', {'participations': participations})


@login_required
def approve_challenge_participation(request, pk):
    participation = get_object_or_404(ChallengeParticipation, pk=pk)
    if request.method == 'POST':
        if participation.challenge.evidence_required and not participation.proof_file:
            messages.error(request, 'This submission cannot be approved without an attached proof file.')
            return redirect('esg:challenge_participations')

        participation.status = 'approved'
        participation.approved_by = request.user
        participation.approved_at = timezone.now()
        participation.xp_awarded = participation.challenge.xp_reward
        participation.save()

        # Update employee profile
        profile = participation.employee.profile
        profile.total_xp += participation.xp_awarded
        profile.save()

        # Check for badge unlocks
        config = ESGConfiguration.objects.first()
        if config and config.auto_award_badges:
            check_badge_unlocks(participation.employee)

        # Create notification
        Notification.objects.create(
            recipient=participation.employee,
            title='Challenge Completed!',
            message=f'Your submission for "{participation.challenge.title}" has been approved. You earned {participation.xp_awarded} XP!',
            notification_type='challenge_approval'
        )

        messages.success(request, 'Challenge participation approved!')
    return redirect('esg:challenge_participations')


def check_badge_unlocks(user):
    """Check and award badges based on user achievements"""
    profile = user.profile
    badges = Badge.objects.filter(status='active')

    for badge in badges:
        if badge.check_unlock(profile):
            _, created = EmployeeBadge.objects.get_or_create(employee=user, badge=badge)
            if created:
                Notification.objects.create(
                    recipient=user,
                    title='New Badge Unlocked!',
                    message=f'Congratulations! You have earned the "{badge.name}" badge!',
                    notification_type='badge_unlock'
                )


@login_required
def badges(request):
    all_badges = Badge.objects.filter(status='active')
    user_badges = EmployeeBadge.objects.filter(employee=request.user).values_list('badge_id', flat=True)

    for badge in all_badges:
        badge.earned = badge.id in user_badges

    return render(request, 'esg/gamification/badges.html', {'badges': all_badges})


@login_required
def add_badge(request):
    if request.method == 'POST':
        form = BadgeForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Badge created successfully!')
            return redirect('esg:badges')
    else:
        form = BadgeForm()
    return render(request, 'esg/gamification/badge_form.html', {'form': form})


@login_required
def rewards(request):
    rewards_list = Reward.objects.filter(status='active')
    user_points = request.user.profile.total_points

    for reward in rewards_list:
        reward.can_afford = user_points >= reward.points_required

    return render(request, 'esg/gamification/rewards.html', {
        'rewards': rewards_list,
        'user_points': user_points
    })


@login_required
def add_reward(request):
    if request.method == 'POST':
        form = RewardForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Reward created successfully!')
            return redirect('esg:rewards')
    else:
        form = RewardForm()
    return render(request, 'esg/gamification/reward_form.html', {'form': form})


@login_required
def redeem_reward(request, pk):
    reward = get_object_or_404(Reward, pk=pk)
    profile = request.user.profile

    if not reward.is_available:
        messages.error(request, 'This reward is not available.')
        return redirect('esg:rewards')

    if profile.total_points < reward.points_required:
        messages.error(request, 'You do not have enough points to redeem this reward.')
        return redirect('esg:rewards')

    if request.method == 'POST':
        with transaction.atomic():
            # Re-check under the transaction to avoid a race between two
            # simultaneous redemptions of the last unit of stock/points.
            reward_locked = Reward.objects.select_for_update().get(pk=reward.pk)
            profile_locked = EmployeeProfile.objects.select_for_update().get(pk=profile.pk)

            if not reward_locked.is_available:
                messages.error(request, 'This reward is not available.')
                return redirect('esg:rewards')
            if profile_locked.total_points < reward_locked.points_required:
                messages.error(request, 'You do not have enough points to redeem this reward.')
                return redirect('esg:rewards')

            # Redemption is immediate (no separate manager-approval step),
            # so create it as 'approved' - the model's save() then deducts
            # points from the employee and decrements reward stock.
            RewardRedemption.objects.create(
                employee=request.user,
                reward=reward_locked,
                points_used=reward_locked.points_required,
                status='approved',
                approved_by=request.user,
            )

        messages.success(request, f'Reward "{reward.name}" redeemed successfully!')
        return redirect('esg:rewards')

    return render(request, 'esg/gamification/redeem_reward.html', {
        'reward': reward,
        'user_points': profile.total_points
    })


@login_required
def leaderboard(request):
    # Top employees by XP
    top_employees = EmployeeProfile.objects.select_related('user', 'department').order_by('-total_xp')[:50]

    # Department rankings
    dept_rankings = DepartmentScore.objects.select_related('department').order_by('-total_score')[:10]

    context = {
        'top_employees': top_employees,
        'dept_rankings': dept_rankings,
    }
    return render(request, 'esg/gamification/leaderboard.html', context)


# ==================== REPORTS VIEWS ====================

@login_required
def reports_dashboard(request):
    return render(request, 'esg/reports/dashboard.html')


@login_required
def environmental_report(request):
    # Environmental data
    transactions = CarbonTransaction.objects.select_related('department', 'emission_factor').order_by('-transaction_date')
    goals = EnvironmentalGoal.objects.select_related('department').all()

    # Summary stats
    total_emissions = transactions.aggregate(total=Sum('total_emission'))['total'] or 0
    avg_emission_per_dept = transactions.values('department__name').annotate(
        total=Sum('total_emission')
    ).order_by('-total')

    context = {
        'transactions': transactions[:50],
        'goals': goals,
        'total_emissions': round(float(total_emissions), 2),
        'avg_emission_per_dept': avg_emission_per_dept,
    }
    return render(request, 'esg/reports/environmental.html', context)


@login_required
def social_report(request):
    # Social data
    activities = CSRActivity.objects.select_related('department').all()
    participations = EmployeeParticipation.objects.filter(approval_status='approved').select_related('employee', 'activity')

    # Stats
    total_participants = participations.count()
    total_points_awarded = participations.aggregate(total=Sum('points_earned'))['total'] or 0

    # Participation by department
    dept_participation = participations.values('activity__department__name').annotate(
        count=Count('id'),
        points=Sum('points_earned')
    ).order_by('-count')

    context = {
        'activities': activities,
        'participations': participations[:50],
        'total_participants': total_participants,
        'total_points_awarded': total_points_awarded,
        'dept_participation': dept_participation,
    }
    return render(request, 'esg/reports/social.html', context)


@login_required
def governance_report(request):
    # Governance data
    policies = ESGPolicy.objects.all()
    audits = Audit.objects.select_related('department').all()
    issues = ComplianceIssue.objects.select_related('department', 'owner').all()

    # Stats
    total_policies = policies.count()
    policy_acknowledgements = PolicyAcknowledgement.objects.filter(acknowledged=True).count()
    total_audits = audits.count()
    open_issues = issues.filter(status__in=['open', 'in_progress']).count()
    resolved_issues = issues.filter(status__in=['resolved', 'closed']).count()

    # Issues by severity
    issues_by_severity = issues.values('severity').annotate(count=Count('id')).order_by('-count')

    context = {
        'policies': policies,
        'audits': audits,
        'issues': issues[:50],
        'total_policies': total_policies,
        'policy_acknowledgements': policy_acknowledgements,
        'total_audits': total_audits,
        'open_issues': open_issues,
        'resolved_issues': resolved_issues,
        'issues_by_severity': issues_by_severity,
    }
    return render(request, 'esg/reports/governance.html', context)


@login_required
def esg_summary_report(request):
    # Overall ESG summary
    dept_scores = DepartmentScore.objects.select_related('department').all()

    # Calculate averages
    avg_env = dept_scores.aggregate(avg=Avg('environmental_score'))['avg'] or 0
    avg_social = dept_scores.aggregate(avg=Avg('social_score'))['avg'] or 0
    avg_gov = dept_scores.aggregate(avg=Avg('governance_score'))['avg'] or 0
    avg_total = dept_scores.aggregate(avg=Avg('total_score'))['avg'] or 0

    # Department comparison
    dept_comparison = []
    for score in dept_scores.order_by('-total_score'):
        dept_comparison.append({
            'name': score.department.name,
            'env': score.environmental_score,
            'social': score.social_score,
            'gov': score.governance_score,
            'total': score.total_score,
        })

    context = {
        'avg_env': round(avg_env, 1),
        'avg_social': round(avg_social, 1),
        'avg_gov': round(avg_gov, 1),
        'avg_total': round(avg_total, 1),
        'dept_comparison': dept_comparison,
    }
    return render(request, 'esg/reports/esg_summary.html', context)


@login_required
def custom_report(request):
    form = ReportFilterForm(request.GET or None)
    results = None

    if form.is_valid():
        date_from = form.cleaned_data.get('date_from')
        date_to = form.cleaned_data.get('date_to')
        department = form.cleaned_data.get('department')
        module = form.cleaned_data.get('module')
        employee = form.cleaned_data.get('employee')

        # Build query based on module
        if module == 'environmental':
            results = CarbonTransaction.objects.all()
            if date_from:
                results = results.filter(transaction_date__gte=date_from)
            if date_to:
                results = results.filter(transaction_date__lte=date_to)
            if department:
                results = results.filter(department=department)
        elif module == 'social':
            results = EmployeeParticipation.objects.filter(approval_status='approved')
            if date_from:
                results = results.filter(completion_date__gte=date_from)
            if date_to:
                results = results.filter(completion_date__lte=date_to)
            if employee:
                results = results.filter(employee=employee)
        elif module == 'governance':
            results = ComplianceIssue.objects.all()
            if date_from:
                results = results.filter(created_at__date__gte=date_from)
            if date_to:
                results = results.filter(created_at__date__lte=date_to)
            if department:
                results = results.filter(department=department)
        elif module == 'gamification':
            results = ChallengeParticipation.objects.filter(status='approved')
            if date_from:
                results = results.filter(approved_at__date__gte=date_from)
            if date_to:
                results = results.filter(approved_at__date__lte=date_to)
            if employee:
                results = results.filter(employee=employee)
        else:
            # All modules - return summary
            results = None

    context = {
        'form': form,
        'results': results,
    }
    return render(request, 'esg/reports/custom.html', context)


@login_required
def export_report(request, report_type, format_type):
    # This is a simplified export function
    # In production, you would generate actual PDF/Excel/CSV files
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{report_type}_report.csv"'

    import csv
    writer = csv.writer(response)

    if report_type == 'environmental':
        writer.writerow(['Transaction ID', 'Source', 'Department', 'Emission (kg CO2e)', 'Date'])
        for t in CarbonTransaction.objects.all()[:100]:
            writer.writerow([t.transaction_id, t.source_type, t.department.name, t.total_emission, t.transaction_date])
    elif report_type == 'social':
        writer.writerow(['Employee', 'Activity', 'Points', 'Completion Date'])
        for p in EmployeeParticipation.objects.filter(approval_status='approved')[:100]:
            writer.writerow([p.employee.get_full_name(), p.activity.title, p.points_earned, p.completion_date])
    elif report_type == 'governance':
        writer.writerow(['Issue', 'Severity', 'Department', 'Owner', 'Status', 'Due Date'])
        for i in ComplianceIssue.objects.all()[:100]:
            writer.writerow([i.title, i.severity, i.department.name, i.owner.get_full_name(), i.status, i.due_date])
    elif report_type == 'esg_summary':
        writer.writerow(['Department', 'Environmental', 'Social', 'Governance', 'Total'])
        for s in DepartmentScore.objects.all():
            writer.writerow([s.department.name, s.environmental_score, s.social_score, s.governance_score, s.total_score])

    return response


# ==================== SETTINGS VIEWS ====================

@login_required
def settings_dashboard(request):
    return render(request, 'esg/settings/dashboard.html')


@login_required
def departments(request):
    departments_list = Department.objects.all()
    return render(request, 'esg/settings/departments.html', {'departments': departments_list})


@login_required
def add_department(request):
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Department added successfully!')
            return redirect('esg:departments')
    else:
        form = DepartmentForm()
    return render(request, 'esg/settings/department_form.html', {'form': form, 'title': 'Add Department'})


@login_required
def edit_department(request, pk):
    department = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        form = DepartmentForm(request.POST, instance=department)
        if form.is_valid():
            form.save()
            messages.success(request, 'Department updated successfully!')
            return redirect('esg:departments')
    else:
        form = DepartmentForm(instance=department)
    return render(request, 'esg/settings/department_form.html', {'form': form, 'title': 'Edit Department'})


@login_required
def delete_department(request, pk):
    department = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        department.delete()
        messages.success(request, 'Department deleted successfully!')
    return redirect('esg:departments')


@login_required
def categories(request):
    categories_list = Category.objects.all()
    return render(request, 'esg/settings/categories.html', {'categories': categories_list})


@login_required
def add_category(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category added successfully!')
            return redirect('esg:categories')
    else:
        form = CategoryForm()
    return render(request, 'esg/settings/category_form.html', {'form': form, 'title': 'Add Category'})


@login_required
def edit_category(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category updated successfully!')
            return redirect('esg:categories')
    else:
        form = CategoryForm(instance=category)
    return render(request, 'esg/settings/category_form.html', {'form': form, 'title': 'Edit Category'})


@login_required
def delete_category(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        category.delete()
        messages.success(request, 'Category deleted successfully!')
    return redirect('esg:categories')


@login_required
def esg_configuration(request):
    config, _ = ESGConfiguration.objects.get_or_create(
        pk=1,
        defaults={'organization_name': 'EcoSphere Organization'}
    )

    if request.method == 'POST':
        form = ESGConfigurationForm(request.POST, instance=config)
        if form.is_valid():
            form.save()
            messages.success(request, 'ESG configuration updated successfully!')
            return redirect('esg:esg_configuration')
    else:
        form = ESGConfigurationForm(instance=config)

    return render(request, 'esg/settings/esg_config.html', {'form': form})


@login_required
def notification_settings(request):
    # Get user's notification preferences
    notifications = Notification.objects.filter(recipient=request.user).order_by('-created_at')[:50]
    return render(request, 'esg/settings/notifications.html', {'notifications': notifications})


# ==================== PROFILE VIEWS ====================

@login_required
def user_profile(request):
    profile = request.user.profile
    user_badges = EmployeeBadge.objects.filter(employee=request.user).select_related('badge')
    user_rewards = RewardRedemption.objects.filter(employee=request.user).select_related('reward')

    context = {
        'profile': profile,
        'badges': user_badges,
        'rewards': user_rewards,
    }
    return render(request, 'esg/profile.html', context)


@login_required
def edit_profile(request):
    profile = request.user.profile
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            # Update user info
            user = request.user
            user.first_name = form.cleaned_data['first_name']
            user.last_name = form.cleaned_data['last_name']
            user.email = form.cleaned_data['email']
            user.save()

            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('esg:profile')
    else:
        form = UserProfileForm(instance=profile)

    return render(request, 'esg/edit_profile.html', {'form': form})


@login_required
def notifications(request):
    notifications_list = Notification.objects.filter(recipient=request.user).order_by('-created_at')
    unread_count = notifications_list.filter(is_read=False).count()

    # Mark all as read
    if request.GET.get('mark_all_read'):
        notifications_list.filter(is_read=False).update(is_read=True)
        return redirect('esg:notifications')

    return render(request, 'esg/notifications.html', {
        'notifications': notifications_list,
        'unread_count': unread_count
    })


@login_required
def mark_notification_read(request, pk):
    notification = get_object_or_404(Notification, pk=pk, recipient=request.user)
    notification.is_read = True
    notification.save()
    return redirect('esg:notifications')


# ==================== API VIEWS ====================

@login_required
def dashboard_stats_api(request):
    """API endpoint for dashboard statistics"""
    dept_scores = DepartmentScore.objects.all()

    data = {
        'environmental_score': round(float(dept_scores.aggregate(avg=Avg('environmental_score'))['avg'] or 0), 1),
        'social_score': round(float(dept_scores.aggregate(avg=Avg('social_score'))['avg'] or 0), 1),
        'governance_score': round(float(dept_scores.aggregate(avg=Avg('governance_score'))['avg'] or 0), 1),
        'total_score': round(float(dept_scores.aggregate(avg=Avg('total_score'))['avg'] or 0), 1),
    }
    return JsonResponse(data)


@login_required
def emissions_trend_api(request):
    """API endpoint for emissions trend data"""
    today = timezone.now().date()
    months = []
    emissions = []

    for i in range(11, -1, -1):
        month_date = today - timedelta(days=i*30)
        month_start = month_date.replace(day=1)
        month_emissions = CarbonTransaction.objects.filter(
            transaction_date__year=month_start.year,
            transaction_date__month=month_start.month
        ).aggregate(total=Sum('total_emission'))['total'] or 0
        months.append(month_start.strftime('%b %Y'))
        emissions.append(float(month_emissions))

    return JsonResponse({'months': months, 'emissions': emissions})


@login_required
def department_rankings_api(request):
    """API endpoint for department rankings"""
    rankings = []
    for score in DepartmentScore.objects.select_related('department').order_by('-total_score')[:10]:
        rankings.append({
            'name': score.department.name,
            'total': float(score.total_score),
            'environmental': float(score.environmental_score),
            'social': float(score.social_score),
            'governance': float(score.governance_score),
        })
    return JsonResponse({'rankings': rankings})
