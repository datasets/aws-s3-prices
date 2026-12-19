Amazon S3 Standard storage has cost $0.023 per gigabyte-month since December 2016. What Amazon charges to store a gigabyte for a month in S3, for every storage class except Glacier Deep Archive, in every version of its price list since October 2015 (US East). From the AWS Price List, updated monthly.

## What stands out

- **Ten years without a cut.** S3 Standard storage in US East fell from $0.030 to $0.023 per GB-month in December 2016 and has not changed since, through 70 versions of the price list.
- **Cheaper classes, not cheaper storage.** AWS has added classes instead: One Zone-Infrequent Access at $0.010 (2018), Glacier Instant Retrieval at $0.004 (2021) and Intelligent-Tiering's Deep Archive Access tier at $0.00099 (2020).
- **Archive storage got cheaper.** Glacier (now Glacier Flexible Retrieval) fell from $0.007 in 2015 to $0.004 in 2016 and $0.0036 in 2021.

## Data

### data/s3-storage-prices.csv

One row per price-list version and storage class (697 rows, 74 versions from October 2015 to December 2026, 12 classes): date the version took effect, version id, storage class, AWS usage type, on-demand price per GB-month in the first volume tier, and that tier's upper limit.

## Caveats

- **One region, first tier.** Prices are for US East (N. Virginia), AWS's oldest region, and the first volume tier: Standard storage beyond 50 TB a month costs a little less per GB.
- **Storage only.** Requests, data transfer and retrieval fees, which can dominate a bill, are not included.
- **Not in this file.** Glacier Deep Archive storage is priced in a separate AWS price list; storage for S3 Tables, Vectors and similar products is left out.
- **Dates are version windows.** `effective_date` is the start of the period AWS says a price-list version covers; for a newly launched class it can be weeks before the launch.
- **Nominal dollars.** Prices are not adjusted for inflation.

## Source and licence

Source: AWS Price List Bulk API, Amazon S3 offer (https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonS3/index.json), every version's US East CSV, downloaded 19 December 2026.

Licence: public domain. Published prices are facts and not subject to copyright; the price list is public and needs no key. AWS states: "This pricing list is for informational purposes only. All prices are subject to the additional terms included in the pricing pages on http://aws.amazon.com." Please credit Amazon Web Services.

## Upkeep

Updated monthly: a GitHub Actions workflow (`.github/workflows/update.yml`) re-fetches the price list on the 20th of each month, rebuilds the CSV (`scripts/fetch.py`, `scripts/build.py`) and commits it after the data gate passes.
