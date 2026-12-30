"""Print the stdout of a Kaggle kernel log (JSON list of {stream_name, data}) as plain text."""
import json
import sys

raw = open(sys.argv[1], encoding="utf-8", errors="replace").read()
try:
    for entry in json.loads(raw):
        print(entry.get("data", ""), end="")
except ValueError:
    print(raw[-200000:])
