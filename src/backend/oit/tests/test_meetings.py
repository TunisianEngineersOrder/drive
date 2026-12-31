"""Tests of the meetings started from Drive."""

import json

import pytest
import requests
import responses
from rest_framework.test import APIClient

from core import factories

pytestmark = pytest.mark.django_db

URL = "/api/v1.0/oit/meetings/"
MEET = "http://meet.example.org/external-api/v1.0"
ROOM = "https://meet.example.org/abc-defg-hij"


@pytest.fixture(name="meet")
def meet_fixture(settings):
    """An instance linked to Meet."""
    settings.OIT_MEET_API_URL = f"{MEET}/"
    settings.OIT_MEET_CLIENT_ID = "drive"
    settings.OIT_MEET_CLIENT_SECRET = "a-secret"


def _client(**kwargs):
    # A 502 is an answer to check here, not an error of the test
    client = APIClient(raise_request_exception=False)
    client.force_login(factories.UserFactory(**kwargs))
    return client


def _token(**kwargs):
    responses.post(f"{MEET}/application/token/", **(kwargs or {"json": {"access_token": "t"}}))


def test_meetings_anonymous(meet):  # pylint: disable=unused-argument
    """Only people with an account start meetings."""
    assert APIClient().post(URL).status_code == 401


@responses.activate
@pytest.mark.parametrize(
    "missing", ["OIT_MEET_API_URL", "OIT_MEET_CLIENT_ID", "OIT_MEET_CLIENT_SECRET"]
)
def test_meetings_off(settings, meet, missing):  # pylint: disable=unused-argument
    """Without one of the settings the feature is off, and the frontend knows it."""
    setattr(settings, missing, None)

    assert _client().post(URL).status_code == 404
    assert APIClient().get("/api/v1.0/config/").json()["OIT_MEET_ENABLED"] is False
    assert len(responses.calls) == 0


@responses.activate
def test_meetings_create(meet):  # pylint: disable=unused-argument
    """The meeting belongs to the signed-in user, whatever the request says."""
    _token()
    responses.post(f"{MEET}/rooms/", json={"url": ROOM}, status=201)

    response = _client(email="ali@example.org").post(
        URL, {"email": "other@example.org"}, format="json"
    )

    assert response.status_code == 201
    assert response.json() == {"url": ROOM}
    token, room = (call.request for call in responses.calls)
    assert json.loads(token.body)["scope"] == "ali@example.org"
    assert json.loads(room.body) == {"access_level": "trusted"}
    assert room.headers["Authorization"] == "Bearer t"
    assert {token.headers["X-Forwarded-Proto"], room.headers["X-Forwarded-Proto"]} == {"https"}
    assert APIClient().get("/api/v1.0/config/").json()["OIT_MEET_ENABLED"] is True


@responses.activate
def test_meetings_unknown_to_meet(meet):  # pylint: disable=unused-argument
    """Someone who never opened Meet is told to do it once."""
    _token(json={"error": "invalid_scope", "error_description": "User not found."}, status=404)

    response = _client().post(URL)

    assert response.status_code == 409
    assert response.json()["errors"][0]["code"] == "meet_account_missing"


@responses.activate
@pytest.mark.parametrize(
    "answer",
    [
        {"body": requests.ConnectionError()},
        {"body": requests.Timeout()},
        {"body": "Not Found", "status": 404},
        {"json": {"error": "invalid_client"}, "status": 401},
        {"body": "", "status": 301, "headers": {"Location": "https://elsewhere.example.org"}},
        {"body": "not json", "status": 200},
        {"json": {}, "status": 200},
    ],
)
def test_meetings_meet_fails(meet, caplog, answer):  # pylint: disable=unused-argument
    """A failure of Meet is reported as such, and the secret stays out of the logs."""
    _token(**answer)

    response = _client().post(URL)

    assert response.status_code == 502
    assert response.json()["errors"][0]["code"] == "meet_unavailable"
    assert "a-secret" not in caplog.text


def test_config_apps(settings):
    """The applications of the menu reach the frontend, and there are none by default."""
    assert APIClient().get("/api/v1.0/config/").json()["OIT_APPS"] == {}

    settings.OIT_APPS = {"meet": "https://meet.example.org"}

    assert APIClient().get("/api/v1.0/config/").json()["OIT_APPS"] == settings.OIT_APPS
