# GORA – Pick a Plan. Let's Go.

## Project Overview

GORA is a web-based social planning application designed to help friends and small groups organize activities in one platform. It provides user account management, role-based dashboards, and group plan management features.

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
- Create and manage group plans.
- View complete details of created plans.
- Edit and delete their own plans.

### Member
- Access the Member Dashboard.
- Access account and profile features.

## Implemented Features

### Account Management
- User registration and login
- Password confirmation and validation
- Secure password hashing through Django
- Role-based dashboard redirection
- Role-based page access
- User profile viewing and editing
- Logout and session management

### Group Plan Management
- Create new group plans
- View a list of created plans
- Edit existing plans
- Delete plans with confirmation
- Set activity date, time, location, and suggested budget
- Manage plan status: Planning, Finalized, Completed, and Cancelled
- Restrict plan management to creators
- Ensure creators can manage only their own plans
- Validate suggested budget values

### Plan Detail View
- View complete information about an individual plan
- Display activity details, budget, status, and timestamps
- Restrict access to the creator who owns the plan

## Installation and Setup

1. Clone the repository:

   ```bash
   git clone https://github.com/jayrossversales/GORA-Versales-Jayross-G7.git
   ```

2. Navigate to the project folder:

   ```bash
   cd GORA-Versales-Jayross-G7
   ```

3. Create and activate a virtual environment:

   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

4. Install the required dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Create a `.env` file in the project root and configure the required environment variables:

   ```env
   SECRET_KEY=your-django-secret-key
   DATABASE_URL=your-database-connection-url
   ```

6. Apply database migrations:

   ```bash
   python manage.py migrate
   ```

7. Start the development server:

   ```bash
   python manage.py runserver
   ```

8. Open the login page in your browser:

   http://127.0.0.1:8000/accounts/login/

## Testing

Run the automated tests for the Group Plan Management feature using:

```bash
python manage.py test plans --settings=config.test_settings
```

The test configuration uses an in-memory SQLite database to run tests independently of the Supabase database.

## Environment and Security

- Keep `.env` out of version control.
- Never upload database credentials or secret keys to GitHub.
- Configure your own environment variables before running the application.

## Project Status

GORA is an academic project currently under development. The Project Development 2 implementation focuses on Group Plan Management and Plan Detail View as its core feature vertical slice.
