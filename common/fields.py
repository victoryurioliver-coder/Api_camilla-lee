from django.db import models
from rest_framework import serializers


class StrictCharField(serializers.CharField):
    """Texto de verdade: rejeita números/booleanos em vez de converter para string."""

    def to_internal_value(self, data):
        if not isinstance(data, str):
            self.fail("invalid")
        return super().to_internal_value(data)


class SerializerEstrito(serializers.ModelSerializer):
    serializer_field_mapping = {
        **serializers.ModelSerializer.serializer_field_mapping,
        models.CharField: StrictCharField,
        models.TextField: StrictCharField,
    }
