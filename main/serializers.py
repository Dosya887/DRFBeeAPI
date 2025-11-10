from django.shortcuts import get_object_or_404
from drf_yasg.openapi import Response
from rest_framework import serializers, status
from .models import Post, Comment, Like


class PostSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    likes_count = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = ['id', 'title', 'content', 'image_url', 'image', 'created_at', 'is_archived', 'likes_count']
        read_only_fields = ['id', 'created_at', 'is_archived', 'likes_count', 'image_url']

    def get_likes_count(self, obj):
        return f"Количество лайков: {Like.objects.filter(post=obj).count()}"

    def get_image_url(self, obj):
        if obj.image:
            return obj.image.url
        return None

    def create(self, validated_data):
        request = self.context['request']
        image = validated_data.pop('image', None)
        post = Post.objects.create(author=request.user, **validated_data)
        if image:
            post.image = image
            post.save()
        return post

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


class PostArchiveSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        fields = ['is_archived']
        read_only_fields = []


class CommentSerializer(serializers.ModelSerializer):
    author_email = serializers.CharField(source="author.email", read_only=True)
    post = serializers.CharField(read_only=True)

    class Meta:
        model = Comment
        fields = ("id", "post", "author_email", "content", "parent_comment", "created_at")

    def validate_content(self, value):
        if not value.strip():
            raise serializers.ValidationError("Поле не должно быть пустым")
        return value

    def create(self, validated_data):
        request = self.context.get("request")
        post = self.context.get("post")

        comment = Comment.objects.create(
            author = request.user,
            post = post,
            content = validated_data["content"],
        )
        return comment

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
            instance.save()
        return instance


class PostLikeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Like
        fields = ("id", "post", "author")
        read_only_fields = ["id", "author", "post"]

    def create(self, validated_data):
        request = self.context.get("request")
        post = self.context.get("post")
        like, created = Like.objects.get_or_create(post=post, author=request.user)

        return like


class ArchivePostSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        fields = ["is_archived"]

    def update(self, instance, validated_data):
        if instance.is_archived:
            instance.is_archived = False
            instance.save()
            return instance
        else:
            instance.is_archived = True
            instance.save()
            return instance
