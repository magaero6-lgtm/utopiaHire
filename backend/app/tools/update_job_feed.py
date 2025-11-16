from __future__ import annotations

import argparse
from pathlib import Path
from typing import Iterable, Optional

from ..services.job_feed import fetch_remoteok_jobs_sync, write_jobs_to_file
from ..services.job_service import DATA_PATH


def _parse_regions(value: str) -> Optional[Iterable[str]]:
    items = [item.strip() for item in value.split(",") if item.strip()]
    return items or None


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Fetch remote job listings and refresh the local job dataset."
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=40,
        help="Maximum number of jobs to keep (default: 40).",
    )
    parser.add_argument(
        "--regions",
        type=str,
        default="Africa,MENA,Remote",
        help="Comma-separated region keywords to filter by (default: Africa,MENA,Remote).",
    )
    parser.add_argument(
        "--destination",
        type=str,
        default=str(DATA_PATH),
        help="Path to the job dataset JSON file (default: app/data/sample_jobs.json).",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=15.0,
        help="HTTP timeout in seconds (default: 15).",
    )
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    regions = _parse_regions(args.regions)
    try:
        jobs = fetch_remoteok_jobs_sync(limit=args.limit, region_keywords=regions, timeout=args.timeout)
    except Exception as exc:  # pragma: no cover - CLI feedback
        parser.error(f"Job feed download failed: {exc}")
        return 1

    if not jobs:
        parser.error("No jobs fetched; dataset was not updated.")
        return 1

    destination = Path(args.destination)
    write_jobs_to_file(jobs, destination=destination)

    print(f"Saved {len(jobs)} jobs to {destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
