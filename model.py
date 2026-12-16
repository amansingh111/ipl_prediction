import csv
from pathlib import Path

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder


def features(a, b, toss, decision):
    # Always put the toss winner first. Input order cannot encode the outcome.
    if a == b or toss not in (a, b) or decision not in ("bat", "field"):
        raise ValueError("Invalid teams or toss")
    return [toss, b if toss == a else a, decision]


def train():
    with Path(__file__).with_name("matches.csv").open(encoding="utf8") as f:
        rows = sorted(csv.DictReader(f), key=lambda r: r["date"])
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Duplicate match")
    X = []
    y = []
    for r in rows:
        pair = features(r["team1"], r["team2"], r["toss_winner"], r["toss_decision"])
        X.append(pair)
        y.append(pair[:2].index(r["winner"]))
    cutoff = rows[int(0.8 * len(rows))]["date"]
    split = next(i for i, r in enumerate(rows) if r["date"] == cutoff)
    model = make_pipeline(
        OneHotEncoder(handle_unknown="ignore"),
        RandomForestClassifier(n_estimators=150, min_samples_leaf=8, random_state=42),
    )
    model.fit(X[:split], y[:split])
    baseline = int(sum(y[:split]) > split / 2)
    report = {
        "train": split,
        "test": len(y) - split,
        "last_train": rows[split - 1]["date"],
        "first_test": cutoff,
        "last_test": rows[-1]["date"],
        "accuracy": accuracy_score(y[split:], model.predict(X[split:])),
        "baseline": accuracy_score(y[split:], [baseline] * (len(y) - split)),
    }
    # Refit a separate serving pipeline after the frozen evaluation.
    from sklearn.base import clone

    model = clone(model).fit(X, y)
    teams = sorted({t for x in X for t in x[:2]})
    return model, teams, report


if __name__ == "__main__":
    print(train()[2])
