from django import forms
from django.contrib.auth.models import User
from .models import (
    Department, Category, EmissionFactor, ProductESGProfile, EnvironmentalGoal,
    ESGPolicy, Badge, Reward, CarbonTransaction, CSRActivity, EmployeeParticipation,
    Challenge, ChallengeParticipation, Audit, ComplianceIssue,
    DepartmentScore, EmployeeProfile, RewardRedemption, ESGConfiguration, Notification
)


class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['name', 'code', 'head', 'parent_department', 'employee_count', 'status']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'code': forms.TextInput(attrs={'class': 'form-control'}),
            'head': forms.TextInput(attrs={'class': 'form-control'}),
            'parent_department': forms.Select(attrs={'class': 'form-select'}),
            'employee_count': forms.NumberInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'type', 'description', 'status']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'type': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }


class EmissionFactorForm(forms.ModelForm):
    class Meta:
        model = EmissionFactor
        fields = ['name', 'category', 'factor_value', 'unit', 'source', 'description', 'status']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'factor_value': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.000001'}),
            'unit': forms.TextInput(attrs={'class': 'form-control'}),
            'source': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }


class ProductESGProfileForm(forms.ModelForm):
    class Meta:
        model = ProductESGProfile
        fields = ['name', 'description', 'carbon_footprint', 'sustainability_rating',
                  'recyclable', 'organic', 'fair_trade', 'supplier_info', 'status']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'carbon_footprint': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.0001'}),
            'sustainability_rating': forms.Select(attrs={'class': 'form-select'}),
            'recyclable': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'organic': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'fair_trade': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'supplier_info': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }


class EnvironmentalGoalForm(forms.ModelForm):
    class Meta:
        model = EnvironmentalGoal
        fields = ['name', 'department', 'description', 'target_co2', 'deadline', 'status']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'department': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'target_co2': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.0001'}),
            'deadline': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }


class CSRActivityForm(forms.ModelForm):
    class Meta:
        model = CSRActivity
        fields = ['title', 'category', 'description', 'department', 'points', 'evidence_required', 
                  'start_date', 'end_date', 'location', 'max_participants', 'status']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'department': forms.Select(attrs={'class': 'form-select'}),
            'points': forms.NumberInput(attrs={'class': 'form-control'}),
            'evidence_required': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'start_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'end_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'max_participants': forms.NumberInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }


class EmployeeParticipationForm(forms.ModelForm):
    class Meta:
        model = EmployeeParticipation
        fields = ['proof_file', 'proof_description']
        widgets = {
            'proof_file': forms.FileInput(attrs={'class': 'form-control'}),
            'proof_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class ParticipationApprovalForm(forms.ModelForm):
    class Meta:
        model = EmployeeParticipation
        fields = ['approval_status', 'points_earned', 'notes']
        widgets = {
            'approval_status': forms.Select(attrs={'class': 'form-select'}),
            'points_earned': forms.NumberInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class ChallengeForm(forms.ModelForm):
    class Meta:
        model = Challenge
        fields = ['title', 'category', 'description', 'xp_reward', 'difficulty', 
                  'evidence_required', 'deadline', 'max_participants', 'status']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'xp_reward': forms.NumberInput(attrs={'class': 'form-control'}),
            'difficulty': forms.Select(attrs={'class': 'form-select'}),
            'evidence_required': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'deadline': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'max_participants': forms.NumberInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }


class ChallengeParticipationForm(forms.ModelForm):
    class Meta:
        model = ChallengeParticipation
        fields = ['progress', 'proof_file', 'proof_description']
        widgets = {
            'progress': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 100}),
            'proof_file': forms.FileInput(attrs={'class': 'form-control'}),
            'proof_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class ESGPolicyForm(forms.ModelForm):
    class Meta:
        model = ESGPolicy
        fields = ['title', 'description', 'category', 'version', 'effective_date', 'review_date', 'status', 'document_file']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'version': forms.TextInput(attrs={'class': 'form-control'}),
            'effective_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'review_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'document_file': forms.FileInput(attrs={'class': 'form-control'}),
        }


class AuditForm(forms.ModelForm):
    class Meta:
        model = Audit
        fields = ['title', 'department', 'auditor', 'audit_date', 'description', 'status']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'department': forms.Select(attrs={'class': 'form-select'}),
            'auditor': forms.TextInput(attrs={'class': 'form-control'}),
            'audit_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }


class ComplianceIssueForm(forms.ModelForm):
    class Meta:
        model = ComplianceIssue
        fields = ['audit', 'title', 'description', 'severity', 'department', 'owner', 'due_date', 'status']
        widgets = {
            'audit': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'severity': forms.Select(attrs={'class': 'form-select'}),
            'department': forms.Select(attrs={'class': 'form-select'}),
            'owner': forms.Select(attrs={'class': 'form-select'}),
            'due_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }


class CarbonTransactionForm(forms.ModelForm):
    class Meta:
        model = CarbonTransaction
        fields = ['source_type', 'department', 'emission_factor', 'product', 'quantity', 'description', 'transaction_date']
        widgets = {
            'source_type': forms.Select(attrs={'class': 'form-select'}),
            'department': forms.Select(attrs={'class': 'form-select'}),
            'emission_factor': forms.Select(attrs={'class': 'form-select'}),
            'product': forms.Select(attrs={'class': 'form-select'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.0001'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'transaction_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }


class RewardForm(forms.ModelForm):
    class Meta:
        model = Reward
        fields = ['name', 'description', 'points_required', 'stock', 'image', 'status']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'points_required': forms.NumberInput(attrs={'class': 'form-control'}),
            'stock': forms.NumberInput(attrs={'class': 'form-control'}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }


class BadgeForm(forms.ModelForm):
    class Meta:
        model = Badge
        fields = ['name', 'description', 'unlock_rule', 'icon', 'points_required', 'challenges_required', 'color', 'status']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'unlock_rule': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'icon': forms.TextInput(attrs={'class': 'form-control'}),
            'points_required': forms.NumberInput(attrs={'class': 'form-control'}),
            'challenges_required': forms.NumberInput(attrs={'class': 'form-control'}),
            'color': forms.TextInput(attrs={'class': 'form-control', 'type': 'color'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }


class ESGConfigurationForm(forms.ModelForm):
    class Meta:
        model = ESGConfiguration
        fields = ['organization_name', 'env_weight', 'social_weight', 'gov_weight',
                  'auto_emission_calculation', 'require_evidence_csr', 
                  'auto_award_badges', 'email_alerts_compliance']
        widgets = {
            'organization_name': forms.TextInput(attrs={'class': 'form-control'}),
            'env_weight': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': 0, 'max': 1}),
            'social_weight': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': 0, 'max': 1}),
            'gov_weight': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': 0, 'max': 1}),
            'auto_emission_calculation': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'require_evidence_csr': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'auto_award_badges': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'email_alerts_compliance': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class UserProfileForm(forms.ModelForm):
    first_name = forms.CharField(max_length=30, widget=forms.TextInput(attrs={'class': 'form-control'}))
    last_name = forms.CharField(max_length=30, widget=forms.TextInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control'}))

    class Meta:
        model = EmployeeProfile
        fields = ['employee_id', 'department', 'phone', 'position', 'avatar']
        widgets = {
            'employee_id': forms.TextInput(attrs={'class': 'form-control'}),
            'department': forms.Select(attrs={'class': 'form-select'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'position': forms.TextInput(attrs={'class': 'form-control'}),
            'avatar': forms.FileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user:
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name
            self.fields['email'].initial = self.instance.user.email


class ReportFilterForm(forms.Form):
    date_from = forms.DateField(required=False, widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}))
    date_to = forms.DateField(required=False, widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}))
    department = forms.ModelChoiceField(queryset=Department.objects.all(), required=False, widget=forms.Select(attrs={'class': 'form-select'}))
    module = forms.ChoiceField(choices=[
        ('', 'All Modules'),
        ('environmental', 'Environmental'),
        ('social', 'Social'),
        ('governance', 'Governance'),
        ('gamification', 'Gamification'),
    ], required=False, widget=forms.Select(attrs={'class': 'form-select'}))
    employee = forms.ModelChoiceField(queryset=User.objects.all(), required=False, widget=forms.Select(attrs={'class': 'form-select'}))
    challenge = forms.ModelChoiceField(queryset=Challenge.objects.all(), required=False, widget=forms.Select(attrs={'class': 'form-select'}))
    category = forms.ModelChoiceField(queryset=Category.objects.all(), required=False, widget=forms.Select(attrs={'class': 'form-select'}))
