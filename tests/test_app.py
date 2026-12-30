from urllib.parse import quote

import pytest

from src import app as app_module


def activity_url(activity_name: str, action: str) -> str:
    encoded_name = quote(activity_name, safe="")
    return f"/activities/{encoded_name}/{action}"


def test_root_redirects_to_static_index(client):
    response = client.get("/", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_returns_all_activities(client):
    response = client.get("/activities")

    assert response.status_code == 200
    assert set(response.json()) == set(app_module.activities)
    assert response.json()["Chess Club"]["participants"] == [
        "michael@mergington.edu",
        "daniel@mergington.edu",
    ]


def test_signup_for_activity(client):
    email = "new.student@mergington.edu"

    response = client.post(
        activity_url("Chess Club", "signup"),
        params={"email": email},
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": f"Signed up {email} for Chess Club"
    }
    assert email in app_module.activities["Chess Club"]["participants"]


def test_signup_for_activity_rejects_duplicate(client):
    email = "michael@mergington.edu"

    response = client.post(
        activity_url("Chess Club", "signup"),
        params={"email": email},
    )

    assert response.status_code == 400
    assert response.json() == {
        "detail": "Student already signed up for this activity"
    }


@pytest.mark.parametrize("action", ["signup", "unregister"])
def test_unknown_activity_returns_not_found(client, action):
    response = client.post(
        activity_url("Unknown Activity", action),
        params={"email": "student@mergington.edu"},
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}


def test_unregister_from_activity(client):
    email = "michael@mergington.edu"

    response = client.post(
        activity_url("Chess Club", "unregister"),
        params={"email": email},
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": f"Unregistered {email} from Chess Club"
    }
    assert email not in app_module.activities["Chess Club"]["participants"]


def test_unregister_rejects_student_not_signed_up(client):
    email = "not.signed.up@mergington.edu"

    response = client.post(
        activity_url("Chess Club", "unregister"),
        params={"email": email},
    )

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Student is not signed up for this activity"
    }


@pytest.mark.parametrize("action", ["signup", "unregister"])
def test_email_query_parameter_is_required(client, action):
    response = client.post(activity_url("Chess Club", action))

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["query", "email"]
