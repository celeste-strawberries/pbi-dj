from django.urls import path
from . import views

urlpatterns = [path("", views.page), path("<slug:module>/", views.page)]
