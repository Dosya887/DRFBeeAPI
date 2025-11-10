from django.urls import path
from .views import RegisterAPIView, LoginAPIView, VerifyCodeAPIView, LogoutAPIView, UsersFollowAPIView, \
    FeedFollowAPIView, UsersUnfollowAPIView

urlpatterns = [
    path("register/", RegisterAPIView.as_view()),
    path("login/", LoginAPIView.as_view()),
    path("verify-code/", VerifyCodeAPIView.as_view()),
    path("logout/", LogoutAPIView.as_view()),
    path("<int:user_id>/follow/", UsersFollowAPIView.as_view()),
    path("<int:user_id>/unfollow/", UsersUnfollowAPIView.as_view()),
    path("following/posts/", FeedFollowAPIView.as_view()),
]
