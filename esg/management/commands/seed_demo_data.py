"""
Seeds the database with realistic demo data so every dropdown, dashboard
and report has something to show right after a fresh migrate.

Usage:
    python manage.py seed_demo_data            # add demo data (skips items that already exist by name)
    python manage.py seed_demo_data --flush     # delete all esg data first, then reseed
"""
import datetime
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from django.db import transaction

from esg.models import (
    Department, Category, EmissionFactor, ProductESGProfile, EnvironmentalGoal,
    ESGPolicy, Badge, Reward, CarbonTransaction, CSRActivity, EmployeeParticipation,
    Challenge, ChallengeParticipation, Audit, ComplianceIssue,
    EmployeeProfile, ESGConfiguration, DepartmentScore,
)


class Command(BaseCommand):
    help = 'Seeds demo master + transactional data (departments, categories, emission factors, etc).'

    def add_arguments(self, parser):
        parser.add_argument(
            '--flush', action='store_true',
            help='Delete existing esg app data before seeding (keeps users/auth intact).'
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options['flush']:
            self.stdout.write('Flushing existing ESG data...')
            for model in [
                ComplianceIssue, Audit, ChallengeParticipation, Challenge,
                EmployeeParticipation, CSRActivity, CarbonTransaction,
                EnvironmentalGoal, ProductESGProfile, EmissionFactor,
                ESGPolicy, Reward, Badge, Category, DepartmentScore, Department,
            ]:
                model.objects.all().delete()

        today = timezone.now().date()

        # ---------- Users ----------
        admin, created = User.objects.get_or_create(
            username='admin', defaults={'is_staff': True, 'is_superuser': True, 'first_name': 'Admin', 'last_name': 'User', 'email': 'admin@ecosphere.local'}
        )
        if created:
            admin.set_password('admin123')
            admin.save()
            self.stdout.write(self.style.SUCCESS('Created superuser: admin / admin123'))

        demo_employees_data = [
            ('aditi.rao', 'Aditi', 'Rao'),
            ('karan.shah', 'Karan', 'Shah'),
            ('priya.n', 'Priya', 'Nair'),
        ]
        demo_employees = []
        for username, first, last in demo_employees_data:
            u, created = User.objects.get_or_create(username=username, defaults={
                'first_name': first, 'last_name': last, 'email': f'{username}@ecosphere.local'
            })
            if created:
                u.set_password('demo123')
                u.save()
            demo_employees.append(u)

        # ---------- Departments ----------
        dept_data = [
            ('Manufacturing', 'MFG', 'S. Nair', None, 134),
            ('Logistics', 'LOG', 'R. Iyer', 'MFG', 58),
            ('Corporate', 'COR', 'A. Mehta', None, 41),
            ('Sales', 'SAL', 'V. Kapoor', None, 27),
            ('R&D', 'RND', 'D. Sen', None, 19),
        ]
        departments = {}
        for name, code, head, parent_code, emp_count in dept_data:
            dept, _ = Department.objects.get_or_create(code=code, defaults={
                'name': name, 'head': head, 'employee_count': emp_count, 'status': 'active'
            })
            departments[code] = dept
        for name, code, head, parent_code, emp_count in dept_data:
            if parent_code:
                departments[code].parent_department = departments[parent_code]
                departments[code].save()

        # Assign employees to departments
        for i, u in enumerate(demo_employees):
            dept = list(departments.values())[i % len(departments)]
            EmployeeProfile.objects.get_or_create(
                user=u, defaults={'employee_id': f'EMP{u.id:04d}', 'department': dept}
            )
        EmployeeProfile.objects.get_or_create(user=admin, defaults={'employee_id': f'EMP{admin.id:04d}', 'department': departments['COR']})

        # ---------- Categories ----------
        cat_names = {
            'emission': ['Electricity', 'Fuel', 'Transport', 'Waste'],
            'csr': ['Environment', 'Health', 'Education', 'Community'],
            'challenge': ['Sustainability', 'Wellness', 'Team'],
        }
        categories = {}
        for ctype, names in cat_names.items():
            for name in names:
                cat, _ = Category.objects.get_or_create(name=name, type=ctype)
                categories[(ctype, name)] = cat

        # ---------- Emission Factors ----------
        ef_data = [
            ('Grid Electricity', categories[('emission', 'Electricity')], 0.820000, 'kg CO2e/kWh', 'CEA Grid Emission Factor 2025'),
            ('Diesel Fuel', categories[('emission', 'Fuel')], 2.680000, 'kg CO2e/litre', 'IPCC Guidelines'),
            ('Petrol', categories[('emission', 'Fuel')], 2.310000, 'kg CO2e/litre', 'IPCC Guidelines'),
            ('Road Freight', categories[('emission', 'Transport')], 0.120000, 'kg CO2e/tonne-km', 'DEFRA 2025'),
            ('Landfill Waste', categories[('emission', 'Waste')], 0.450000, 'kg CO2e/kg', 'CPCB Estimate'),
        ]
        emission_factors = []
        for name, cat, val, unit, source in ef_data:
            ef, _ = EmissionFactor.objects.get_or_create(name=name, defaults={
                'category': cat, 'factor_value': val, 'unit': unit, 'source': source, 'status': 'active'
            })
            emission_factors.append(ef)

        # ---------- Product ESG Profiles ----------
        product_data = [
            ('Recycled Steel Beam', 12.5, 'excellent', True, False, False),
            ('Organic Cotton Fabric', 3.2, 'good', True, True, True),
            ('Standard Plastic Casing', 8.9, 'poor', False, False, False),
        ]
        for name, footprint, rating, recyclable, organic, fair_trade in product_data:
            ProductESGProfile.objects.get_or_create(name=name, defaults={
                'carbon_footprint': footprint, 'sustainability_rating': rating,
                'recyclable': recyclable, 'organic': organic, 'fair_trade': fair_trade, 'status': 'active'
            })

        # ---------- Environmental Goals ----------
        goal_data = [
            ('Reduce Fleet Emissions', departments['LOG'], 500, 390, today + datetime.timedelta(days=170), 'active'),
            ('Cut Packaging Waste', departments['MFG'], 120, 98, today + datetime.timedelta(days=80), 'on_track'),
            ('Office Energy Cut', departments['COR'], 80, 80, today - datetime.timedelta(days=10), 'completed'),
        ]
        for name, dept, target, current, deadline, status in goal_data:
            EnvironmentalGoal.objects.get_or_create(name=name, department=dept, defaults={
                'target_co2': target, 'current_co2': current, 'deadline': deadline, 'status': status
            })

        # ---------- Carbon Transactions ----------
        import uuid
        for i in range(15):
            dept = list(departments.values())[i % len(departments)]
            ef = emission_factors[i % len(emission_factors)]
            qty = 10 + i * 5
            CarbonTransaction.objects.get_or_create(
                transaction_id=f'CT-DEMO-{i:03d}',
                defaults={
                    'source_type': ['purchase', 'manufacturing', 'expense', 'fleet', 'manual'][i % 5],
                    'department': dept, 'emission_factor': ef, 'quantity': qty,
                    'total_emission': ef.factor_value * qty,
                    'transaction_date': today - datetime.timedelta(days=i * 7),
                }
            )

        # ---------- CSR Activities ----------
        csr_data = [
            ('Tree Plantation', categories[('csr', 'Environment')], departments['MFG'], 50, True, 'open'),
            ('Blood Donation', categories[('csr', 'Health')], departments['COR'], 40, True, 'open'),
            ('Beach Cleanup', categories[('csr', 'Environment')], departments['LOG'], 30, False, 'open'),
            ('ESG Workshop', categories[('csr', 'Education')], departments['COR'], 30, False, 'completed'),
        ]
        csr_activities = []
        for title, cat, dept, points, evidence, status in csr_data:
            csr, _ = CSRActivity.objects.get_or_create(title=title, defaults={
                'category': cat, 'description': f'{title} organized for team engagement and ESG impact.',
                'department': dept, 'points': points, 'evidence_required': evidence,
                'start_date': today - datetime.timedelta(days=10),
                'end_date': today + datetime.timedelta(days=20),
                'status': status, 'created_by': admin,
            })
            csr_activities.append(csr)

        # Employee participations (some approved, some pending)
        for i, u in enumerate(demo_employees):
            activity = csr_activities[i % len(csr_activities)]
            part, created = EmployeeParticipation.objects.get_or_create(employee=u, activity=activity, defaults={
                'approval_status': 'approved' if i % 2 == 0 else 'pending',
                'proof_description': 'Photo evidence attached.',
                'points_earned': activity.points if i % 2 == 0 else 0,
                'completion_date': today if i % 2 == 0 else None,
            })

        # ---------- Challenges ----------
        challenge_data = [
            ('Sustainability Sprint', categories[('challenge', 'Sustainability')], 200, 'hard', True, 'active'),
            ('Recycle Challenge', categories[('challenge', 'Sustainability')], 80, 'easy', False, 'active'),
            ('Commute Green Week', categories[('challenge', 'Wellness')], 120, 'medium', True, 'draft'),
        ]
        challenges = []
        for title, cat, xp, diff, evidence, status in challenge_data:
            chal, _ = Challenge.objects.get_or_create(title=title, defaults={
                'category': cat, 'description': f'{title}: take action and earn XP.',
                'xp_reward': xp, 'difficulty': diff, 'evidence_required': evidence,
                'deadline': today + datetime.timedelta(days=15), 'status': status, 'created_by': admin,
            })
            challenges.append(chal)

        for i, u in enumerate(demo_employees):
            chal = challenges[i % len(challenges)]
            if chal.status == 'active':
                ChallengeParticipation.objects.get_or_create(challenge=chal, employee=u, defaults={
                    'status': 'approved' if i == 0 else 'joined',
                    'progress': 100 if i == 0 else 20,
                    'xp_awarded': chal.xp_reward if i == 0 else 0,
                })

        # ---------- Badges & Rewards ----------
        badge_data = [
            ('Green Beginner', 'Earned your first XP.', 10, 0, '🌱'),
            ('Carbon Saver', 'Logged consistent carbon reductions.', 50, 0, '🌍'),
            ('Sustainability Champion', 'Reached 150 XP.', 150, 0, '🏆'),
            ('Team Player', 'Completed 3 challenges.', 0, 3, '🤝'),
        ]
        for name, desc, pts, challenges_req, icon in badge_data:
            Badge.objects.get_or_create(name=name, defaults={
                'description': desc, 'unlock_rule': f'{{"xp": {pts}, "challenges": {challenges_req}}}',
                'points_required': pts, 'challenges_required': challenges_req, 'icon': icon,
            })

        reward_data = [
            ('Eco Tote Bag', 30, 25),
            ('Reusable Water Bottle', 50, 15),
            ('Half-Day Off', 300, 5),
            ('Company Swag Kit', 100, 10),
        ]
        for name, points, stock in reward_data:
            Reward.objects.get_or_create(name=name, defaults={
                'description': f'{name} - redeemable with earned points.', 'points_required': points, 'stock': stock,
            })

        # ---------- Policies, Audits, Compliance Issues ----------
        policy_data = [
            ('Anti-Corruption Policy', 'governance', 'active'),
            ('Environmental Compliance Policy', 'environmental', 'active'),
            ('Code of Conduct', 'general', 'active'),
        ]
        for title, cat, status in policy_data:
            ESGPolicy.objects.get_or_create(title=title, defaults={
                'description': f'{title} covering organization-wide standards.',
                'category': cat, 'effective_date': today - datetime.timedelta(days=100), 'status': status,
            })

        audit_data = [
            ('Q2 Waste Audit', departments['MFG'], 'S. Nair', 'completed', '3 minor issues'),
            ('Vendor Compliance Check', departments['COR'], 'R. Iyer', 'under_review', '1 open issue'),
        ]
        audits = []
        for title, dept, auditor, status, findings in audit_data:
            audit, _ = Audit.objects.get_or_create(title=title, defaults={
                'department': dept, 'auditor': auditor, 'audit_date': today - datetime.timedelta(days=20),
                'status': status, 'findings': findings, 'created_by': admin,
            })
            audits.append(audit)

        issue_data = [
            ('Missing MSDS sheets', 'high', departments['MFG'], audits[0], -5, 'open'),
            ('Late vendor disclosure', 'medium', departments['COR'], audits[1], 10, 'open'),
        ]
        for title, severity, dept, audit, due_offset, status in issue_data:
            ComplianceIssue.objects.get_or_create(title=title, defaults={
                'description': f'{title} identified during {audit.title}.',
                'severity': severity, 'department': dept, 'audit': audit, 'owner': admin,
                'due_date': today + datetime.timedelta(days=due_offset), 'status': status,
            })

        # ---------- ESG Configuration ----------
        ESGConfiguration.objects.get_or_create(pk=1, defaults={
            'organization_name': 'EcoSphere Organization',
            'auto_emission_calculation': False,
            'require_evidence_csr': True,
            'auto_award_badges': True,
            'email_alerts_compliance': False,
        })

        # ---------- Recalculate department ESG scores ----------
        DepartmentScore.recalculate_all()

        self.stdout.write(self.style.SUCCESS(
            f'\nDemo data seeded: {Department.objects.count()} departments, '
            f'{Category.objects.count()} categories, {EmissionFactor.objects.count()} emission factors, '
            f'{ProductESGProfile.objects.count()} products, {CarbonTransaction.objects.count()} carbon transactions, '
            f'{CSRActivity.objects.count()} CSR activities, {Challenge.objects.count()} challenges, '
            f'{Badge.objects.count()} badges, {Reward.objects.count()} rewards, '
            f'{ESGPolicy.objects.count()} policies, {Audit.objects.count()} audits, '
            f'{ComplianceIssue.objects.count()} compliance issues.'
        ))
        self.stdout.write(self.style.SUCCESS(
            'Login: admin / admin123 (superuser)  |  aditi.rao / karan.shah / priya.n / demo123 (employees)'
        ))
