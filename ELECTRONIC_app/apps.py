from django.apps import AppConfig


class ElectronicAppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'ELECTRONIC_app'

    def ready(self):
        import ELECTRONIC_app.signals
