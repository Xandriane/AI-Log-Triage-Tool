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

# added meaning for run 2
MEANING = {
    "brute_force": "5 or more failed logins from one IP within 2 minutes",
    "success_after_failures": "a login SUCCEEDED after 5+ failures from the same IP; possible account takeover", 
    "odd_hour": "successful login before 06:00 or from 22:00",
}
for a in alerts:
    a["meaning"] = MEANING[a["rule"]]

# added severity for further runs beyond run 3
SEVERITY = {"brute_force": "medium", "success_after_failures": "high", "odd_hour": "medium"}
for a in alerts:
    a["severity"] = SEVERITY[a["rule"]]

json.dump(alerts, open("alerts.json", "w"), indent=2)
print(len(alerts), "alerts")