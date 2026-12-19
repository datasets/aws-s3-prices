"""Download every dated version of the AWS Price List for Amazon S3, us-east-1 (N. Virginia), into archive/raw/
(not committed): the offer index plus one CSV per version.
    python3 scripts/fetch.py        (standard library only)
"""
import json, pathlib, time, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "archive" / "raw"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
BASE = "https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonS3"


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120) as r:
        return r.read()


RAW.mkdir(parents=True, exist_ok=True)
index = get(f"{BASE}/index.json")
(RAW / "index.json").write_bytes(index)
versions = json.loads(index)["versions"]
for v in sorted(versions):
    path = RAW / f"{v}-us-east-1.csv"
    if not path.exists():
        path.write_bytes(get(f"{BASE}/{v}/us-east-1/index.csv"))
        time.sleep(0.3)
print(f"{len(versions)} versions in {RAW}")
