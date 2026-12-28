"""URL configuration of the OIT additions."""

from django.conf import settings
from django.urls import path

from oit.views import TeamsView

urlpatterns = [
    path(f"api/{settings.API_VERSION}/oit/teams/", TeamsView.as_view(), name="oit-teams"),
]
