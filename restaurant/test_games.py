from django.test import Client, TestCase
from django.urls import reverse

from .models import GameRoom


class GameRoomTests(TestCase):
    def start(self, kind):
        host, guest = Client(), Client()
        response = host.post(reverse("game_create", args=[kind]))
        self.assertEqual(response.status_code, 302)
        room = GameRoom.objects.get(kind=kind)
        endpoints = {action: reverse("game_" + action, args=[room.code]) for action in ("state", "join", "move")}
        self.assertEqual(host.get(response.url).status_code, 200)
        self.assertEqual(host.get(endpoints["state"]).json()["player"], 1)
        self.assertEqual(guest.post(endpoints["join"]).json()["player"], 2)
        return host, guest, endpoints

    def test_two_sessions_play_and_other_sessions_cannot_claim_a_seat(self):
        host, guest, endpoints = self.start("tic-tac-toe")
        stranger = Client()
        self.assertEqual(stranger.post(endpoints["join"]).status_code, 409)
        self.assertEqual(stranger.post(endpoints["move"]).status_code, 403)
        self.assertEqual(guest.post(endpoints["move"], {"position": 0, "version": 1}).status_code, 409)
        for version, (client, position) in enumerate(((host, 0), (guest, 3), (host, 1), (guest, 4), (host, 2)), 1):
            response = client.post(endpoints["move"], {"position": position, "version": version})
            self.assertEqual(response.status_code, 200)
            self.assertEqual(client.post(endpoints["move"], {"position": position, "version": version}).status_code, 409)
        self.assertEqual(guest.get(endpoints["state"]).json()["result"], 1)

    def test_four_in_a_row_applies_gravity_and_detects_a_vertical_winner(self):
        host, guest, endpoints = self.start("four-in-a-row")
        for version, client in enumerate((host, guest, host, guest, host, guest, host), 1):
            response = client.post(endpoints["move"], {"position": 0 if client is host else 1, "version": version})
            self.assertEqual(response.status_code, 200)
        state = response.json()
        self.assertEqual(state["result"], 1)
        self.assertEqual([state["board"][row * 7] for row in range(6)], [0, 0, 1, 1, 1, 1])

    def test_five_in_a_row(self):
        host, guest, endpoints = self.start("five-in-a-row")
        for version in range(1, 10):
            client = host if version % 2 else guest
            response = client.post(endpoints["move"], {"position": (version - 1) // 2 + (0 if client is host else 9),
                                                       "version": version})
            self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["result"], 1)

    def test_last_counter_rejects_overdraw_and_rewards_last_move(self):
        host, guest, endpoints = self.start("last-counter")
        self.assertEqual(host.post(endpoints["move"], {"position": 0, "count": 4, "version": 1}).status_code, 400)
        for version, (client, position, count) in enumerate(((host, 0, 3), (guest, 1, 5), (host, 2, 7)), 1):
            response = client.post(endpoints["move"], {"position": position, "count": count, "version": version})
            self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["result"], 1)

