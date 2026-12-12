"""One-time migration: add an "owner" field to existing squad files.

Owner is inferred from users.json guild history (clan_id + region).
If more than one user added the same guild, or none did, the squad is
left without an owner, which means only admins can see it.
"""
import glob, json, os, sys

DATA_DIR = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
USERS = os.path.join(DATA_DIR, "users.json")
TEAMS_DIR = os.path.join(DATA_DIR, "data", "teams")
if not os.path.exists(TEAMS_DIR):
    TEAMS_DIR = os.path.join(DATA_DIR, "teams")

users = json.load(open(USERS, encoding="utf-8")) if os.path.exists(USERS) else {}
owners = {}
for uname, u in users.items():
    for g in u.get("guilds", []):
        key = (str(g.get("clan_id") or g.get("guild_id") or ""), str(g.get("region", "BD")).upper())
        owners.setdefault(key, set()).add(uname)

done = skipped = 0
for path in glob.glob(os.path.join(TEAMS_DIR, "group_*.json")):
    d = json.load(open(path, encoding="utf-8"))
    if d.get("owner"):
        continue
    key = (str(d.get("clan_id") or ""), str(d.get("region", "BD")).upper())
    cands = owners.get(key, set())
    if len(cands) == 1:
        d["owner"] = next(iter(cands))
        json.dump(d, open(path, "w", encoding="utf-8"), indent=2)
        done += 1
    else:
        skipped += 1
        print(f"unowned (admin only): {os.path.basename(path)} candidates={sorted(cands)}")
print(f"owners set: {done}, left unowned: {skipped}")
