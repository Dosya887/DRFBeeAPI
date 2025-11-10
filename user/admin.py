from django.contrib import admin

from main.models import Post
from .models import Follow, User

admin.site.register(Follow)
admin.site.register(Post)
admin.site.register(User)
