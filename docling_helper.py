"""
# @ Author: Meet Patel
# @ Create Time: 2025-10-05 14:39:40
# @ Modified by: Meet Patel
# @ Modified time: 2025-10-12 23:16:06
# @ Description:
"""

import time
from pathlib import Path
import asyncio
from typing import Union
from docling_core.types.doc import ImageRefMode, PictureItem, TableItem

from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import DocumentConverter, PdfFormatOption

from config import IMAGE_RESOLUTION_SCALE, _log, CACHE_DIR


def _process_pdf_sync(input_doc_path: Union[Path, str]) -> Path:
    """
    Synchronously processes a PDF file using the docling library to convert it
    to Markdown and extract images.

    Args:
        input_doc_path: The path or URL to the input PDF document.

    Returns:
        The path to the generated Markdown file.
    """
    _log.info(f"Processing file '{input_doc_path}' using docling.")
    pipeline_options = PdfPipelineOptions()
    pipeline_options.images_scale = IMAGE_RESOLUTION_SCALE
    pipeline_options.generate_page_images = True
    pipeline_options.generate_picture_images = True

    doc_converter = DocumentConverter(
        format_options={
            InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)
        }
    )

    start_time = time.time()
    conv_res = doc_converter.convert(input_doc_path)
    doc_filename = conv_res.input.file.stem

    # Save markdown with externally referenced pictures
    md_filename = Path(CACHE_DIR) / Path(f"{doc_filename}.md")
    conv_res.document.save_as_markdown(
        md_filename,
        artifacts_dir=Path(CACHE_DIR) / Path("Images"),
        image_mode=ImageRefMode.REFERENCED,
    )
    end_time = time.time() - start_time
    _log.info(f"Document converted and figures exported in {end_time:.2f} seconds.")
    return md_filename


async def process_pdf_file(input_doc_path: Union[Path, str]) -> Path:
    """
    Asynchronously processes a PDF file using docling in a separate thread.

    Args:
        input_doc_path: The path or URL to the input PDF document.

    Returns:
        The path to the generated Markdown file.
    """
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, _process_pdf_sync, input_doc_path)
