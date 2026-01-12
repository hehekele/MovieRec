"""
URL configuration for MovieRec project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from . import views

urlpatterns = [
    path("login/", views.login_user, name='login'),
    path("register/", views.register, name='register'),
    path("logout/", views.logout_user, name='logout'),
    path("front_index/", views.front_index, name='front_index'),
    path("rankings/", views.movie_rankings, name='movie_rankings'),
    path("movies/", views.movie_list, name='movie_list'),
    path("movie/<int:movie_id>/", views.movie_detail, name='movie_detail'),
    path("dashboard/", views.data_dashboard, name='data_dashboard'),
    path("movie/<int:movie_id>/ai-analysis/", views.movie_ai_analysis, name='movie_ai_analysis'),
    path("movie/<int:movie_id>/visual-kit/", views.movie_visual_kit, name='movie_visual_kit'),
    path("", views.front_index), 
]
