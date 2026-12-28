"""API endpoints of the OIT additions."""

from django.conf import settings

from drf_spectacular.utils import extend_schema
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView


class TeamsView(APIView):
    """
    List the groups an item can be shared with.

    The groups come from the identity provider (see OIDC_TEAMS_CLAIM). Only the ones
    named in OIT_TEAMS are offered, with the name people know them by.
    """

    permission_classes = [IsAuthenticated]

    @extend_schema(exclude=True)
    def get(self, request):
        """Return the identifier and the display name of each group."""
        return Response([{"id": team, "name": name} for team, name in settings.OIT_TEAMS.items()])
