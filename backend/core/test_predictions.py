from rest_framework.test import APITestCase
from .models import Ball, User


class PredictionTests(APITestCase):
    url = "/api/matches/demo/predictions"

    def setUp(self):
        user = User.objects.create_user("p@test.com", "password123", name="P")
        self.client.force_authenticate(user)

    def predict(self, over, bucket="6-10"):
        body = {"innings": 1, "over": over, "bucket": bucket}
        return self.client.post(self.url, body, format="json").status_code

    def test_no_double_prediction(self):
        self.assertEqual(self.predict(1), 201)
        self.assertEqual(self.predict(1), 409)

    def test_locked_once_over_starts(self):
        Ball.objects.create(match_id="demo", seq=1, innings=1, over=1, ball=1,
                            batter="A", bowler="B")
        self.assertEqual(self.predict(1), 409)
        self.assertEqual(self.predict(2), 201)

    def test_bad_bucket(self):
        self.assertEqual(self.predict(1, "99"), 400)

    def test_login_required(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.predict(1), 401)