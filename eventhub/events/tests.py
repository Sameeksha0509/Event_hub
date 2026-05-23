from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Event, Reservation


class EventReservationTests(APITestCase):
    def setUp(self):
        self.event_data = {
            'title': 'PyCon India 2025',
            'venue': 'NIMHANS Convention Centre, Bangalore',
            'date': '2025-09-20',
            'total_seats': 500,
            'available_seats': 500,
            'status': 'upcoming',
        }
        self.event = Event.objects.create(**self.event_data)

    def test_create_event(self):
        url = reverse('event-list')
        response = self.client.post(url, self.event_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['title'], self.event_data['title'])
        self.assertEqual(response.data['available_seats'], 500)

    def test_list_events(self):
        url = reverse('event-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)

    def test_filter_events_by_status(self):
        url = reverse('event-list')
        response = self.client.get(url, {'status': 'upcoming'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(all(event['status'] == 'upcoming' for event in response.data))

    def test_filter_events_by_venue(self):
        url = reverse('event-list')
        response = self.client.get(url, {'venue': 'NIMHANS'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(any('NIMHANS' in event['venue'] for event in response.data))

    def test_create_reservation_deducts_seats(self):
        url = reverse('reservation-list')
        reservation_data = {
            'event': self.event.id,
            'attendee_name': 'Priya Sharma',
            'attendee_email': 'priya@example.com',
            'seats_reserved': 2,
        }
        response = self.client.post(url, reservation_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 498)

    def test_overbooking_returns_400(self):
        url = reverse('reservation-list')
        reservation_data = {
            'event': self.event.id,
            'attendee_name': 'Overbook User',
            'attendee_email': 'overbook@example.com',
            'seats_reserved': 501,
        }
        response = self.client.post(url, reservation_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Only', str(response.data))

    def test_cancel_reservation_restores_seats(self):
        reservation = Reservation.objects.create(
            event=self.event,
            attendee_name='Priya Sharma',
            attendee_email='priya@example.com',
            seats_reserved=2,
        )
        self.event.available_seats -= 2
        self.event.save()

        url = reverse('reservation-cancel', kwargs={'pk': reservation.pk})
        response = self.client.post(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        reservation.refresh_from_db()
        self.event.refresh_from_db()
        self.assertEqual(reservation.status, 'cancelled')
        self.assertEqual(self.event.available_seats, 500)

    def test_filter_reservations_by_event_id(self):
        reservation = Reservation.objects.create(
            event=self.event,
            attendee_name='Priya Sharma',
            attendee_email='priya@example.com',
            seats_reserved=1,
        )
        url = reverse('reservation-list')
        response = self.client.get(url, {'event_id': self.event.id})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(any(item['id'] == reservation.id for item in response.data))
