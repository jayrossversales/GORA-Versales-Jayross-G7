from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test


def is_creator(user):
    return user.role == 'creator'


def is_member(user):
    return user.role == 'member'


@login_required
@user_passes_test(is_creator, login_url='member_dashboard')
def creator_dashboard(request):
    return render(request, 'dashboards/creator_dashboard.html')


@login_required
@user_passes_test(is_member, login_url='creator_dashboard')
def member_dashboard(request):
    return render(request, 'dashboards/member_dashboard.html')
