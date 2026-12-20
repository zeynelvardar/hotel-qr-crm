
# accounts/serializers.py

from rest_framework import serializers
from .models import Staff


class StaffUserSerializer(serializers.ModelSerializer):
    """Serializer for listing and updating staff member information."""
    class Meta:
        model = Staff
        fields = [
            'id',
            'username',
            'email',
            'first_name',
            'last_name',
            'role',
            'is_active',
            'created_at' if hasattr(Staff, 'created_at') else 'date_joined',
        ]
        read_only_fields = ['id', 'created_at' if hasattr(Staff, 'created_at') else 'date_joined']


class StaffCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new staff accounts with secure assignment to the currently active hotel."""
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = Staff
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'role', 'password']
        read_only_fields = ['id']

    def create(self, validated_data):
        password = validated_data.pop('password')
        hotel = self.context['request'].user.hotel
        user = Staff(hotel=hotel, is_staff=True, is_superuser=False, **validated_data)
        user.set_password(password)
        user.save()
        return user


class StaffPasswordResetSerializer(serializers.Serializer):
    """Serializer for resetting a staff member's password."""
    new_password = serializers.CharField(min_length=6, write_only=True)
