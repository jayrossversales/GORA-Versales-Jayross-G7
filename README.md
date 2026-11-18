# GORA – Pick a Plan. Let's Go.

## Project Overview
GORA is a web-based social planning application designed to help friends and small groups organize activities in one platform. It allows users to manage their accounts and access features based on their assigned roles.

## Technologies Used
- Python
- Django
- PostgreSQL
- Supabase
- HTML
- CSS

## User Roles
### Plan Creator
- Access the Plan Creator Dashboard.
- View and manage planning-related sections.

### Member
- Access the Member Dashboard.
- Explore plans and invitations.
- Access voting and profile sections.

## Account Features
- User registration and login
- Password confirmation and validation
- Secure password hashing through Django
- Role-based dashboard redirection
- Role-based page access
- User profile viewing and editing
- Logout and session management

## Installation and Setup

1. Clone the repository.
2. Create and activate a virtual environment.
3. Install the required dependencies.
4. Configure your environment variables.
5. Run database migrations.
6. Start the Django development server.

## Environment Variables
Create a `.env` file in the project root and configure:
- SECRET_KEY
- DEBUG
- DATABASE_URL

Do not upload your `.env` file or database credentials to GitHub.

## Running the Project

```bash
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser.

## Project Status
GORA is currently under development as an academic project.
