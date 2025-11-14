"""
# @ Author: Meet Patel
# @ Create Time: 2025-10-05 14:30:28
# @ Modified by: Meet Patel
# @ Modified time: 2025-11-09 15:40:17
# @ Description:
"""

import google.generativeai as genai_api
import os
from pathlib import Path
import asyncio
import httpx
import functools
from io import BytesIO
from config import GEMINI_MODEL_NAME, GEMINI_INSTRUCTION, _log

genai_api.configure(api_key=os.environ.get("GEMINI_API_KEYS"))


async def gemini_summarizer_from_pdf(
    document_path_or_url: Path | str, input_file_name: str, output_dir: Path
) -> Path:
    """
    Uploads a PDF to the Gemini API, generates a summary, and saves it to a
    Markdown file.

    Args:
        document_path_or_url: The local path or URL of the PDF to process.
        input_file_name: The base name for the output files.
        output_dir: The base directory where the new paper folder will be created.

    Returns:
        The path to the newly created paper directory.
    """
    _log.info(f"Processing '{document_path_or_url}' with Gemini File API...")
    loop = asyncio.get_running_loop()
    client = genai_api.GenerativeModel(GEMINI_MODEL_NAME)

    # Upload the file to the Gemini API
    try:
        if isinstance(document_path_or_url, Path):
            pdf_file = await loop.run_in_executor(
                None, genai_api.upload_file, document_path_or_url
            )
        else:  # It's a URL string
            async with httpx.AsyncClient(follow_redirects=True) as http_client:
                response = await http_client.get(document_path_or_url)
                response.raise_for_status()
                pdf_file = await loop.run_in_executor(
                    None,
                    functools.partial(
                        genai_api.upload_file, mime_type="application/pdf"
                    ),
                    BytesIO(response.content),
                )
        _log.info(f"Successfully uploaded file: {pdf_file.name}")
    except Exception as e:
        _log.error(f"Error uploading file to Gemini: {e}")
        raise

    # Generate the summary
    _log.info("Sending request to Gemini...")
    try:
        response = await client.generate_content_async([pdf_file, GEMINI_INSTRUCTION])
        _log.info("Received summary from Gemini.")
    except Exception as e:
        _log.error(f"Error calling Gemini API: {e}")
        raise

    # Create directory and save the summary
    paper_dir = output_dir / input_file_name
    paper_dir.mkdir(parents=True, exist_ok=True)
    output_md_file = paper_dir / f"{input_file_name}.md"

    output_md_file.write_text(response.text, encoding="utf-8")

    _log.info(f"\nSuccessfully created summary at '{paper_dir}'")
    return paper_dir
