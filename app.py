from flask import Flask, render_template, request
from model import features, train

app = Flask(__name__)
model, teams, metrics = train()
title = "IPL match winner"
notice = "Experimental only. The model did not outperform the majority baseline. Historical names are listed separately."
fields = {
    "team1": ("First team", teams),
    "team2": ("Second team", teams),
    "toss_winner": ("Toss winner", ["team1", "team2"]),
    "toss_decision": ("Decision", ["bat", "field"]),
}


def predict(data):
    if "list1" in data:
        data = {
            "team1": data.get("list1"),
            "team2": data.get("list2"),
            "toss_winner": {"0": "team1", "1": "team2"}.get(data.get("toss_winner")),
            "toss_decision": {"0": "bat", "1": "field"}.get(data.get("fb")),
        }
    a, b = data.get("team1"), data.get("team2")
    if a not in teams or b not in teams or a == b:
        raise ValueError("Select two different listed teams.")
    toss = data.get("toss_winner")
    if toss in ("team1", "team2"):
        toss = data[toss]
    x = features(a, b, toss, data.get("toss_decision"))
    return {"prediction": x[int(model.predict([x])[0])]}


app.config["MAX_CONTENT_LENGTH"] = 16384


def page(**context):
    return render_template(
        "index.html", fields=fields, title=title, notice=notice, **context
    )


@app.get("/")
def home():
    return page()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict_api")
def api():
    if not request.is_json:
        return {"error": "Expected application/json"}, 415
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or set(data) != set(fields):
        return {"error": "Expected fields: " + ", ".join(fields)}, 400
    try:
        return predict(data)
    except ValueError as e:
        return {"error": str(e)}, 400


@app.route("/predict", methods=["POST", "GET"])
def form():
    data = request.form if request.method == "POST" else request.args
    try:
        return page(result=predict(data)["prediction"], values=data)
    except ValueError as e:
        return page(error=str(e), values=data), 400


if __name__ == "__main__":
    app.run()
