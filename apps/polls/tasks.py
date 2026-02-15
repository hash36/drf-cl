import random

from celery import shared_task
from django.utils import timezone

from .models import Choice, Question


@shared_task
def create_random_question():
    rng = random.Random()

    question_templates = [
        "What should we build next?",
        "Which feature matters most?",
        "How do you prefer to deploy services?",
        "Which API style do you prefer?",
        "What is your favorite database?",
    ]

    choice_templates = [
        "Option A",
        "Option B",
        "Option C",
        "Option D",
        "Ship it",
        "Needs more tests",
        "It depends",
    ]

    question = Question.objects.create(
        question_text=rng.choice(question_templates),
        pub_date=timezone.now(),
    )

    choices_count = rng.randint(2, 6)
    used = set()
    choices = []

    while len(choices) < choices_count:
        text = rng.choice(choice_templates)
        if text in used:
            continue
        used.add(text)
        choices.append(
            Choice(
                question=question,
                choice_text=text,
                votes=rng.randint(0, 10),
            )
        )

    Choice.objects.bulk_create(choices)
    return {"question_id": question.id, "choices": len(choices)}
