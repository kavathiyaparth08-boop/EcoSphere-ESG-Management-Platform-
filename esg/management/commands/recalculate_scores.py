from django.core.management.base import BaseCommand
from esg.models import DepartmentScore


class Command(BaseCommand):
    help = 'Recalculates Environmental / Social / Governance scores for every department.'

    def handle(self, *args, **options):
        DepartmentScore.recalculate_all()
        self.stdout.write(self.style.SUCCESS('Department ESG scores recalculated.'))
