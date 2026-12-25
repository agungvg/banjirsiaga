"""AWS Lambda handler (blueprint, not deployed): hourly Open-Meteo fetch ->
S3 raw snapshot with provenance -> ClickHouse Cloud INSERT via HTTPS."""
import os, json, datetime
# Reuses src/fetch_open_meteo.py city list/logic in the deployed bundle.
def handler(event, context):
    return {"statusCode": 200, "body": json.dumps({
        "note": "blueprint handler — wire fetch_open_meteo + boto3 S3 put + ClickHouse HTTPS INSERT",
        "bucket": os.getenv("RAW_BUCKET"), "at": datetime.datetime.utcnow().isoformat()})}
