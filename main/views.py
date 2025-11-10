from django.core import paginator
from django.shortcuts import get_object_or_404
from rest_framework import status, request
from rest_framework.pagination import PageNumberPagination
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import Post, Comment, Like
from .serializers import PostSerializer, CommentSerializer, PostLikeSerializer, ArchivePostSerializer
from user.models import Follow


class PaginatedListApiView(APIView):
    pagination_class = PageNumberPagination
    serializer_class = None

    def get_queryset(self):
        raise NotImplementedError("Метод get_queryset должен быть переопределен")

    def get_serializer_class(self):
        if self.serializer_class is None:
            raise NotImplementedError("Нужно указать serializer_class")
        return self.serializer_class

    def get(self):
        queryset = self.get_queryset()
        page = self.pagination_class()
        result_page = paginator.paginate_queryset(queryset, request)
        serializer = self.get_serializer_class()(result_page, many=True, context={"request": request})
        return paginator.get_paginated_response(serializer.data)


class PostsCreateAPIView(APIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = PostSerializer

    def post(self, request):
        serializer = self.serializer_class(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class PostsListAPIView(APIView):

    def get(self, request):
        posts = Post.objects.all().order_by('-created_at')

        paginator = PageNumberPagination()
        result_paginator = paginator.paginate_queryset(posts, request)
        serializer = PostSerializer(result_paginator, many=True)
        return paginator.get_paginated_response(serializer.data)


class PostsDetailAPIView(APIView):

    def get(self, request, post_id):
        post = get_object_or_404(Post, id=post_id)
        serializer = PostSerializer(post)
        return Response(serializer.data)


class PostsUpdateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, post_id):
        post = get_object_or_404(Post, id=post_id)
        serializer = PostSerializer(post, data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)


class PostsDeleteAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, post_id):
        post = get_object_or_404(Post, id=post_id, author=request.user)
        post.delete()
        return Response(status=status.HTTP_200_OK)


class CommentsPostListAPIView(APIView):

    def get(self, request, post_id):
        post = get_object_or_404(Post, id=post_id)
        comments = post.comments.all().order_by('-created_at')

        paginator = PageNumberPagination()
        result_paginator = paginator.paginate_queryset(comments, request)
        serializer = CommentSerializer(result_paginator, many=True)
        return paginator.get_paginated_response(serializer.data)


class CommentsCreateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, post_id):
        post = get_object_or_404(Post, id=post_id)
        serializer = CommentSerializer(data=request.data, context={'request': request, 'post': post})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class PostsCommentUpdateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, post_id ,comment_id):
        post = get_object_or_404(Post, id=post_id)
        comment = get_object_or_404(Comment, id=comment_id, post=post, author=request.user)
        serializer = CommentSerializer(comment, data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)


class PostsCommentDeleteAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, post_id, comment_id):
        post = get_object_or_404(Post, id=post_id)
        comment = get_object_or_404(Comment, id=comment_id, post=post, author=request.user)
        comment.delete()
        return Response({"deleted": True}, status=status.HTTP_200_OK)


class PostsLikesAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, post_id):
        post = get_object_or_404(Post, id=post_id)

        serializer = PostLikeSerializer(data={}, context={'request': request, "post": post})
        serializer.is_valid(raise_exception=True)
        like = serializer.save()
        if like is None:
            return Response({"message": "Лайк удален"}, status=status.HTTP_200_OK)
        return Response({"message": "Лайк поставлен"}, status=status.HTTP_201_CREATED)


class PostLikeDeleteAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, post_id):
        like = get_object_or_404(Like, post=post_id, author=request.user)
        like.delete()
        return Response({"deleted": True}, status=status.HTTP_200_OK)


class ArchivePostAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, post_id):
        post = get_object_or_404(Post, id=post_id, author=request.user)
        serializer = ArchivePostSerializer(post, data={"is_archived": True}, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)
