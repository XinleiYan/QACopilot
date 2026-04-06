import json
import os
from datetime import datetime

EVAL_FILE = "data/history/eval_history.json"


def save_eval_record(record):

    if not os.path.exists(EVAL_FILE):
        with open(EVAL_FILE, "w") as f:
            json.dump([], f)

    with open(EVAL_FILE, "r") as f:
        data = json.load(f)

    data.append(record)

    with open(EVAL_FILE, "w") as f:
        json.dump(data, f, indent=2)
