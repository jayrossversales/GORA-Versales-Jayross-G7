from django.urls import path
from . import views

urlpatterns = [
    path('create/', views.create_plan, name='create_plan'),
    path('my-plans/', views.my_plans, name='my_plans'),
    path('<int:plan_id>/', views.plan_detail, name='plan_detail'),
    path('edit/<int:plan_id>/', views.edit_plan, name='edit_plan'),
    path('delete/<int:plan_id>/', views.delete_plan, name='delete_plan'),
]