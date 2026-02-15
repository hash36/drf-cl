from django.urls import path

from .views import openapi_schema

app_name = "docs"

urlpatterns = [
    path("openapi.json", openapi_schema, name="openapi"),
]
