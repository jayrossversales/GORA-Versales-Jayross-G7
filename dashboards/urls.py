from django.urls import path
from . import views

urlpatterns = [
    path('creator/', views.creator_dashboard, name='creator_dashboard'),
    path('member/', views.member_dashboard, name='member_dashboard'),
]
