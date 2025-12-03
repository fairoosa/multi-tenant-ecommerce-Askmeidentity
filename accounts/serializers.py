from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth.hashers import make_password
from .models import Tenant, User



class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)

        token['role'] = user.role
        token['tenant_id'] = user.tenant.id 
        token['username'] = user.username

        return token


class TenantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tenant
        fields = ['id', 'name', 'domain', 'email', 'phone_number', 'address']

    def validate_email(self, value):
        if Tenant.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already exists for another tenant.")
        return value

    def validate_domain(self, value):
        if Tenant.objects.filter(domain=value).exists():
            raise serializers.ValidationError("Domain is already taken by another tenant.")
        return value

    def validate_name(self, value):
        if Tenant.objects.filter(name=value).exists():
            raise serializers.ValidationError("Tenant name must be unique.")
        return value


class UserRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only = True)
    tenant_id = serializers.IntegerField()

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'role', 'tenant_id', 'profile_image', 'phone_number']

    def validate_tenant_id(self, value):
        if not Tenant.objects.filter(id = value).exists():
            raise serializers.ValidationError("Tenant does not exist.")
        return value

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email is already taken by another user.")
        return value

    
    def create(self, validated_data):
        tenant = Tenant.objects.get(id=validated_data.pop('tenant_id'))
        if tenant.user.count() == 0:
            validated_data['role'] = 'owner'
        else:
            validated_data['role'] = validated_data.get('role', 'customer')
        validated_data['tenant'] = tenant
        validated_data['password'] = make_password(validated_data['password'])

        return  User.objects.create(**validated_data)

