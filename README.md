# GORA – A Social Planning Application

**Course:** CSIT327 – G7  
**Instructor:** Frederick L. Revilleza Jr.  
**Live deployment:** https://gora-f7bv.onrender.com/  
**Direct login:** https://gora-f7bv.onrender.com/accounts/login/  
**GitHub repository:** https://github.com/jayrossversales/GORA-Versales-Jayross-G7

## Overview
GORA is a Django-based social planning application. Plan Creators create plans, invite Members, collect suggestions, and coordinate group decisions through voting or a randomizer when voting ends in a tie or receives no votes.

## Application roles
- **Plan Creator:** creates and manages owned plans, invites Members, controls voting, and may use the randomizer when eligible.
- **Member:** explores plans, responds to invitations, and participates in suggestions and voting after accepting an invitation.

Public registration assigns Member by default. Creator roles are assigned through Django Admin. Django Admin is a separate administrative interface, not a third GORA application role.

## Test accounts
The Creator and Member test accounts have been prepared and login-tested. Replace the placeholders below locally with the designated test-only usernames and passwords before sharing this README with the instructor. No Admin/Superuser test account is currently prepared. Never commit personal or production credentials.

| Application role | Test username | Test password |
|---|---|---|
| Plan Creator | jhae | Versales_122504? |
| Member | fliegerpookading | Moore9824V |

## Main features
- Registration, login, logout, and profile updates
- Creator and Member dashboards
- Plan creation, editing, deletion, and public UUID share links
- Invitations and accept/decline responses
- Explore Plans for eligible Members
- Suggestions by Creators and accepted Members
- One vote per user per plan; votes may be updated while voting is open
- Highest-vote decision when a unique winner exists
- Creator-operated randomizer for a tie or no-vote result after voting closes
- Custom 404 and 500 templates
- Root URL redirects to the login page

## Local setup
1. Clone the repository.
2. Create and activate a Python virtual environment.
3. Install dependencies: `pip install -r requirements.txt`.
4. Configure environment variables for Django and the intended database.
5. Apply migrations: `python manage.py migrate`.
6. For local administrative setup, create a Django superuser only if Django Admin access is needed: `python manage.py createsuperuser`.
7. Run locally for development: `python manage.py runserver`.

Do not use SQLite or Django's development server for production.

## Production deployment
- Hosting: Render (Free Web Service)
- Database: hosted PostgreSQL through Supabase
- Build command: `bash build.sh`
- Start command: `gunicorn config.wsgi:application`
- Required environment variables include `SECRET_KEY`, `DEBUG=False`, `DATABASE_URL`, `ALLOWED_HOSTS`, and `CSRF_TRUSTED_ORIGINS`.
- Include the Render hostname in `ALLOWED_HOSTS` and its HTTPS origin in `CSRF_TRUSTED_ORIGINS`.
- WhiteNoise serves collected static assets.
- Production deploys from the `main` branch.
- Render's free instance may spin down after inactivity, resulting in a cold start.

## Main routes
- Root: `/` (redirects to login)
- Login: `/accounts/login/`
- Registration: `/accounts/register/`
- Profile: `/accounts/profile/`
- Creator dashboard: `/dashboard/creator/`
- Member dashboard: `/dashboard/member/`
- Creator plans: `/plans/my-plans/`
- Explore plans: `/plans/explore/`
- Invitations: `/plans/my-invitations/`
- Django Admin: `/admin/` (requires an administrative account)

## Git workflow
Create feature or documentation branches from `develop`, open pull requests into `develop`, then merge `develop` into `main` for release. Use `deploy/<task>` for deployment work and `fix/<issue>` for bug fixes.

## Evaluation checklist
- Open the public deployment in a private/incognito browser.
- Sign in using the Creator and Member test accounts.
- Verify plan creation, invitations, accepted-member access, suggestions, voting, and decision finalization.
- Verify static assets and the custom 404 page.
- Confirm the public repository contains the final SRS in `docs/`.
- Keep the deployment available until grades are released.
