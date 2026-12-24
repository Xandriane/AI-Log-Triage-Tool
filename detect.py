import csv, json
from collections import defaultdict, deque
from datetime import datetime, timedelta

alerts, fails, flagged = [], defaultdict(deque), set()

for r in csv.DictReader(open("logins.csv")):
    r.pop("label")
    t = datetime.fromisoformat(r["time"])
    q = fails[r["ip"]]
    while q and t - q[0] > timedelta(minutes=2):
        q.popleft()
    if r["result"] == "fail":
        q.append(t)
        if len(q) >= 5 and r["ip"] not in flagged:
            flagged.add(r["ip"])
            alerts.append({"rule": "brute_force", "event": r})
    else:
        if len(q) >= 5:
            alerts.append({"rule": "success_after_failures", "event": r})
        if t.hour < 6 or t.hour >= 22:
            alerts.append({"rule": "odd_hour", "event": r})

json.dump(alerts, open("alerts.json", "w"), indent=2)
print(len(alerts), "alerts")