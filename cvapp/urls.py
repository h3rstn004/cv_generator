from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('create/', views.cv_create, name='cv_create'),
    path('cv/<int:pk>/', views.cv_detail, name='cv_detail'),
    path('cv/<int:pk>/download/', views.cv_download, name='cv_download'),
    path('cv/<int:pk>/delete/', views.cv_delete, name='cv_delete'),
]
