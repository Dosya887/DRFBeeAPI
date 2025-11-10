from django.contrib import admin
from django.urls import path, include
from rest_framework.permissions import AllowAny
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from django.conf import settings
from django.conf.urls.static import static


schema_view = get_schema_view(
    openapi.Info(
        title="InstagramBee API",
        default_version="v1",
    ),
    public=True,
    permission_classes=(AllowAny,),
)


urlpatterns = [
    path("admin/", admin.site.urls),

    path("api/v1/user/", include("user.urls")),
    path("api/v1/posts/", include("main.urls")),

    path("swagger/", schema_view.with_ui("swagger"), name="swagger"),
    path("swagger.json/", schema_view.without_ui(), name="swagger-json"),
]


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
