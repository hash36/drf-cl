from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ChoiceViewSet, QuestionViewSet

router = DefaultRouter()
router.register(r"questions", QuestionViewSet, basename="question")
router.register(r"choices", ChoiceViewSet, basename="choice")

urlpatterns = [
    path("api/v1/polls/", include(router.urls)),
]
