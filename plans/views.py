from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib import messages

from .models import Plan, Invitation
from .forms import PlanForm, InvitationForm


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

    invitations = Invitation.objects.filter(
        plan=plan
    ).select_related('invited_member').order_by('-created_at')

    return render(
        request,
        'plans/plan_detail.html',
        {
            'plan': plan,
            'invitations': invitations,
            'share_url': request.build_absolute_uri(
                reverse('shared_plan', args=[plan.share_token])
            ),
        }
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

@login_required
@user_passes_test(lambda user: user.role == 'member', login_url='/dashboard/creator/')
def explore_plans(request):
    plans = Plan.objects.exclude(
        status='cancelled'
    ).exclude(
        creator=request.user
    ).select_related('creator').order_by('activity_date', 'activity_time')

    return render(request, 'plans/explore_plans.html', {
        'plans': plans,
    })

@login_required
@user_passes_test(lambda user: user.role == 'member', login_url='/dashboard/creator/')
def member_plan_detail(request, plan_id):
    plan = get_object_or_404(
        Plan.objects.exclude(status='cancelled'),
        id=plan_id
    )

    return render(
        request,
        'plans/member_plan_detail.html',
        {'plan': plan}
    )

@login_required
@user_passes_test(is_creator, login_url='/dashboard/member/')
def invite_members(request, plan_id):
    plan = get_object_or_404(
        Plan,
        id=plan_id,
        creator=request.user
    )

    if request.method == 'POST':
        form = InvitationForm(request.POST)

        if form.is_valid():
            members = form.cleaned_data['members']
            invitations_created = 0

            for member in members:
                invitation, created = Invitation.objects.get_or_create(
                    plan=plan,
                    invited_member=member,
                    defaults={
                        'invited_by': request.user,
                    }
                )

                if created:
                    invitations_created += 1

            messages.success(
                request,
                f'{invitations_created} invitation(s) sent successfully!'
            )

            return redirect('my_plans')
    else:
        form = InvitationForm()

    return render(request, 'plans/invite_members.html', {
        'form': form,
        'plan': plan,
    })

@login_required
@user_passes_test(
    lambda user: user.role == 'member',
    login_url='/dashboard/creator/'
)
def my_invitations(request):
    invitations = Invitation.objects.filter(
        invited_member=request.user
    ).select_related(
        'plan',
        'invited_by'
    ).order_by('-created_at')

    return render(
        request,
        'plans/my_invitations.html',
        {'invitations': invitations}
    )

@login_required
@user_passes_test(
    lambda user: user.role == 'member',
    login_url='/dashboard/creator/'
)
def respond_to_invitation(request, invitation_id):
    invitation = get_object_or_404(
        Invitation,
        id=invitation_id,
        invited_member=request.user
    )

    if request.method == 'POST':
        response = request.POST.get('response')

        if response in ['accepted', 'declined']:
            invitation.status = response
            invitation.save(update_fields=['status'])

            messages.success(
                request,
                f'Invitation {response} successfully!'
            )

    return redirect('my_invitations')

def shared_plan(request, share_token):
    plan = get_object_or_404(
        Plan.objects.exclude(status='cancelled'),
        share_token=share_token
    )

    return render(
        request,
        'plans/shared_plan.html',
        {'plan': plan}
    )
