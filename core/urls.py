from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from main.views import *

router = DefaultRouter()
router.register(r'actors', ActorModelViewSet)
router.register(r'movies', MovieModelViewSet)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include(router.urls)),
    path('aktyorlar/', ActorsAPIView.as_view()),
]
