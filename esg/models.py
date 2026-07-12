from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from decimal import Decimal
import json


class Department(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
    ]

    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)
    head = models.CharField(max_length=100)
    parent_department = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='sub_departments')
    employee_count = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_full_hierarchy(self):
        hierarchy = [self.name]
        current = self.parent_department
        while current:
            hierarchy.append(current.name)
            current = current.parent_department
        return ' > '.join(reversed(hierarchy))


class Category(models.Model):
    TYPE_CHOICES = [
        ('csr', 'CSR Activity'),
        ('challenge', 'Challenge'),
        ('emission', 'Emission Factor'),
        ('general', 'General'),
    ]

    name = models.CharField(max_length=100)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='general')
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=[('active', 'Active'), ('inactive', 'Inactive')], default='active')

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.get_type_display()})"


class EmissionFactor(models.Model):
    name = models.CharField(max_length=200)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, limit_choices_to={'type': 'emission'})
    factor_value = models.DecimalField(max_digits=15, decimal_places=6, help_text="CO2 equivalent per unit")
    unit = models.CharField(max_length=50, help_text="e.g., kg CO2e/kWh, kg CO2e/km")
    source = models.CharField(max_length=200, blank=True, help_text="Reference source")
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=[('active', 'Active'), ('inactive', 'Inactive')], default='active')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.factor_value} {self.unit})"


class ProductESGProfile(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    carbon_footprint = models.DecimalField(max_digits=15, decimal_places=4, default=0, help_text="kg CO2e")
    sustainability_rating = models.CharField(max_length=20, choices=[
        ('excellent', 'Excellent'),
        ('good', 'Good'),
        ('average', 'Average'),
        ('poor', 'Poor'),
    ], default='average')
    recyclable = models.BooleanField(default=False)
    organic = models.BooleanField(default=False)
    fair_trade = models.BooleanField(default=False)
    supplier_info = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=[('active', 'Active'), ('inactive', 'Inactive')], default='active')

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class EnvironmentalGoal(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('on_track', 'On Track'),
        ('at_risk', 'At Risk'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    name = models.CharField(max_length=200)
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='environmental_goals')
    description = models.TextField(blank=True)
    target_co2 = models.DecimalField(max_digits=15, decimal_places=4, help_text="Target CO2 reduction in tonnes")
    current_co2 = models.DecimalField(max_digits=15, decimal_places=4, default=0, help_text="Current CO2 in tonnes")
    deadline = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    @property
    def progress_percentage(self):
        if self.target_co2 == 0:
            return 0
        progress = (self.current_co2 / self.target_co2) * 100
        return min(round(float(progress), 1), 100)

    @property
    def is_overdue(self):
        return self.deadline < timezone.now().date() and self.status not in ['completed', 'cancelled']


class ESGPolicy(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('under_review', 'Under Review'),
        ('archived', 'Archived'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=50, choices=[
        ('environmental', 'Environmental'),
        ('social', 'Social'),
        ('governance', 'Governance'),
        ('general', 'General'),
    ], default='general')
    version = models.CharField(max_length=20, default='1.0')
    effective_date = models.DateField()
    review_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    document_file = models.FileField(upload_to='policies/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'ESG Policy'
        verbose_name_plural = 'ESG Policies'

    def __str__(self):
        return self.title


class Badge(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    unlock_rule = models.TextField(help_text="JSON rule for auto-unlock conditions")
    icon = models.CharField(max_length=50, default='🏅', help_text="Emoji or icon class")
    points_required = models.PositiveIntegerField(default=0)
    challenges_required = models.PositiveIntegerField(default=0)
    color = models.CharField(max_length=20, default='#28a745')
    status = models.CharField(max_length=20, choices=[('active', 'Active'), ('inactive', 'Inactive')], default='active')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['points_required']

    def __str__(self):
        return self.name

    def check_unlock(self, employee_profile):
        """Check if employee meets badge unlock criteria"""
        if employee_profile.total_xp >= self.points_required:
            if self.challenges_required > 0:
                completed_challenges = ChallengeParticipation.objects.filter(
                    employee=employee_profile.user,
                    status='approved'
                ).count()
                if completed_challenges >= self.challenges_required:
                    return True
            else:
                return True
        return False


class Reward(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('out_of_stock', 'Out of Stock'),
    ]

    name = models.CharField(max_length=200)
    description = models.TextField()
    points_required = models.PositiveIntegerField()
    stock = models.PositiveIntegerField(default=0)
    image = models.ImageField(upload_to='rewards/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-points_required']

    def __str__(self):
        return f"{self.name} ({self.points_required} pts)"

    @property
    def is_available(self):
        return self.status == 'active' and self.stock > 0


class CarbonTransaction(models.Model):
    SOURCE_CHOICES = [
        ('purchase', 'Purchase'),
        ('manufacturing', 'Manufacturing'),
        ('expense', 'Expense'),
        ('fleet', 'Fleet'),
        ('manual', 'Manual Entry'),
    ]

    transaction_id = models.CharField(max_length=50, unique=True)
    source_type = models.CharField(max_length=20, choices=SOURCE_CHOICES)
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='carbon_transactions')
    emission_factor = models.ForeignKey(EmissionFactor, on_delete=models.SET_NULL, null=True, blank=True)
    product = models.ForeignKey(ProductESGProfile, on_delete=models.SET_NULL, null=True, blank=True)
    quantity = models.DecimalField(max_digits=15, decimal_places=4, default=1)
    total_emission = models.DecimalField(max_digits=15, decimal_places=4, help_text="Total CO2e in kg")
    description = models.TextField(blank=True)
    transaction_date = models.DateField(default=timezone.now)
    is_auto_calculated = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-transaction_date']

    def __str__(self):
        return f"{self.transaction_id} - {self.total_emission} kg CO2e"

    def save(self, *args, **kwargs):
        if not self.transaction_id:
            from django.utils import timezone
            import uuid
            self.transaction_id = f"CT-{timezone.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"
        if self.emission_factor and self.quantity:
            self.total_emission = self.emission_factor.factor_value * self.quantity
        super().save(*args, **kwargs)


class CSRActivity(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('open', 'Open'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    title = models.CharField(max_length=200)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, limit_choices_to={'type': 'csr'})
    description = models.TextField()
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='csr_activities')
    points = models.PositiveIntegerField(default=0, help_text="Points awarded for participation")
    evidence_required = models.BooleanField(default=False)
    start_date = models.DateField()
    end_date = models.DateField()
    location = models.CharField(max_length=200, blank=True)
    max_participants = models.PositiveIntegerField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_csr_activities')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'CSR Activity'
        verbose_name_plural = 'CSR Activities'
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    @property
    def participant_count(self):
        return self.participations.filter(approval_status='approved').count()

    @property
    def is_full(self):
        if self.max_participants:
            return self.participant_count >= self.max_participants
        return False


class EmployeeParticipation(models.Model):
    APPROVAL_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    employee = models.ForeignKey(User, on_delete=models.CASCADE, related_name='csr_participations')
    activity = models.ForeignKey(CSRActivity, on_delete=models.CASCADE, related_name='participations')
    proof_file = models.FileField(upload_to='csr_proofs/', blank=True, null=True)
    proof_description = models.TextField(blank=True)
    approval_status = models.CharField(max_length=20, choices=APPROVAL_CHOICES, default='pending')
    points_earned = models.PositiveIntegerField(default=0)
    completion_date = models.DateField(null=True, blank=True)
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_csr')
    approved_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['employee', 'activity']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.employee.get_full_name()} - {self.activity.title}"

    def save(self, *args, **kwargs):
        if self.approval_status == 'approved' and not self.points_earned:
            self.points_earned = self.activity.points
        if self.approval_status == 'approved' and not self.completion_date:
            self.completion_date = timezone.now().date()
        super().save(*args, **kwargs)


class Challenge(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('under_review', 'Under Review'),
        ('completed', 'Completed'),
        ('archived', 'Archived'),
    ]

    DIFFICULTY_CHOICES = [
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
    ]

    title = models.CharField(max_length=200)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, limit_choices_to={'type': 'challenge'})
    description = models.TextField()
    xp_reward = models.PositiveIntegerField(default=0)
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES, default='medium')
    evidence_required = models.BooleanField(default=True)
    deadline = models.DateField()
    max_participants = models.PositiveIntegerField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_challenges')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    @property
    def is_overdue(self):
        return self.deadline < timezone.now().date() and self.status == 'active'

    @property
    def participant_count(self):
        return self.challenge_participations.filter(status='approved').count()


class ChallengeParticipation(models.Model):
    STATUS_CHOICES = [
        ('joined', 'Joined'),
        ('in_progress', 'In Progress'),
        ('submitted', 'Submitted'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    challenge = models.ForeignKey(Challenge, on_delete=models.CASCADE, related_name='challenge_participations')
    employee = models.ForeignKey(User, on_delete=models.CASCADE, related_name='challenge_participations')
    progress = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(100)])
    proof_file = models.FileField(upload_to='challenge_proofs/', blank=True, null=True)
    proof_description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='joined')
    xp_awarded = models.PositiveIntegerField(default=0)
    submitted_at = models.DateTimeField(null=True, blank=True)
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_challenges')
    approved_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['challenge', 'employee']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.employee.get_full_name()} - {self.challenge.title}"

    def save(self, *args, **kwargs):
        if self.status == 'approved' and not self.xp_awarded:
            self.xp_awarded = self.challenge.xp_reward
        if self.status == 'submitted' and not self.submitted_at:
            self.submitted_at = timezone.now()
        super().save(*args, **kwargs)


class PolicyAcknowledgement(models.Model):
    employee = models.ForeignKey(User, on_delete=models.CASCADE, related_name='policy_acknowledgements')
    policy = models.ForeignKey(ESGPolicy, on_delete=models.CASCADE, related_name='acknowledgements')
    acknowledged = models.BooleanField(default=False)
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        unique_together = ['employee', 'policy']
        ordering = ['-acknowledged_at']

    def __str__(self):
        return f"{self.employee.get_full_name()} - {self.policy.title}"

    def save(self, *args, **kwargs):
        if self.acknowledged and not self.acknowledged_at:
            self.acknowledged_at = timezone.now()
        super().save(*args, **kwargs)


class Audit(models.Model):
    STATUS_CHOICES = [
        ('planned', 'Planned'),
        ('in_progress', 'In Progress'),
        ('under_review', 'Under Review'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    title = models.CharField(max_length=200)
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='audits')
    auditor = models.CharField(max_length=100)
    audit_date = models.DateField()
    description = models.TextField(blank=True)
    findings = models.TextField(blank=True)
    recommendations = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='planned')
    report_file = models.FileField(upload_to='audit_reports/', blank=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_audits')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-audit_date']

    def __str__(self):
        return self.title

    @property
    def issue_count(self):
        return self.compliance_issues.count()

    @property
    def open_issue_count(self):
        return self.compliance_issues.filter(status='open').count()


class ComplianceIssue(models.Model):
    SEVERITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]

    STATUS_CHOICES = [
        ('open', 'Open'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),
    ]

    audit = models.ForeignKey(Audit, on_delete=models.CASCADE, related_name='compliance_issues', null=True, blank=True)
    title = models.CharField(max_length=200)
    description = models.TextField()
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default='medium')
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='compliance_issues')
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='owned_issues')
    due_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    resolution_notes = models.TextField(blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    overdue_notified = models.BooleanField(default=False, help_text="True once an overdue notification has been sent to the owner")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    @property
    def is_overdue(self):
        return self.due_date < timezone.now().date() and self.status in ['open', 'in_progress']

    def save(self, *args, **kwargs):
        if self.status in ['resolved', 'closed'] and not self.resolved_at:
            self.resolved_at = timezone.now()
        # Reset the overdue flag if the issue is no longer open/overdue,
        # so a re-opened issue can be flagged again in the future.
        if self.status not in ['open', 'in_progress']:
            self.overdue_notified = False
        super().save(*args, **kwargs)


class DepartmentScore(models.Model):
    department = models.OneToOneField(Department, on_delete=models.CASCADE, related_name='score')
    environmental_score = models.DecimalField(max_digits=5, decimal_places=2, default=0, validators=[MinValueValidator(0), MaxValueValidator(100)])
    social_score = models.DecimalField(max_digits=5, decimal_places=2, default=0, validators=[MinValueValidator(0), MaxValueValidator(100)])
    governance_score = models.DecimalField(max_digits=5, decimal_places=2, default=0, validators=[MinValueValidator(0), MaxValueValidator(100)])
    total_score = models.DecimalField(max_digits=5, decimal_places=2, default=0, validators=[MinValueValidator(0), MaxValueValidator(100)])
    calculated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-total_score']

    def __str__(self):
        return f"{self.department.name} - {self.total_score}"

    def calculate_total(self):
        # Default weights: Environmental 40%, Social 30%, Governance 30%
        # Prefer the org-wide ESGConfiguration (editable from Settings -> ESG
        # Configuration) so that changing the weights there actually has an
        # effect. Fall back to settings.ESG_CONFIG, then hard defaults.
        from django.conf import settings

        config = ESGConfiguration.objects.first()
        if config:
            env_weight = Decimal(str(config.env_weight))
            social_weight = Decimal(str(config.social_weight))
            gov_weight = Decimal(str(config.gov_weight))
        else:
            defaults = getattr(settings, 'ESG_CONFIG', {})
            env_weight = Decimal(str(defaults.get('ENV_WEIGHT', 0.40)))
            social_weight = Decimal(str(defaults.get('SOCIAL_WEIGHT', 0.30)))
            gov_weight = Decimal(str(defaults.get('GOV_WEIGHT', 0.30)))

        self.total_score = (
            self.environmental_score * env_weight +
            self.social_score * social_weight +
            self.governance_score * gov_weight
        )
        self.save()

    # ------------------------------------------------------------------
    # Score engine
    #
    # The E/S/G component scores are recomputed from live operational data
    # so that the dashboards and reports reflect real activity instead of
    # always showing 0. The exact formulas are a reasonable, documented
    # interpretation of the brief (no formula was specified there):
    #
    #   Environmental = average progress % of the department's
    #                   Environmental Goals (0 if it has none yet).
    #   Social        = % of the department's headcount that has at least
    #                   one *approved* CSR participation, capped at 100.
    #   Governance    = 100, minus a penalty for each open/in-progress
    #                   Compliance Issue (bigger penalty for higher
    #                   severity, doubled if the issue is overdue).
    # ------------------------------------------------------------------
    SEVERITY_PENALTY = {'low': 5, 'medium': 10, 'high': 20, 'critical': 35}

    @classmethod
    def recalculate_for_department(cls, department):
        score, _ = cls.objects.get_or_create(department=department)

        # Environmental: average goal progress
        goals = department.environmental_goals.exclude(status='cancelled')
        if goals.exists():
            env_score = sum(g.progress_percentage for g in goals) / goals.count()
        else:
            env_score = 0
        score.environmental_score = round(Decimal(str(env_score)), 2)

        # Social: employee engagement rate on approved CSR participation
        headcount = department.employee_count or 0
        if headcount > 0:
            engaged = EmployeeParticipation.objects.filter(
                activity__department=department,
                approval_status='approved'
            ).values('employee').distinct().count()
            social_score = min(100, (engaged / headcount) * 100)
        else:
            social_score = 0
        score.social_score = round(Decimal(str(social_score)), 2)

        # Governance: start at 100, deduct for unresolved compliance issues
        gov_score = 100
        today = timezone.now().date()
        open_issues = department.compliance_issues.filter(status__in=['open', 'in_progress'])
        for issue in open_issues:
            penalty = cls.SEVERITY_PENALTY.get(issue.severity, 10)
            if issue.due_date < today:
                penalty *= 2
            gov_score -= penalty
        gov_score = max(0, gov_score)
        score.governance_score = round(Decimal(str(gov_score)), 2)

        score.calculate_total()
        return score

    @classmethod
    def recalculate_all(cls):
        for department in Department.objects.all():
            cls.recalculate_for_department(department)


class EmployeeProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True, related_name='employees')
    employee_id = models.CharField(max_length=50, unique=True, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    position = models.CharField(max_length=100, blank=True)
    total_xp = models.PositiveIntegerField(default=0)
    total_points = models.PositiveIntegerField(default=0)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    joined_date = models.DateField(default=timezone.now)
    is_department_head = models.BooleanField(default=False)

    class Meta:
        ordering = ['-total_xp']

    def __str__(self):
        return f"{self.user.get_full_name()} ({self.employee_id or 'N/A'})"

    def update_scores(self):
        # Calculate total XP from challenge participations
        challenge_xp = ChallengeParticipation.objects.filter(
            employee=self.user,
            status='approved'
        ).aggregate(total=models.Sum('xp_awarded'))['total'] or 0

        # Calculate total points from CSR participations
        csr_points = EmployeeParticipation.objects.filter(
            employee=self.user,
            approval_status='approved'
        ).aggregate(total=models.Sum('points_earned'))['total'] or 0

        self.total_xp = challenge_xp
        self.total_points = csr_points
        self.save()


class EmployeeBadge(models.Model):
    employee = models.ForeignKey(User, on_delete=models.CASCADE, related_name='earned_badges')
    badge = models.ForeignKey(Badge, on_delete=models.CASCADE, related_name='earned_by')
    earned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['employee', 'badge']
        ordering = ['-earned_at']

    def __str__(self):
        return f"{self.employee.get_full_name()} - {self.badge.name}"


class RewardRedemption(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('fulfilled', 'Fulfilled'),
    ]

    employee = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reward_redemptions')
    reward = models.ForeignKey(Reward, on_delete=models.CASCADE, related_name='redemptions')
    points_used = models.PositiveIntegerField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    requested_at = models.DateTimeField(auto_now_add=True)
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_rewards')
    approved_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-requested_at']

    def __str__(self):
        return f"{self.employee.get_full_name()} - {self.reward.name}"

    def save(self, *args, **kwargs):
        if self.status == 'approved' and not self.approved_at:
            self.approved_at = timezone.now()
            # Deduct points from employee
            profile = self.employee.profile
            profile.total_points -= self.points_used
            profile.save()
            # Reduce stock
            self.reward.stock -= 1
            self.reward.save()
        super().save(*args, **kwargs)


class ESGConfiguration(models.Model):
    organization_name = models.CharField(max_length=200, default='EcoSphere Organization')
    env_weight = models.DecimalField(max_digits=3, decimal_places=2, default=0.40, validators=[MinValueValidator(0), MaxValueValidator(1)])
    social_weight = models.DecimalField(max_digits=3, decimal_places=2, default=0.30, validators=[MinValueValidator(0), MaxValueValidator(1)])
    gov_weight = models.DecimalField(max_digits=3, decimal_places=2, default=0.30, validators=[MinValueValidator(0), MaxValueValidator(1)])
    auto_emission_calculation = models.BooleanField(default=False)
    require_evidence_csr = models.BooleanField(default=False)
    auto_award_badges = models.BooleanField(default=False)
    email_alerts_compliance = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'ESG Configuration'
        verbose_name_plural = 'ESG Configurations'

    def __str__(self):
        return self.organization_name

    def save(self, *args, **kwargs):
        # Ensure only one configuration exists
        if not self.pk and ESGConfiguration.objects.exists():
            return
        super().save(*args, **kwargs)


class Notification(models.Model):
    TYPE_CHOICES = [
        ('compliance', 'Compliance Issue'),
        ('csr_approval', 'CSR Approval'),
        ('challenge_approval', 'Challenge Approval'),
        ('policy_reminder', 'Policy Reminder'),
        ('badge_unlock', 'Badge Unlock'),
        ('general', 'General'),
    ]

    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=200)
    message = models.TextField()
    notification_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='general')
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.recipient.get_full_name()} - {self.title}"
