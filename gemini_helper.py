"""
# @ Author: Meet Patel
# @ Create Time: 2025-10-05 14:30:28
# @ Modified by: Meet Patel
# @ Modified time: 2025-10-12 23:16:09
# @ Description:
"""

import google.generativeai as genai
import os
import re
from PIL import Image
import shutil
from pathlib import Path
import asyncio
from typing import Dict
from config import GEMINI_MODEL_NAME, GEMINI_INSTRUCTION, _log

genai.configure(api_key=os.environ.get("GEMINI_API_KEYS"))


async def _generate_content_async(prompt_parts: list):
    """
    Asynchronously generates content using the Gemini API.

    Args:
        prompt_parts: A list containing the parts of the prompt (text and images).

    Returns:
        The response from the Gemini API.
    """
    loop = asyncio.get_running_loop()
    model = genai.GenerativeModel(GEMINI_MODEL_NAME)
    return await loop.run_in_executor(None, model.generate_content, prompt_parts)


async def gemini_summarizer(
    input_md_file: Path, input_file_name: str, output_dir: Path
) -> Path:
    """
    Parses a Markdown file, sends its content to Gemini for summarization,
    and saves the result in a new directory with linked images.

    Args:
        input_md_file: Path to the input markdown file.
        input_file_name: Name of the input file.
        output_dir: The base directory where the new paper folder will be created.

    Returns:
        The path to the newly created paper directory.
    """
    image_map: Dict[str, Path] = {}
    prompt_parts = []

    _log.info("Parsing Markdown and preparing the prompt...")
    with open(input_md_file, "r", encoding="utf-8") as md_file:
        markdown_content = md_file.read()

    # Regex for standard Markdown image links
    image_pattern = r"!\[.*?\]\((.*?)\)"
    parts = re.split(image_pattern, markdown_content)
    base_dir = input_md_file.parent

    for i, content_part in enumerate(parts):
        is_image_path = i % 2 != 0
        if is_image_path:
            image_path = base_dir / Path(content_part)
            if image_path.exists():
                try:
                    tag = f"[Image {len(image_map) + 1}]"
                    image_map[tag] = image_path
                    prompt_parts.append(f"\n{tag}\n")
                    prompt_parts.append(Image.open(image_path))
                except Exception as e:
                    _log.info(f"Skipping image {image_path}: {e}")
            else:
                _log.info(f"Image not found, skipping: {image_path}")
        elif content_part.strip():
            prompt_parts.append(content_part)

    prompt_parts.append(GEMINI_INSTRUCTION)

    _log.info("Sending request to Gemini...")
    try:
        response = await _generate_content_async(prompt_parts)
        tagged_summary = response.text
        _log.info("Received summary from Gemini.")
        # _log.info(f"Raw Summary with tags:\n{tagged_summary}\n")
    except Exception as e:
        _log.info(f"Error calling Gemini API: {e}")
        raise

    # --- Create new directory structure ---
    paper_dir = output_dir / input_file_name
    images_dir = paper_dir / "Images"
    images_dir.mkdir(parents=True, exist_ok=True)
    output_md_file = paper_dir / f"{input_file_name}.md"

    _log.info(f"Post-processing: Replacing tags and copying images to '{paper_dir}'...")
    final_md_content = tagged_summary
    loop = asyncio.get_running_loop()

    # Copy images and replace tags with relative paths
    for tag, path in image_map.items():
        if tag in final_md_content:
            try:
                # Copy the image to the new 'Images' subfolder
                dest_path = images_dir / path.name
                await loop.run_in_executor(None, shutil.copy, path, dest_path)

                # Create a relative markdown link
                relative_path = f"./Images/{path.name}"
                md_link = f"![{tag.strip('[]')}]({relative_path})"
                final_md_content = final_md_content.replace(tag, md_link)
            except Exception as e:
                _log.info(f"Could not copy or link image {path}: {e}")

    try:
        with open(output_md_file, "w", encoding="utf-8") as f:
            f.write(final_md_content)
    except IOError as e:
        _log.info(f"Error writing to output file {output_md_file}: {e}")
        raise

    _log.info(f"\nSuccessfully created summary at '{paper_dir}'")
    return paper_dir
