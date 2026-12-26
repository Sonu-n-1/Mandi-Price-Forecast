"""Django REST API. Run: python server.py runserver 0.0.0.0:8000"""
import json, sys
from pathlib import Path
import django
from django.conf import settings

settings.configure(
    DEBUG=True, ROOT_URLCONF=__name__, SECRET_KEY="dev-only-key", ALLOWED_HOSTS=["*"],
    INSTALLED_APPS=["rest_framework", "corsheaders"],
    MIDDLEWARE=["corsheaders.middleware.CorsMiddleware"],
    CORS_ALLOW_ALL_ORIGINS=True,   # development only
    REST_FRAMEWORK={"DEFAULT_AUTHENTICATION_CLASSES": [], "UNAUTHENTICATED_USER": None,
                    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"]},
)
django.setup()
from django.urls import path
from rest_framework.decorators import api_view
from rest_framework.response import Response

@api_view(["GET"])
def forecast(request):
    file = Path(__file__).with_name("forecast.json")
    if not file.exists():
        return Response({"error": "Run forecast.py first."}, status=503)
    data = json.loads(file.read_text())
    try:
        weeks = int(request.query_params.get("weeks", 4))
    except ValueError:
        weeks = 0
    if not 1 <= weeks <= 4:
        return Response({"error": "weeks must be 1 to 4"}, status=400)
    data["forecast"] = data["forecast"][:weeks]
    return Response(data)

from django.views.generic import RedirectView

urlpatterns = [
    path("", RedirectView.as_view(url="/api/forecast/")),
    path("api/forecast/", forecast),
]

if __name__ == "__main__":
    import os, threading, webbrowser
    from django.core.management import execute_from_command_line
    if len(sys.argv) == 1:
        sys.argv += ["runserver", "127.0.0.1:8000"]
    if sys.argv[1] == "runserver" and os.environ.get("RUN_MAIN") != "true":   # open one tab only
        threading.Timer(2, webbrowser.open, ["http://localhost:8000/"]).start()
    execute_from_command_line(sys.argv)
