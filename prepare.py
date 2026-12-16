"""Extract match summaries from a local Cricsheet IPL JSON archive."""

import csv
import json
import sys
from pathlib import Path
from zipfile import ZipFile


def extract(path):
    rows = []
    with ZipFile(path) as archive:
        for name in sorted(archive.namelist()):
            if not name.endswith(".json"):
                continue
            data = json.loads(archive.read(name))["info"]
            winner = data["outcome"].get("winner") or data["outcome"].get("eliminator")
            if winner not in data["teams"]:
                continue
            rows.append(
                [
                    data["dates"][0],
                    name[:-5],
                    *data["teams"],
                    data["toss"]["winner"],
                    data["toss"]["decision"],
                    winner,
                ]
            )
    if not rows:
        raise ValueError("No completed matches found")
    with (
        Path(__file__)
        .with_name("matches.csv")
        .open("w", newline="", encoding="utf8") as f
    ):
        writer = csv.writer(f)
        writer.writerow(
            ["date", "id", "team1", "team2", "toss_winner", "toss_decision", "winner"]
        )
        writer.writerows(sorted(rows))


if __name__ == "__main__":
    extract(sys.argv[1])
