"""Fetch the last year of GitHub contributions into data/contributions.json.

Needs a token in GITHUB_TOKEN (the Action's built-in token works for public data).
"""
import json, os, urllib.request

USER = os.environ.get("GH_USER", "Zemen07")
QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
  totalContributions weeks{contributionDays{date contributionCount}}}}}}"""

req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
    headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"},
)
cal = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
days = [{"date": d["date"], "count": d["contributionCount"]} for w in cal["weeks"] for d in w["contributionDays"]]
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(root, "data"), exist_ok=True)
with open(os.path.join(root, "data", "contributions.json"), "w") as f:
    json.dump({"user": USER, "total": cal["totalContributions"], "days": days}, f, indent=0)
print(f"{len(days)} days, {cal['totalContributions']} contributions")
