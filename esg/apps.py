from django.apps import AppConfig


class EsgConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'esg'
    verbose_name = 'ESG Management'

    def ready(self):
        from . import signals  # noqa: F401
