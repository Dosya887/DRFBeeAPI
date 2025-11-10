from django.template.context_processors import request
from rest_framework import serializers
from .models import User, Follow


class UserSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = ("id", "email")


class RegisterSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = ("email", "password")
        extra_kwargs = {"password": {"write_only": True}}

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class UserFollowSerializer(serializers.ModelSerializer):

    class Meta:
        model = Follow
        fields = ("id", "follower", "following")
        read_only_fields = ("id", "follower", "following")

    def create(self, validated_data):
        request = self.context.get("request")
        user = request.user
        target_user = self.context.get("target_user")

        follow_obj, created = Follow.objects.get_or_create(
            follower = user,
            following = target_user,
        )

        if not created:
            raise serializers.ValidationError("Вы уже подписаны")

        return follow_obj


class UserUnfollowSerializer(serializers.Serializer):

        def save(self):
            request = self.context["request"]
            user = request.user
            target_user = self.context["target_user"]

            try:
                follow_obj = Follow.objects.get(follower = user, following = target_user)
                follow_obj.delete()
            except Follow.DoesNotExist:
                raise serializers.ValidationError("Вы не были подписаны")
