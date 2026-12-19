"""Build data/s3-storage-prices.csv from the AWS Price List versions in archive/raw/ (run scripts/fetch.py first).
    python3 scripts/build.py        (standard library only)

For each dated version of the Amazon S3 price list for US East (N. Virginia), keeps the on-demand storage price
per GB-month in the first volume tier of each storage class, with the date the version took effect.
Rows are picked by usage type (TimedStorage-...), because older versions leave Product Family blank; the
"USE1-" prefix some versions add is dropped, and each usage type gets one storage-class name from CLASSES
(AWS's own labels vary between versions). Staging, small-object minimum (SmObjects) and object-overhead rows, and storage for other S3 products
(OTHER_PRODUCTS), are left out.
Glacier Deep Archive storage is priced in a separate AWS offer and is not in these files.
Stops on an unknown storage usage type, or two different first-tier prices for one class in one version.
"""
import csv, io, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "archive" / "raw"
CLASSES = {
    "TimedStorage-ByteHrs": "Standard",
    "TimedStorage-SIA-ByteHrs": "Standard-Infrequent Access",
    "TimedStorage-ZIA-ByteHrs": "One Zone-Infrequent Access",
    "TimedStorage-RRS-ByteHrs": "Reduced Redundancy",
    "TimedStorage-GlacierByteHrs": "Glacier Flexible Retrieval (formerly Glacier)",
    "TimedStorage-GIR-ByteHrs": "Glacier Instant Retrieval",
    "TimedStorage-GDA-ByteHrs": "Glacier Deep Archive",
    "TimedStorage-INT-FA-ByteHrs": "Intelligent-Tiering Frequent Access",
    "TimedStorage-INT-IA-ByteHrs": "Intelligent-Tiering Infrequent Access",
    "TimedStorage-INT-AIA-ByteHrs": "Intelligent-Tiering Archive Instant Access",
    "TimedStorage-INT-AA-ByteHrs": "Intelligent-Tiering Archive Access",
    "TimedStorage-INT-DAA-ByteHrs": "Intelligent-Tiering Deep Archive Access",
    "TimedStorage-XZ-ByteHrs": "Express One Zone",
}

# Storage for other S3 products (S3 Tables, Vectors, metadata annotations, S3 Files), not object storage classes.
OTHER_PRODUCTS = ("Tables-", "Vectors-", "Annotation-", "Files-")


def fail(msg):
    raise SystemExit(f"build: {msg}")


versions = json.loads((RAW / "index.json").read_text())["versions"]
out = []
for v in sorted(versions):
    path = RAW / f"{v}-us-east-1.csv"
    if not path.exists():
        fail(f"missing {path.name}")
    body = path.read_text(encoding="utf-8").split("\n", 5)[5]  # five metadata lines precede the header
    found = {}
    for r in csv.DictReader(io.StringIO(body)):
        usage = r["usageType"].removeprefix("USE1-")
        if "TimedStorage" not in usage or r["Unit"] not in ("GB-Mo", "Gigabyte Month") or r["TermType"] != "OnDemand":
            continue
        if "Staging" in usage or "SmObjects" in usage or "Overhead" in r["operation"] + r["Volume Type"] or float(r["StartingRange"] or 0) != 0:
            continue
        if usage.startswith(OTHER_PRODUCTS):
            continue
        if usage not in CLASSES:
            fail(f"{v}: unknown storage usage type {usage} ({r['Volume Type']})")
        price, end = float(r["PricePerUnit"]), r["EndingRange"]
        if usage in found and found[usage][0] != price:
            fail(f"{v}: {usage} has prices {found[usage][0]} and {price}")
        found[usage] = (price, end)
    for usage, (price, end) in found.items():
        out.append({"effective_date": versions[v]["versionEffectiveBeginDate"][:10], "version": v, "storage_class": CLASSES[usage],
                    "usage_type": usage, "price_usd_per_gb_month": f"{price:.6f}".rstrip("0").rstrip("."),
                    "first_tier_up_to_gb": "" if end in ("Inf", "") else str(int(float(end)))})
out.sort(key=lambda r: (r["effective_date"], r["version"], r["storage_class"]))
with open(ROOT / "data" / "s3-storage-prices.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(out)
print(f"data/s3-storage-prices.csv: {len(out)} rows, {len(versions)} versions")
