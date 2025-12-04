from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Product

User = get_user_model()

class ProductSerializer(serializers.ModelSerializer):
    assigned_to = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),   # allow all — we will validate manually
        required=False,
        allow_null=True
    )

    class Meta:
        model = Product
        fields = [
            "id", "sku", "name", "description", "price",
            "stock", "assigned_to", "is_active",
            "created_at", "updated_at", "tenant"
        ]
        read_only_fields = ("tenant",)

    def to_internal_value(self, data):
        """
        Override to give custom validation messages for assigned_to
        BEFORE DRF raises 'Invalid pk'.
        """
        internal = super().to_internal_value(data)

        assigned_id = data.get("assigned_to")

        if assigned_id:
            try:
                user = User.objects.get(id=assigned_id)
            except User.DoesNotExist:
                raise serializers.ValidationError({
                    "assigned_to": "User does not exist."
                })

            request_user = self.context["request"].user
            tenant = request_user.tenant

            # Must belong to same tenant
            if user.tenant != tenant:
                raise serializers.ValidationError({
                    "assigned_to": "User does not belong to this tenant."
                })

            # Must be STAFF
            if user.role != "staff":
                raise serializers.ValidationError({
                    "assigned_to": "Only staff assigned_to is allowed."
                })

        return internal

    def create(self, validated_data):
        validated_data["tenant"] = self.context["request"].user.tenant
        return super().create(validated_data)
