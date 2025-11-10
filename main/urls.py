from django.urls import path
from .views import PostsListAPIView, ArchivePostAPIView, PostsUpdateAPIView, PostsCreateAPIView, \
    PostsDeleteAPIView, CommentsCreateAPIView, PostsDetailAPIView, CommentsPostListAPIView, \
    PostsCommentUpdateAPIView, PostsLikesAPIView, PostLikeDeleteAPIView, PostsCommentDeleteAPIView


urlpatterns = [
    path("", PostsListAPIView.as_view(), name="list_post"),
    path("<int:post_id>/detail/",PostsDetailAPIView.as_view(), name="detail_post"),
    path("create/", PostsCreateAPIView.as_view(), name="create_post"),
    path("<int:post_id>/update/", PostsUpdateAPIView.as_view(), name="update_post"),
    path("<int:post_id>/comments/", CommentsPostListAPIView.as_view(), name="list_comment"),
    path("<int:post_id>/comment/create/", CommentsCreateAPIView.as_view(), name="create_comment"),
    path("<int:post_id>/like/", PostsLikesAPIView.as_view(), name="like_post"),
    path("<int:post_id>/like/delete/", PostLikeDeleteAPIView.as_view()),
    path("<int:post_id>/delete/", PostsDeleteAPIView.as_view(), name="delete-post"),
    path("<int:post_id>/archive/", ArchivePostAPIView.as_view(), name="archive-post"),
    path("<int:post_id>/<int:comment_id>/update/", PostsCommentUpdateAPIView.as_view(), name="update-comment"),
    path("<int:post_id>/<int:comment_id>/delete/", PostsCommentDeleteAPIView.as_view(), name="delete-comment"),
]
