from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase


class PollsApiTests(APITestCase):
    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(username="alice", password="password123")
        self.token = Token.objects.create(user=self.user)

    def test_questions_list_requires_token(self):
        response = self.client.get("/api/v1/polls/questions/")
        self.assertEqual(response.status_code, 401)

    def test_questions_create_requires_token(self):
        response = self.client.post(
            "/api/v1/polls/questions/",
            {"question_text": "Q1", "pub_date": timezone.now().isoformat()},
            format="json",
        )
        self.assertEqual(response.status_code, 401)

    def test_questions_update_requires_token(self):
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")
        created = self.client.post(
            "/api/v1/polls/questions/",
            {"question_text": "Q1", "pub_date": timezone.now().isoformat()},
            format="json",
        )
        self.assertEqual(created.status_code, 201)
        question_id = created.json()["id"]

        self.client.credentials()  # clear auth
        response = self.client.patch(
            f"/api/v1/polls/questions/{question_id}/",
            {"question_text": "Q1-updated"},
            format="json",
        )
        self.assertEqual(response.status_code, 401)

    def test_questions_delete_requires_token(self):
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")
        created = self.client.post(
            "/api/v1/polls/questions/",
            {"question_text": "Q1", "pub_date": timezone.now().isoformat()},
            format="json",
        )
        self.assertEqual(created.status_code, 201)
        question_id = created.json()["id"]

        self.client.credentials()  # clear auth
        response = self.client.delete(f"/api/v1/polls/questions/{question_id}/")
        self.assertEqual(response.status_code, 401)

    def test_question_validation_missing_fields(self):
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")

        missing_pub_date = self.client.post(
            "/api/v1/polls/questions/",
            {"question_text": "Q1"},
            format="json",
        )
        self.assertEqual(missing_pub_date.status_code, 400)

        missing_question_text = self.client.post(
            "/api/v1/polls/questions/",
            {"pub_date": timezone.now().isoformat()},
            format="json",
        )
        self.assertEqual(missing_question_text.status_code, 400)

    def test_choice_validation_bad_question_id(self):
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")
        response = self.client.post(
            "/api/v1/polls/choices/",
            {"question": 999999, "choice_text": "A1", "votes": 0},
            format="json",
        )
        self.assertEqual(response.status_code, 400)

    def test_crud_question_and_choice(self):
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")

        # Create question
        create_q = self.client.post(
            "/api/v1/polls/questions/",
            {"question_text": "Q1", "pub_date": timezone.now().isoformat()},
            format="json",
        )
        self.assertEqual(create_q.status_code, 201)
        question_id = create_q.json()["id"]

        # Create choice
        create_c = self.client.post(
            "/api/v1/polls/choices/",
            {"question": question_id, "choice_text": "A1", "votes": 0},
            format="json",
        )
        self.assertEqual(create_c.status_code, 201)

        # List questions
        list_q = self.client.get("/api/v1/polls/questions/")
        self.assertEqual(list_q.status_code, 200)
        self.assertGreaterEqual(len(list_q.json()), 1)
