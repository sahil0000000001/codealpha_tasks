# CodeAlpha_EventRegistrationSystem

Backend Development Internship - Task 2
Built with Django + Django REST Framework + PostgreSQL

## What it does

A backend for an event registration platform. There are two kinds of users:

- **Organizer** - can create, update, and delete events, and see who has registered
- **Attendee** - can browse events, register for them, and cancel their own registrations

## Tech used

- Django 6 + Django REST Framework
- PostgreSQL (via psycopg2)
- Token authentication (DRF's built in TokenAuthentication)
- python-dotenv for reading DB credentials from a `.env` file

## Project structure

```
CodeAlpha_EventRegistrationSystem/
├── eventreg/          -> project settings, main urls.py
├── accounts/          -> user signup/login, Profile model (role: organizer/attendee)
├── events/            -> Event + Registration models, views, permissions
├── manage.py
├── requirements.txt
├── .env.example
└── README.md
```

## Setup

1. **Clone and create a virtual environment**

```bash
python -m venv venv
source venv/bin/activate      # on Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. **Create the PostgreSQL database**

```sql
CREATE DATABASE event_registration_db;
```

3. **Set up environment variables**

```bash
cp .env.example .env
# then edit .env and put in your real postgres username/password
```

4. **Run migrations and start the server**

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser   # optional, for /admin/ access
python manage.py runserver
```

The API will be available at `http://127.0.0.1:8000/api/`.

## API Endpoints

### Auth

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register/` | Sign up as `organizer` or `attendee`, returns auth token |
| POST | `/api/auth/login/` | Log in with username + password, returns auth token |
| GET | `/api/auth/me/` | Get your own user + profile info |

Registration body example:
```json
{
  "username": "priya",
  "password": "somepassword",
  "role": "organizer"
}
```

For every protected endpoint below, send the token in headers:
```
Authorization: Token <your_token_here>
```

### Events

| Method | Endpoint | Who can use it | Description |
|---|---|---|---|
| GET | `/api/events/` | anyone | list all events (supports `?search=` and `?upcoming=true`) |
| POST | `/api/events/` | organizer | create a new event |
| GET | `/api/events/<id>/` | anyone | view one event's details |
| PUT/PATCH | `/api/events/<id>/` | that event's organizer | update event |
| DELETE | `/api/events/<id>/` | that event's organizer | delete event |
| POST | `/api/events/<id>/register/` | logged in attendee | register for the event |
| GET | `/api/events/<id>/attendees/` | that event's organizer | see who has registered |

### Registrations

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/registrations/` | list your own registrations only |
| GET | `/api/registrations/<id>/` | view one of your registrations |
| POST | `/api/registrations/<id>/cancel/` | cancel your registration (keeps the record, marks it cancelled) |

## Things I implemented beyond the bare minimum

- Event capacity limit - once an event is full, `register/` returns a clear error instead of over-booking
- Cancelling a registration doesn't delete the row, just flips its status, so a user can register again later without a duplicate-entry crash (there's a unique constraint on event+attendee)
- Search and ordering on the event list (`?search=ahmedabad`, `?ordering=start_time`)
- Organizer-only permission check both at the "can you even POST" level and the "is this YOUR event" level

## Known limitations / things I'd add with more time

- No email notifications when a registration is confirmed/cancelled
- No pagination on the attendees list for very large events
- Password reset flow isn't built, only signup/login
