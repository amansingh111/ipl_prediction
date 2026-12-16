import json

import pytest
from app import app, metrics

client = app.test_client()


def test_home():
    assert client.get("/").status_code == 200
    assert client.get("/health").json == {"status": "ok"}
    assert not app.debug


@pytest.mark.parametrize("payload", ["{", "[]", "null", "{}", '{"foo":1}'])
def test_invalid_json(payload):
    assert (
        client.post(
            "/predict_api", data=payload, content_type="application/json"
        ).status_code
        == 400
    )


def test_content():
    assert client.post("/predict_api", data="x").status_code == 415
    assert client.post("/predict_api", json={"a": "x" * 17000}).status_code == 413


def test_form():
    assert client.post("/predict", data={}).status_code == 400
    assert b"Prediction:" in client.post("/predict", data=valid).data


def call(data):
    return client.post(
        "/predict_api", data=json.dumps(data), content_type="application/json"
    )


def test_order():
    a = call(valid)
    assert a.status_code == 200 and a.json["prediction"]
    assert a.json == call(dict(reversed(list(valid.items())))).json


valid = {
    "team1": "Mumbai Indians",
    "team2": "Chennai Super Kings",
    "toss_winner": "team1",
    "toss_decision": "bat",
}


def test_swap():
    a, b = valid["team1"], valid["team2"]
    assert call(valid).json["prediction"] in (a, b)
    assert (
        call(valid).json
        == call(
            {"team1": b, "team2": a, "toss_winner": "team2", "toss_decision": "bat"}
        ).json
    )
    assert (
        call(valid).json["prediction"].encode()
        in client.get(
            "/predict", query_string={"list1": a, "list2": b, "toss_winner": 0, "fb": 0}
        ).data
    )


@pytest.mark.parametrize(
    "field,value",
    [
        ("team1", "unknown"),
        ("team2", "Mumbai Indians"),
        ("toss_winner", []),
        ("toss_decision", 0),
    ],
)
def test_invalid(field, value):
    assert call({**valid, field: value}).status_code == 400


def test_split():
    assert metrics["last_train"] < metrics["first_test"]
