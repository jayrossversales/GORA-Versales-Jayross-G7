from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib import messages
from django.db import models, transaction
import random

from .models import Plan, Invitation, Suggestion, Vote
from .forms import PlanForm, InvitationForm, SuggestionForm, VoteForm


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

    is_accepted_member = Invitation.objects.filter(
        plan=plan,
        invited_member=request.user,
        status='accepted'
    ).exists()

    if not is_accepted_member:
        messages.error(
            request,
            'You must accept an invitation to access this group activity.'
        )
        return redirect('explore_plans')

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

@login_required
def plan_suggestions(request, plan_id):
    plan = get_object_or_404(
        Plan.objects.exclude(status='cancelled'),
        id=plan_id
    )

    # Check whether the user is the plan creator
    is_plan_creator = plan.creator_id == request.user.id

    # Check whether the member has accepted the invitation
    is_accepted_member = Invitation.objects.filter(
        plan=plan,
        invited_member=request.user,
        status='accepted'
    ).exists()

    # Only the creator and accepted members can access suggestions
    if not (is_plan_creator or is_accepted_member):
        messages.error(
            request,
            'You must be the creator or an accepted group member to access suggestions.'
        )

        if request.user.role == 'creator':
            return redirect('creator_dashboard')

        return redirect('member_dashboard')

    if request.method == 'POST':
        form = SuggestionForm(request.POST)

        if form.is_valid():
            suggestion = form.save(commit=False)
            suggestion.plan = plan
            suggestion.submitted_by = request.user
            suggestion.save()

            messages.success(
                request,
                'Your suggestion was submitted successfully!'
            )
            return redirect('plan_suggestions', plan_id=plan.id)
    else:
        form = SuggestionForm()

    suggestions = Suggestion.objects.filter(
        plan=plan
    ).select_related('submitted_by')

    return render(
        request,
        'plans/plan_suggestions.html',
        {
            'plan': plan,
            'form': form,
            'suggestions': suggestions,
            'is_plan_creator': is_plan_creator,
        }
    )

@login_required
def plan_voting(request, plan_id):
    plan = get_object_or_404(
        Plan.objects.exclude(status='cancelled'),
        id=plan_id
    )

    is_plan_creator = plan.creator_id == request.user.id

    is_accepted_member = Invitation.objects.filter(
        plan=plan,
        invited_member=request.user,
        status='accepted'
    ).exists()

    # Only creator and accepted members can access voting
    if not (is_plan_creator or is_accepted_member):
        messages.error(
            request,
            'You must be the creator or an accepted group member to access voting.'
        )

        if request.user.role == 'creator':
            return redirect('creator_dashboard')

        return redirect('member_dashboard')

    # Creator can open or close voting
    if request.method == 'POST' and request.POST.get('action') == 'toggle_voting':
        if not is_plan_creator:
            messages.error(request, 'Only the plan creator can change voting status.')
            return redirect('plan_voting', plan_id=plan.id)

        plan.voting_open = not plan.voting_open

        # Clear previous decision when voting is reopened
        if plan.voting_open:
            plan.selected_suggestion = None
            plan.decision_method = ''

        plan.save(update_fields=[
            'voting_open',
            'selected_suggestion',
            'decision_method'
        ])

        status_message = 'opened' if plan.voting_open else 'closed'

        messages.success(
            request,
            f'Voting has been {status_message} successfully!'
        )

        return redirect('plan_voting', plan_id=plan.id)

    # Get current user's vote
    current_vote = Vote.objects.filter(
        plan=plan,
        voter=request.user
    ).first()

    # Process vote submission
    if request.method == 'POST' and request.POST.get('action') == 'vote':
        if not plan.voting_open:
            messages.error(request, 'Voting is currently closed.')
            return redirect('plan_voting', plan_id=plan.id)

        if plan.selected_suggestion_id:
            messages.error(request, 'The group decision has already been finalized.')
            return redirect('plan_voting', plan_id=plan.id)

        form = VoteForm(request.POST, plan=plan)

        if form.is_valid():
            suggestion = form.cleaned_data['suggestion']

            Vote.objects.update_or_create(
                plan=plan,
                voter=request.user,
                defaults={'suggestion': suggestion}
            )

            messages.success(
                request,
                'Your vote has been submitted successfully!'
            )

            return redirect('plan_voting', plan_id=plan.id)

    else:
        form = VoteForm(plan=plan)

        if current_vote:
            form.fields['suggestion'].initial = current_vote.suggestion_id

    # Get suggestions and their vote counts
    suggestions = list(
        Suggestion.objects.filter(plan=plan).annotate(
            vote_count=models.Count('votes')
        ).order_by('-vote_count', 'title')
    )

    # Determine the decision outcome
    highest_vote_count = max(
        (suggestion.vote_count for suggestion in suggestions),
        default=0
    )

    top_suggestions = [
        suggestion for suggestion in suggestions
        if suggestion.vote_count == highest_vote_count
    ]

    has_votes = highest_vote_count > 0
    has_tie = has_votes and len(top_suggestions) > 1
    has_winner = has_votes and len(top_suggestions) == 1

    # Automatically save a unique winner after voting closes
    if not plan.voting_open and not plan.selected_suggestion_id:
        if has_winner:
            plan.selected_suggestion = top_suggestions[0]
            plan.decision_method = 'voting'
            plan.save(update_fields=[
                'selected_suggestion',
                'decision_method'
            ])

    # Creator-only randomizer
    if request.method == 'POST' and request.POST.get('action') == 'randomize':
        if not is_plan_creator:
            messages.error(request, 'Only the plan creator can use the randomizer.')
            return redirect('plan_voting', plan_id=plan.id)

        if plan.voting_open:
            messages.error(request, 'Close voting before using the randomizer.')
            return redirect('plan_voting', plan_id=plan.id)

        if plan.selected_suggestion_id:
            messages.error(request, 'A group decision has already been finalized.')
            return redirect('plan_voting', plan_id=plan.id)

        if not suggestions:
            messages.error(request, 'There are no suggestions to select.')
            return redirect('plan_voting', plan_id=plan.id)

        # Randomizer resolves ties or selects when nobody voted
        if has_tie or not has_votes:
            candidates = top_suggestions if has_tie else suggestions

            selected = random.choice(candidates)

            with transaction.atomic():
                plan.selected_suggestion = selected
                plan.decision_method = 'randomizer'
                plan.save(update_fields=[
                    'selected_suggestion',
                    'decision_method'
                ])

            messages.success(
                request,
                f'GORA selected "{selected.title}"!'
            )
        else:
            messages.error(
                request,
                'There is already a suggestion with the highest votes.'
            )

        return redirect('plan_voting', plan_id=plan.id)

    return render(
        request,
        'plans/plan_voting.html',
        {
            'plan': plan,
            'form': form,
            'suggestions': suggestions,
            'current_vote': current_vote,
            'is_plan_creator': is_plan_creator,
            'highest_vote_count': highest_vote_count,
            'top_suggestions': top_suggestions,
            'has_votes': has_votes,
            'has_tie': has_tie,
            'has_winner': has_winner,
        }
    )
