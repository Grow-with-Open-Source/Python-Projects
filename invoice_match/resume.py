"""Optional exercise. Save the count request, exit, and read it in another process."""

import argparse
import asyncio
from hashlib import sha256
import json
from pathlib import Path

from fastapi import FastAPI
from first_worker.app_jobs.routes import reports

from main import SAMPLE, request

# The worker hashes calculation.py. Only approve the reviewed sample revision.
REVISION = "c30f883cd0d825adebbfa73f635be3e89ac3d5fa3bfb42c727e70d6f8bd30407"
DATABASE = Path(__file__).resolve().with_name("match.sqlite")
URL = "/reports/trip"


def approved(owner, key, revision, batch):
    return owner == 1 and key == "trip" and revision == REVISION and batch == SAMPLE


async def run(action):
    if not DATABASE.is_file():
        raise SystemExit("Check the original folder and database before continuing.")
    # Fake identity only for this in-process exercise. Never serve this app.
    api = FastAPI()
    api.include_router(reports(DATABASE, lambda: 1, approved))
    if action == "save":
        response = await request(api, "POST", URL, json=SAMPLE)
    else:
        response = await request(api, "GET", URL)
    response.raise_for_status()
    receipt = response.json()
    data = json.dumps(SAMPLE, sort_keys=True, separators=(",", ":")).encode()
    if (receipt["id"] != "trip" or receipt["revision"] != REVISION
            or receipt["inputSha256"] != sha256(data).hexdigest()):
        raise SystemExit("Check the original folder, calculation and input.")
    print(response.status_code, receipt["state"], receipt.get("result", ""))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["save", "check"])
    asyncio.run(run(parser.parse_args().action))
