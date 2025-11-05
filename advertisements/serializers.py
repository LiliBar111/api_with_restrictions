from django.contrib.auth.models import User
from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from advertisements.models import Advertisement


class UserSerializer(serializers.ModelSerializer):
    """Serializer для пользователя."""

    class Meta:
        model = User
        fields = ('id', 'username', 'first_name', 'last_name')


class AdvertisementSerializer(serializers.ModelSerializer):
    """Serializer для объявления."""
    creator = UserSerializer(read_only=True)

    class Meta:
        model = Advertisement
        fields = ('id', 'title', 'description', 'creator', 'status', 'created_at')

    def create(self, validated_data):
        validated_data["creator"] = self.context["request"].user
        return super().create(validated_data)

    def validate(self, data):
        request = self.context.get('request')
        if request and request.user:
            if not self.instance:
                open_ads = Advertisement.objects.filter(creator=request.user, status='OPEN').count()
                if open_ads >= 10:
                    raise ValidationError("You cannot have more than 10 open advertisements.")
            elif data.get('status') == 'OPEN' and self.instance.status != 'OPEN':
                open_ads = Advertisement.objects.filter(creator=request.user, status='OPEN').count()
                if open_ads >= 10:
                    raise ValidationError("You cannot have more than 10 open advertisements.")
        return data
