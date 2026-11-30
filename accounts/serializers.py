from rest_framework import serializers
from .models import User


class UserSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "role",
            "is_active",
        ]
        read_only_fields = ["id", "username", "role", "is_active"]

class AdminCreateUserSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        min_length=8,
    )

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "password",
            "role",
        ]

    def validate_role(self, value):
        if value not in [
            User.Role.AUDITOR,
            User.Role.TECHNICIAN,
        ]:
            raise serializers.ValidationError(
                "Admin can only create Auditor or Technician accounts."
            )

        return value

    def create(self, validated_data):
        password = validated_data.pop("password")

        return User.objects.create_user(
            password=password,
            **validated_data,
        )

class AdminUpdateUserSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = [
            "email",
            "first_name",
            "last_name",
            "role",
            "is_active",
        ]

    def validate_role(self, value):
        if value not in [
            User.Role.AUDITOR,
            User.Role.TECHNICIAN,
        ]:
            raise serializers.ValidationError(
                "Admin can only assign Auditor or Technician roles."
            )

        return value