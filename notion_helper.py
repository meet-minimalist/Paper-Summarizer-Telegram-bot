"""
# @ Author: Meet Patel
# @ Create Time: 2025-10-05 14:30:33
# @ Modified by: Meet Patel
# @ Modified time: 2025-10-12 23:16:18
# @ Description:
"""

import requests
import os
import asyncio
from dotenv import load_dotenv
from config import _log

# Load variables from the .env file into the environment
load_dotenv()

# --- CONFIGURATION ---
# Use environment variables for sensitive keys and IDs
NOTION_TOKEN = os.environ.get("NOTION_KEYS")
DATABASE_ID = os.environ.get("DATABASE_ID")
# ---------------------

# API headers
headers = {
    "Authorization": "Bearer " + NOTION_TOKEN,
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28",  # Use the latest stable version
}


async def create_notion_page(data: dict):
    """
    Asynchronously creates a new page in a Notion database.

    The blocking 'requests.post' call is run in a separate thread to avoid
    blocking the asyncio event loop.

    Args:
        data: A dictionary representing the properties of the new Notion page.

    Returns:
        The response object from the requests call.

    Raises:
        requests.exceptions.HTTPError: If the Notion API returns a non-200 status.
    """
    create_url = "https://api.notion.com/v1/pages"
    payload = {"parent": {"database_id": DATABASE_ID}, "properties": data}

    loop = asyncio.get_running_loop()
    res = await loop.run_in_executor(
        None, lambda: requests.post(create_url, headers=headers, json=payload)
    )

    if res.status_code == 200:
        _log.info("✅ Successfully added entry to Notion.")
    else:
        _log.error(f"❌ Notion API Error: {res.status_code}")
        _log.error(res.json())  # Print the full error details from Notion
        res.raise_for_status()  # Raise an exception for non-200 status codes

    return res
