from bson import ObjectId
from bson.errors import InvalidId
from django.core.exceptions import ValidationError as DjangoValidationError
from django_mongodb_backend.fields import ObjectIdAutoField, ObjectIdField
from rest_framework import relations, serializers


class ObjectIdSerializerField(serializers.Field):
    """Serialize MongoDB ObjectId primary keys as hex strings."""

    def to_representation(self, value):
        return str(value) if value is not None else None

    def to_internal_value(self, data):
        try:
            return ObjectId(str(data))
        except (InvalidId, TypeError, ValueError):
            raise serializers.ValidationError('Invalid ObjectId.')


def patch_drf_for_mongodb():
    """Register MongoDB ObjectId field support on DRF ModelSerializer and relations."""
    serializers.ModelSerializer.serializer_field_mapping[ObjectIdAutoField] = ObjectIdSerializerField
    serializers.ModelSerializer.serializer_field_mapping[ObjectIdField] = ObjectIdSerializerField

    if not getattr(relations.PrimaryKeyRelatedField, '_mongo_patched', False):
        orig_to_repr = relations.PrimaryKeyRelatedField.to_representation
        orig_to_internal = relations.PrimaryKeyRelatedField.to_internal_value

        def _to_representation(self, value):
            pk = orig_to_repr(self, value)
            return str(pk) if isinstance(pk, ObjectId) else pk

        def _to_internal_value(self, data):
            try:
                return orig_to_internal(self, data)
            except DjangoValidationError:
                self.fail('incorrect_type', data_type=type(data).__name__)

        relations.PrimaryKeyRelatedField.to_representation = _to_representation
        relations.PrimaryKeyRelatedField.to_internal_value = _to_internal_value
        relations.PrimaryKeyRelatedField._mongo_patched = True
