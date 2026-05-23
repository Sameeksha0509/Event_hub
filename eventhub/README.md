# EventHub

EventHub is a backend API for a simplified event ticketing platform built with Django and Django REST Framework.

## What this project does

- Browse events
- Reserve seats for events
- Cancel reservations
- Handle seat availability carefully during reservation creation and cancellation

## Project structure

- `eventhub/` - Django project settings and URL routing
- `events/` - App containing models, serializers, views, middleware, and API routes

## Endpoints

- `POST /api/events/` - Create an event
- `GET /api/events/` - List events
- `GET /api/events/?status=<status>` - Filter events by status
- `GET /api/events/?venue=<term>` - Filter events by venue substring
- `POST /api/reservations/` - Create a reservation and deduct seats from the event
- `GET /api/reservations/` - List reservations
- `GET /api/reservations/?event_id=<id>` - Filter reservations by event id
- `POST /api/reservations/<id>/cancel/` - Cancel a reservation and restore seats

## Setup

1. Create a Python virtual environment:

   ```bash
   python -m venv .venv
   .\.venv\Scripts\activate
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Run migrations:

   ```bash
   python manage.py migrate
   ```

4. Start the server:

   ```bash
   python manage.py runserver
   ```

5. Run automated tests:

   ```bash
   python manage.py test events
   ```

## Example requests

Create event:

```json
{
  "title": "PyCon India 2025",
  "venue": "NIMHANS Convention Centre, Bangalore",
  "date": "2025-09-20",
  "total_seats": 500,
  "available_seats": 500,
  "status": "upcoming"
}
```

Reserve seats:

```json
{
  "event": 1,
  "attendee_name": "Priya Sharma",
  "attendee_email": "priya@example.com",
  "seats_reserved": 2
}
```

Cancel reservation:

`POST /api/reservations/1/cancel/`

## Design decision

I kept reservation creation and seat deduction inside the `ReservationSerializer.create()` method so the write logic remains centralized and the event seat update happens together with reservation creation. This simplifies the flow and reduces the chance of inconsistent state.
