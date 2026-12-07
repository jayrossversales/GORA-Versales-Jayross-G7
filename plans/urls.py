from django.urls import path
from . import views

urlpatterns = [
    path('create/', views.create_plan, name='create_plan'),
    path('<int:plan_id>/invite/', views.invite_members, name='invite_members'),
    path('<int:plan_id>/suggestions/', views.plan_suggestions, name='plan_suggestions'),
    path('<int:plan_id>/voting/', views.plan_voting, name='plan_voting'),
    path('my-invitations/', views.my_invitations, name='my_invitations'),
    path('invitations/<int:invitation_id>/respond/', views.respond_to_invitation, name='respond_to_invitation'),
    path('my-plans/', views.my_plans, name='my_plans'),
    path('share/<uuid:share_token>/', views.shared_plan, name='shared_plan'),
    path('edit/<int:plan_id>/', views.edit_plan, name='edit_plan'),
    path('delete/<int:plan_id>/', views.delete_plan, name='delete_plan'),
    path('explore/', views.explore_plans, name='explore_plans'),
    path('explore/<int:plan_id>/', views.member_plan_detail, name='member_plan_detail'),
    path('<int:plan_id>/', views.plan_detail, name='plan_detail'),
]