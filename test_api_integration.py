"""Integration tests that make real requests to JSONPlaceholder."""

import pytest
import requests

from api_client import get_user, get_users

required = {
    "id",
    "name",
    "username",
    "email",
    "address",
    "phone",
    "website",
    "company",
}


@pytest.mark.integration
def test_get_user_from_live_api():
    user = get_user(1)

    assert required <= set(user)
    assert user["id"] == 1
    assert isinstance(user["name"], str)
    assert user["name"]
    assert isinstance(user["email"], str)
    assert user["email"]
    assert isinstance(user["address"], dict)
    assert isinstance(user["company"], dict)


@pytest.mark.integration
def test_get_unknown_user():
    with pytest.raises(requests.HTTPError) as exc_info:
        get_user(11)
    assert exc_info.value.response is not None
    assert exc_info.value.response.status_code == 404


@pytest.mark.integration
def test_get_users_from_live_api():
    users = get_users()
    assert users != []
    ids = []
    for user in users:
        ids.append(user["id"])
        assert required <= set(user)
        assert isinstance(user["id"], int)

        assert isinstance(user["name"], str)
        assert isinstance(user["email"], str)
        assert isinstance(user["address"], dict)
        assert isinstance(user["company"], dict)
    assert len(set(ids)) == len(ids)
