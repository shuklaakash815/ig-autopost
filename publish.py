"""Publish approved + due posts to Instagram via the Graph API. State lives in posted.json."""
import csv, json, os, sys, time
from datetime import datetime, timedelta, timezone
import requests

IST = timezone(timedelta(hours=5, minutes=30))
GRAPH = "https://graph.facebook.com/v21.0"
MAX_LATE_HOURS = 6          # older than this and still unposted -> marked "missed", never posted late
DRY = "--dry-run" in sys.argv

TOKEN = os.environ.get("IG_ACCESS_TOKEN", "")
IG_ID = os.environ.get("IG_USER_ID", "")
REPO = os.environ.get("GITHUB_REPOSITORY", "OWNER/REPO")
BRANCH = os.environ.get("GITHUB_REF_NAME", "main")


def load_state():
    try:
        return json.load(open("posted.json", encoding="utf-8"))
    except FileNotFoundError:
        return {}


def save_state(state):
    json.dump(state, open("posted.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)


def wait_for_image(url):
    for _ in range(12):
        try:
            r = requests.get(url, timeout=20)
            if r.status_code == 200 and r.headers.get("content-type", "").startswith("image"):
                return True
        except requests.RequestException:
            pass
        time.sleep(10)
    return False


def api(method, path, **params):
    params["access_token"] = TOKEN
    r = requests.request(method, f"{GRAPH}/{path}", data=params, timeout=60)
    data = r.json()
    if r.status_code >= 400 or "error" in data:
        raise RuntimeError(json.dumps(data, ensure_ascii=False))
    return data


def publish(row):
    url = f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/images/{row['id']}.jpg"
    if not wait_for_image(url):
        raise RuntimeError(f"image not reachable yet: {url}")
    c = api("POST", f"{IG_ID}/media", image_url=url, caption=row["caption"])
    for _ in range(20):                      # wait until Instagram finished processing
        st = requests.get(f"{GRAPH}/{c['id']}", params={"fields": "status_code", "access_token": TOKEN}, timeout=30).json()
        if st.get("status_code") == "FINISHED":
            break
        if st.get("status_code") == "ERROR":
            raise RuntimeError(f"container error: {st}")
        time.sleep(5)
    return api("POST", f"{IG_ID}/media_publish", creation_id=c["id"])["id"]


def main():
    now = datetime.now(IST)
    state = load_state()
    with open("posts.csv", encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))
    for row in rows:
        pid = (row.get("id") or "").strip()
        if not pid or pid in state:
            continue
        if row.get("approved", "").strip().lower() != "yes":
            continue
        try:
            due = datetime.strptime(row["scheduled_at_ist"].strip(), "%Y-%m-%d %H:%M").replace(tzinfo=IST)
        except ValueError:
            print(f"[{pid}] bad scheduled_at_ist, skipped"); continue
        if now < due:
            print(f"[{pid}] not due yet ({due:%d %b %H:%M} IST)"); continue
        if now - due > timedelta(hours=MAX_LATE_HOURS):
            print(f"[{pid}] more than {MAX_LATE_HOURS}h late -> missed, not posting")
            state[pid] = {"status": "missed", "at": now.isoformat()}; continue
        if DRY:
            print(f"[{pid}] DRY RUN: would post now. caption starts: {row['caption'][:40]!r}"); continue
        try:
            mid = publish(row)
            state[pid] = {"status": "posted", "media_id": mid, "at": now.isoformat()}
            print(f"[{pid}] POSTED media_id={mid}")
        except Exception as e:                # leave unposted, will retry next run
            print(f"[{pid}] FAILED: {e}")
    if not DRY:
        save_state(state)


if __name__ == "__main__":
    main()
