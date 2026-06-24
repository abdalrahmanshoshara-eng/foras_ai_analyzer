from django.urls import path

from . import views

app_name = "analyzer"

urlpatterns = [
    path("", views.home, name="home"),
    path("api/analyze/", views.analyze_opportunity, name="analyze_opportunity"),
]
