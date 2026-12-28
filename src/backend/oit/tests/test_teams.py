"""Tests of the groups an item can be shared with."""

import pytest
from rest_framework.test import APIClient

from core import factories, models

pytestmark = pytest.mark.django_db

URL = "/api/v1.0/oit/teams/"


def test_teams_anonymous(settings):
    """The names of the groups are not public."""
    settings.OIT_TEAMS = {"infra": "Équipe infrastructure"}

    assert APIClient().get(URL).status_code == 401


def test_teams_default_empty():
    """No group is offered unless the instance names some."""
    client = APIClient()
    client.force_login(factories.UserFactory())

    assert client.get(URL).json() == []


def test_teams_list(settings):
    """The groups of the setting are listed with their display name."""
    settings.OIT_TEAMS = {"infra": "Équipe infrastructure", "board": "Bureau"}
    client = APIClient()
    client.force_login(factories.UserFactory())

    assert client.get(URL).json() == [
        {"id": "infra", "name": "Équipe infrastructure"},
        {"id": "board", "name": "Bureau"},
    ]


def test_teams_share_folder(settings):
    """
    A folder shared with a group is open to its members, to nobody else, and closes
    again for a person who is no longer in the group.
    """
    settings.OIDC_TEAMS_CLAIM = "groups"
    owner = factories.UserFactory()
    member = factories.UserFactory(claims={"groups": ["infra", "other"]})
    outsider = factories.UserFactory(claims={"groups": ["other"]})
    folder = factories.ItemFactory(
        type=models.ItemTypeChoices.FOLDER, users=[(owner, "owner")], link_reach="restricted"
    )
    child = factories.ItemFactory(parent=folder, type=models.ItemTypeChoices.FOLDER)

    client = APIClient()
    client.force_login(owner)
    response = client.post(
        f"/api/v1.0/items/{folder.id!s}/accesses/", {"team": "infra", "role": "editor"}
    )
    assert response.status_code == 201
    assert response.json()["team"] == "infra"
    assert response.json()["user"] is None

    client.force_login(member)
    for item in (folder, child):
        content = client.get(f"/api/v1.0/items/{item.id!s}/").json()
        assert content["user_role"] == "editor"
        assert content["abilities"]["children_create"] is True
    listed = client.get("/api/v1.0/items/").json()["results"]
    assert [item["id"] for item in listed] == [str(folder.id)]
    # An editor can not change who has access
    response = client.post(
        f"/api/v1.0/items/{folder.id!s}/accesses/", {"team": "other", "role": "reader"}
    )
    assert response.status_code == 403

    client.force_login(outsider)
    assert client.get(f"/api/v1.0/items/{folder.id!s}/").status_code == 403

    member.claims = {"groups": ["other"]}
    member.save()
    client.force_login(member)
    assert client.get(f"/api/v1.0/items/{folder.id!s}/").status_code == 403
