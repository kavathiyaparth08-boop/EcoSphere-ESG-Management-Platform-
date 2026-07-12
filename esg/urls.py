from django.urls import path
from . import views

app_name = 'esg'

urlpatterns = [
    # Authentication
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),

    # Dashboard
    path('', views.dashboard, name='dashboard'),
    path('dashboard/', views.dashboard, name='dashboard'),

    # Environmental Module
    path('environmental/', views.environmental_dashboard, name='environmental'),
    path('environmental/emission-factors/', views.emission_factors, name='emission_factors'),
    path('environmental/emission-factors/add/', views.add_emission_factor, name='add_emission_factor'),
    path('environmental/emission-factors/<int:pk>/edit/', views.edit_emission_factor, name='edit_emission_factor'),
    path('environmental/emission-factors/<int:pk>/delete/', views.delete_emission_factor, name='delete_emission_factor'),
    path('environmental/carbon-transactions/', views.carbon_transactions, name='carbon_transactions'),
    path('environmental/carbon-transactions/add/', views.add_carbon_transaction, name='add_carbon_transaction'),
    path('environmental/goals/', views.environmental_goals, name='environmental_goals'),
    path('environmental/goals/add/', views.add_environmental_goal, name='add_environmental_goal'),
    path('environmental/goals/<int:pk>/edit/', views.edit_environmental_goal, name='edit_environmental_goal'),
    path('environmental/goals/<int:pk>/delete/', views.delete_environmental_goal, name='delete_environmental_goal'),
    path('environmental/product-profiles/', views.product_profiles, name='product_profiles'),
    path('environmental/product-profiles/add/', views.add_product_profile, name='add_product_profile'),
    path('environmental/product-profiles/<int:pk>/edit/', views.edit_product_profile, name='edit_product_profile'),
    path('environmental/product-profiles/<int:pk>/delete/', views.delete_product_profile, name='delete_product_profile'),

    # Social Module
    path('social/', views.social_dashboard, name='social'),
    path('social/csr-activities/', views.csr_activities, name='csr_activities'),
    path('social/csr-activities/add/', views.add_csr_activity, name='add_csr_activity'),
    path('social/csr-activities/<int:pk>/edit/', views.edit_csr_activity, name='edit_csr_activity'),
    path('social/csr-activities/<int:pk>/delete/', views.delete_csr_activity, name='delete_csr_activity'),
    path('social/csr-activities/<int:pk>/join/', views.join_csr_activity, name='join_csr_activity'),
    path('social/participations/', views.employee_participations, name='employee_participations'),
    path('social/participations/<int:pk>/approve/', views.approve_participation, name='approve_participation'),
    path('social/participations/<int:pk>/reject/', views.reject_participation, name='reject_participation'),
    path('social/diversity/', views.diversity_dashboard, name='diversity_dashboard'),

    # Governance Module
    path('governance/', views.governance_dashboard, name='governance'),
    path('governance/policies/', views.policies, name='policies'),
    path('governance/policies/add/', views.add_policy, name='add_policy'),
    path('governance/policies/<int:pk>/edit/', views.edit_policy, name='edit_policy'),
    path('governance/policies/<int:pk>/delete/', views.delete_policy, name='delete_policy'),
    path('governance/policies/<int:pk>/acknowledge/', views.acknowledge_policy, name='acknowledge_policy'),
    path('governance/policy-acknowledgements/', views.policy_acknowledgements, name='policy_acknowledgements'),
    path('governance/audits/', views.audits, name='audits'),
    path('governance/audits/add/', views.add_audit, name='add_audit'),
    path('governance/audits/<int:pk>/edit/', views.edit_audit, name='edit_audit'),
    path('governance/audits/<int:pk>/delete/', views.delete_audit, name='delete_audit'),
    path('governance/compliance-issues/', views.compliance_issues, name='compliance_issues'),
    path('governance/compliance-issues/add/', views.add_compliance_issue, name='add_compliance_issue'),
    path('governance/compliance-issues/<int:pk>/edit/', views.edit_compliance_issue, name='edit_compliance_issue'),
    path('governance/compliance-issues/<int:pk>/resolve/', views.resolve_compliance_issue, name='resolve_compliance_issue'),

    # Gamification Module
    path('gamification/', views.gamification_dashboard, name='gamification'),
    path('gamification/challenges/', views.challenges, name='challenges'),
    path('gamification/challenges/add/', views.add_challenge, name='add_challenge'),
    path('gamification/challenges/<int:pk>/edit/', views.edit_challenge, name='edit_challenge'),
    path('gamification/challenges/<int:pk>/delete/', views.delete_challenge, name='delete_challenge'),
    path('gamification/challenges/<int:pk>/join/', views.join_challenge, name='join_challenge'),
    path('gamification/challenges/<int:pk>/submit/', views.submit_challenge, name='submit_challenge'),
    path('gamification/challenge-participations/', views.challenge_participations, name='challenge_participations'),
    path('gamification/challenge-participations/<int:pk>/approve/', views.approve_challenge_participation, name='approve_challenge_participation'),
    path('gamification/badges/', views.badges, name='badges'),
    path('gamification/badges/add/', views.add_badge, name='add_badge'),
    path('gamification/rewards/', views.rewards, name='rewards'),
    path('gamification/rewards/add/', views.add_reward, name='add_reward'),
    path('gamification/rewards/<int:pk>/redeem/', views.redeem_reward, name='redeem_reward'),
    path('gamification/leaderboard/', views.leaderboard, name='leaderboard'),

    # Reports Module
    path('reports/', views.reports_dashboard, name='reports'),
    path('reports/environmental/', views.environmental_report, name='environmental_report'),
    path('reports/social/', views.social_report, name='social_report'),
    path('reports/governance/', views.governance_report, name='governance_report'),
    path('reports/esg-summary/', views.esg_summary_report, name='esg_summary_report'),
    path('reports/custom/', views.custom_report, name='custom_report'),
    path('reports/export/<str:report_type>/<str:format_type>/', views.export_report, name='export_report'),

    # Settings Module
    path('settings/', views.settings_dashboard, name='settings'),
    path('settings/departments/', views.departments, name='departments'),
    path('settings/departments/add/', views.add_department, name='add_department'),
    path('settings/departments/<int:pk>/edit/', views.edit_department, name='edit_department'),
    path('settings/departments/<int:pk>/delete/', views.delete_department, name='delete_department'),
    path('settings/categories/', views.categories, name='categories'),
    path('settings/categories/add/', views.add_category, name='add_category'),
    path('settings/categories/<int:pk>/edit/', views.edit_category, name='edit_category'),
    path('settings/categories/<int:pk>/delete/', views.delete_category, name='delete_category'),
    path('settings/esg-config/', views.esg_configuration, name='esg_configuration'),
    path('settings/notifications/', views.notification_settings, name='notification_settings'),

    # Profile
    path('profile/', views.user_profile, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('notifications/', views.notifications, name='notifications'),
    path('notifications/<int:pk>/read/', views.mark_notification_read, name='mark_notification_read'),

    # API Endpoints
    path('api/dashboard-stats/', views.dashboard_stats_api, name='dashboard_stats_api'),
    path('api/emissions-trend/', views.emissions_trend_api, name='emissions_trend_api'),
    path('api/department-rankings/', views.department_rankings_api, name='department_rankings_api'),
]
