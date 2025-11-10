import random
from sqlite3 import IntegrityError

from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import BasePermission
from rest_framework.pagination import PageNumberPagination
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.core.mail import send_mail
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken


from .models import User, Follow
from .serializers import RegisterSerializer, UserSerializer, UserFollowSerializer, UserUnfollowSerializer
from main.models import Post
from main.serializers import PostSerializer


def send_verification_email(user):
    code = str(random.randint(100000, 999999))
    user.verification_code = code
    user.save()

    send_mail(
        "InstagramBee — Код подтверждения",
        f"Ваш код: {code}",
        "no-reply@instagrabee.com",
        [user.email]
    )


class RegisterAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        send_verification_email(user)
        return Response({"message": "Пользователь создан. Проверьте email"})


class VerifyCodeAPIView(APIView):
    def post(self, request):
        email = request.data.get("email")
        code = request.data.get("code")

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({"error": "User not found"}, status=400)

        if user.verification_code == code:
            user.verification_code = None
            user.save()
            return Response({"message": "Успешная верификация"})

        return Response({"error": "Неверный код"}, status=400)


class LoginAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        user = authenticate(
            email=request.data.get("email"),
            password=request.data.get("password")
        )
        if not user:
            return Response({"error": "Invalid credentials"}, status=401)

        if user.verification_code:
            return Response({"error": "Email не подтвержден"}, status=403)

        refresh = RefreshToken.for_user(user)
        return Response({
            "refresh": str(refresh),
            "access": str(refresh.access_token),
            "user": UserSerializer(user).data
        })


class LogoutAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            token = RefreshToken(request.data.get("refresh"))
            token.blacklist()
        except Exception:
            return Response({"error": "Invalid token"}, status=400)

        return Response({"message": "Logout successful"})


class UsersFollowAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, user_id):
        target_user = get_object_or_404(User, id=user_id)

        if target_user == request.user:
            return Response({"message": "На себя нельзя подписыватся"}, status=403)

        serializer = UserFollowSerializer(data={}, context={"request": request, "target_user": target_user})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"message": "Подписка выполнена"}, status=200)


class UsersUnfollowAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, user_id):
        target_user = get_object_or_404(User, id=user_id)

        if target_user == request.user:
            return Response({"message": "На себя нельзя подписыватся"}, status=403)

        serializer = UserUnfollowSerializer(context={"request": request, "target_user": target_user})
        serializer.save()
        return Response({"message": "Отписка выполнена"}, status=200)


class FeedFollowAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        followed_users = Follow.objects.filter(follower=request.user).values_list("following", flat=True)
        posts = Post.objects.filter(author_id__in=followed_users, is_archived=False).order_by("-created_at")

        paginator = PageNumberPagination()
        result_paginator = paginator.paginate_queryset(posts, request)

        serializers = PostSerializer(result_paginator, many=True, context={"request": request})
        return paginator.get_paginated_response(serializers.data)
