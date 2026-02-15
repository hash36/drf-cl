from django.urls import get_resolver
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.schemas.openapi import SchemaGenerator


@api_view(["GET"])
@permission_classes([AllowAny])
def openapi_schema(request):
    """Return an OpenAPI schema that covers all project endpoints except this docs app."""

    resolver = get_resolver()
    patterns = [
        pattern
        for pattern in resolver.url_patterns
        if getattr(pattern, "app_name", None) != "docs"
    ]

    generator = SchemaGenerator(
        title="cl-assignment",
        version="1.0.0",
        patterns=patterns,
    )

    schema = generator.get_schema(request=request, public=True)
    return Response(schema)
