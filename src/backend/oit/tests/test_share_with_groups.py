"""Test sharing an item with several groups."""

import pytest
from rest_framework.test import APIClient

from core import factories

pytestmark = pytest.mark.django_db


def _share(item, user, **data):
    client = APIClient()
    client.force_login(user)
    return client.post(f"/api/v1.0/items/{item.id!s}/accesses/", data, format="json")


def test_share_with_a_second_group():
    """The role of a group must not prevent another one from getting the same role."""
    user = factories.UserFactory()
    item = factories.ItemFactory(users=[(user, "owner")])

    assert _share(item, user, team="first", role="editor").status_code == 201
    assert _share(item, user, team="second", role="editor").status_code == 201
    assert _share(item, user, team="third", role="reader").status_code == 201


def test_share_with_a_group_already_there():
    """A group can not get a second access to an item, nor a lower one to its content."""
    user = factories.UserFactory()
    parent = factories.ItemFactory(users=[(user, "owner")], type="folder")
    item = factories.ItemFactory(parent=parent, type="folder")

    assert _share(parent, user, team="first", role="editor").status_code == 201
    assert _share(parent, user, team="first", role="reader").status_code == 400
    assert _share(item, user, team="first", role="editor").status_code == 400
    assert _share(item, user, team="first", role="administrator").status_code == 201
