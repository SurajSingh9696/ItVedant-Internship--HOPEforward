from django.apps import AppConfig


class CoreConfig(AppConfig):
    default_auto_field = 'django_mongodb_backend.fields.ObjectIdAutoField'
    name = 'core'

    def ready(self):
        from ngo_cms.drf_mongo import patch_drf_for_mongodb
        patch_drf_for_mongodb()
