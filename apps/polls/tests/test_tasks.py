from django.test import TestCase

from apps.polls.models import Choice, Question
from apps.polls.tasks import create_random_question


class PollsTaskTests(TestCase):
    def test_create_random_question_creates_question_and_choices(self):
        before_questions = Question.objects.count()

        result = create_random_question()

        self.assertEqual(Question.objects.count(), before_questions + 1)
        self.assertIn("question_id", result)
        self.assertIn("choices", result)

        question = Question.objects.get(id=result["question_id"])
        choices = Choice.objects.filter(question=question)

        self.assertGreaterEqual(choices.count(), 2)
        self.assertTrue(all(c.votes >= 0 for c in choices))
