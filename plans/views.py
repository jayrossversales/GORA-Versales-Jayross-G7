from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages

from .models import Plan
from .forms import PlanForm


def is_creator(user):
    return user.is_authenticated and user.role == 'creator'


@login_required
@user_passes_test(is_creator, login_url='/dashboard/member/')
def create_plan(request):
    if request.method == 'POST':
        form = PlanForm(request.POST)

        if form.is_valid():
            plan = form.save(commit=False)
            plan.creator = request.user
            plan.save()

            messages.success(request, 'Plan created successfully!')
            return redirect('my_plans')
    else:
        form = PlanForm()

    return render(request, 'plans/plan_form.html', {
        'form': form,
        'page_title': 'Create a Plan',
    })


@login_required
@user_passes_test(is_creator, login_url='/dashboard/member/')
def my_plans(request):
    plans = Plan.objects.filter(creator=request.user).order_by('-created_at')

    return render(request, 'plans/my_plans.html', {
        'plans': plans,
    })

@login_required
@user_passes_test(is_creator, login_url='/dashboard/member/')
def plan_detail(request, plan_id):
    plan = get_object_or_404(
        Plan,
        id=plan_id,
        creator=request.user
    )

    return render(
        request,
        'plans/plan_detail.html',
        {'plan': plan}
    )

@login_required
@user_passes_test(is_creator, login_url='/dashboard/member/')
def edit_plan(request, plan_id):
    plan = get_object_or_404(Plan, id=plan_id, creator=request.user)

    if request.method == 'POST':
        form = PlanForm(request.POST, instance=plan)

        if form.is_valid():
            form.save()
            messages.success(request, 'Plan updated successfully!')
            return redirect('my_plans')
    else:
        form = PlanForm(instance=plan)

    return render(request, 'plans/plan_form.html', {
        'form': form,
        'page_title': 'Edit Plan',
    })


@login_required
@user_passes_test(is_creator, login_url='/dashboard/member/')
def delete_plan(request, plan_id):
    plan = get_object_or_404(Plan, id=plan_id, creator=request.user)

    if request.method == 'POST':
        plan.delete()
        messages.success(request, 'Plan deleted successfully!')
        return redirect('my_plans')

    return render(request, 'plans/confirm_delete.html', {
        'plan': plan,
    })