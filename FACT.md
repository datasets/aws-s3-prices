# Fact sheet (for the fact check; excluded from DataHub sync)

```sh
python3 - <<'PY'
import csv
r=list(csv.DictReader(open('data/s3-storage-prices.csv')))
for cls in sorted({x['storage_class'] for x in r}):
    s=[(x['effective_date'], x['price_usd_per_gb_month'], x['first_tier_up_to_gb']) for x in r if x['storage_class']==cls]
    ch=[]; prev=None
    for d,p,t in s:
        if (p,t)!=prev: ch.append((d,p,t)); prev=(p,t)
    print(cls, len(s), ch)
PY
```

Expected: 697 rows, 74 versions (2015-10-01 to 2026-12-01), 12 classes. Standard 0.03 (to 1,024 GB) -> 0.023 (to 51,200 GB) from 2016-12-01, unchanged since. One Zone-IA 0.01 from 2018-03; Glacier Instant Retrieval 0.004 from 2021-11; Intelligent-Tiering Deep Archive Access 0.00099 from 2020-10; Glacier 0.007 -> 0.004 (2016-12) -> 0.0036 (2021-12). Deep Archive storage (GDA-ByteHrs) absent from the S3 offer.
