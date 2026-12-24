"""Daily job alert. Uses only the Python standard library."""
import datetime as dt
import json
import os
import re
import urllib.request

DAYS = 2
TITLE = re.compile(r"devops|cloud|site reliability|\bsre\b|platform engineer|infrastructure engineer", re.I)
SKIP = re.compile(r"senior|\bsr\b|lead|staff|principal|manager|director|architect|intern\b|sales", re.I)
PLACE = re.compile(r"india|pune|mumbai|bengaluru|bangalore|nagpur|hyderabad|^\s*remote\s*$", re.I)


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "job-alert"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def parse_date(text):
    return dt.datetime.fromisoformat(text.replace("Z", "+00:00"))


def greenhouse(slug):
    for j in get(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs")["jobs"]:
        date = j.get("first_published") or j["updated_at"]
        yield j["title"], j["location"]["name"], j["absolute_url"], parse_date(date)


def lever(slug):
    for j in get(f"https://api.lever.co/v0/postings/{slug}?mode=json"):
        date = dt.datetime.fromtimestamp(j["createdAt"] / 1000, dt.timezone.utc)
        yield j["text"], j.get("categories", {}).get("location", ""), j["hostedUrl"], date


def ashby(slug):
    for j in get(f"https://api.ashbyhq.com/posting-api/job-board/{slug}")["jobs"]:
        yield j["title"], j.get("location", ""), j["jobUrl"], parse_date(j["publishedAt"])


SOURCES = {"greenhouse": greenhouse, "lever": lever, "ashby": ashby}


def wanted(title, place, date, now):
    return bool(TITLE.search(title) and not SKIP.search(title)
                and PLACE.search(place or "") and now - date <= dt.timedelta(days=DAYS))


def main():
    now = dt.datetime.now(dt.timezone.utc)
    with open("companies.json") as f:
        companies = json.load(f)
    seen = set()
    if os.path.exists("seen.json"):
        with open("seen.json") as f:
            seen = set(json.load(f))
    found, failed = [], []
    for c in companies:
        try:
            for title, place, url, date in SOURCES[c["source"]](c["slug"]):
                if url not in seen and wanted(title, place, date, now):
                    seen.add(url)
                    found.append(f"- [ ] **{c['name']}**: [{title}]({url}) ({place}, {date:%d %b})")
        except Exception as e:
            failed.append(f"- {c['name']}: {e}")

    report = "\n".join(found) if found else "No new matching jobs today."
    if failed:
        report += "\n\n### Could not read\n" + "\n".join(failed)
    with open("report.md", "w") as f:
        f.write(report + "\n")
    with open("seen.json", "w") as f:
        json.dump(sorted(seen), f, indent=1)
    print(report)


if __name__ == "__main__":
    main()
