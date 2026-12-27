from django.urls import path

from . import views

app_name = "gallery"
urlpatterns = [
    path("", views.gallery_list, name="list"),
    path("upload/", views.upload, name="upload"),
    path("<int:pk>/like/", views.like, name="like"),
]
