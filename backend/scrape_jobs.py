"""
Job Scraper Script

Fetches live job opportunities from RemoteOK API and saves to database.
Run this script to populate the job listings.
"""
import asyncio
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from app.tools.update_job_feed import main

if __name__ == "__main__":
    # Run the job scraper with default settings
    # Fetches 40 jobs from Africa, MENA, Remote regions
    exit_code = main()
    sys.exit(exit_code)
