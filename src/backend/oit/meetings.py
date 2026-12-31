"""Start a Meet meeting from Drive, through Meet's external API."""

import logging

from django.conf import settings

import requests
from drf_spectacular.utils import extend_schema
from rest_framework.exceptions import APIException, NotFound
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

logger = logging.getLogger(__name__)
TIMEOUT = 5


def is_enabled():
    """Whether the instance is fully configured. The feature is off otherwise."""
    return all(
        (settings.OIT_MEET_API_URL, settings.OIT_MEET_CLIENT_ID, settings.OIT_MEET_CLIENT_SECRET)
    )


class MeetUnavailable(APIException):
    """Meet did not answer as expected."""

    status_code = 502
    default_code = "meet_unavailable"
    default_detail = "The meeting could not be created."


class MeetAccountMissing(APIException):
    """The user never signed in to Meet, which therefore does not know them."""

    status_code = 409
    default_code = "meet_account_missing"
    default_detail = "Open the video call application once, then try again."


def _post(path, **kwargs):
    """
    Call Meet. Its address can be internal to the cluster, in plain HTTP: the header
    keeps Meet from answering with a redirection to HTTPS.
    """
    return requests.post(
        f"{settings.OIT_MEET_API_URL.rstrip('/')}/{path}",
        headers={"X-Forwarded-Proto": "https", **kwargs.pop("headers", {})},
        timeout=TIMEOUT,
        allow_redirects=False,
        **kwargs,
    )


def create_meeting(email):
    """Create a room owned by the user and return its address. Guests wait to be let in."""
    try:
        answer = _post(
            "application/token/",
            json={
                "client_id": settings.OIT_MEET_CLIENT_ID,
                "client_secret": settings.OIT_MEET_CLIENT_SECRET,
                "grant_type": "client_credentials",
                "scope": email,
            },
        )
        # A wrong address also answers 404, but not with Meet's own error
        if answer.status_code == 404 and "invalid_scope" in answer.text:
            raise MeetAccountMissing()
        answer.raise_for_status()
        answer = _post(
            "rooms/",
            json={"access_level": "trusted"},
            headers={"Authorization": f"Bearer {answer.json()['access_token']}"},
        )
        answer.raise_for_status()
        return answer.json()["url"]
    except (requests.RequestException, KeyError) as error:
        # The text of the error can hold the address called, never the secret
        logger.warning("Meet did not create the meeting: %r", error)
        raise MeetUnavailable() from error


class MeetingsView(APIView):
    """Create a meeting for the signed-in user."""

    permission_classes = [IsAuthenticated]

    @extend_schema(exclude=True)
    def post(self, request):
        """Return the address of the meeting. The email never comes from the request."""
        if not is_enabled():
            raise NotFound()
        return Response({"url": create_meeting(request.user.email)}, status=201)
