from django.contrib import admin
from django.urls import path
from . import main

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", main.page, name="home"),
    path("quest/<int:quest_id>/", main.claim_quest, name="claim_quest"),
]