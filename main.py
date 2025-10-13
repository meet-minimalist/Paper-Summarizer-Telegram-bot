"""
# @ Author: Meet Patel
# @ Create Time: 2025-10-05 00:05:34
# @ Modified by: Meet Patel
# @ Modified time: 2025-10-12 23:16:14
# @ Description:
"""

from telegram.ext import Application, MessageHandler, filters, ContextTypes
from telegram import Update
from datetime import datetime
from pathlib import Path
import os
import re
from docling_helper import process_pdf_file
from gemini_helper import gemini_summarizer
import asyncio
from arxiv_helper import parse_arxiv_paper
from notion_helper import create_notion_page
from github_helper import upload_directory_to_github
from config import GIT_TOKEN, GIT_REPO_OWNER, GIT_REPO_NAME, GIT_BRANCH
import re

from config import _log, CACHE_DIR


async def process_file(
    message: Update.message,
    document_path_or_url: Path | str,
    file_name: str,
    paper_data: dict = None,
) -> None:
    """
    Processes a given document (PDF path or URL) by summarizing it, uploading
    the summary to GitHub, and creating a Notion page.

    Args:
        message: The Telegram message object to reply to.
        document_path_or_url: The local path or URL of the PDF to process.
        file_name: The base name for the output files.
        paper_data: A dictionary with metadata from arXiv (if applicable).
    """
    # Ensure paper_data is a dictionary to prevent errors on .get() calls
    if paper_data is None:
        paper_data = {}

    try:
        docling_md_file_path = await process_pdf_file(document_path_or_url)
    except Exception as e:
        docling_error_str = f"Docling error: {e}"
        _log.info(docling_error_str)
        await message.reply_text(docling_error_str)
        return

    try:
        gemini_paper_dir = await gemini_summarizer(
            docling_md_file_path, file_name, CACHE_DIR
        )
        gemini_summary_file = gemini_paper_dir / f"{gemini_paper_dir.name}.md"
        with open(gemini_summary_file, "r", encoding="utf-8") as f:
            gemini_summary_data = f.read()
    except Exception as e:
        gemini_error_str = f"Gemini error: {e}"
        _log.info(gemini_error_str)
        await message.reply_text(gemini_error_str)
        return

    try:
        # Upload the entire summary directory to GitHub
        _log.info(f"Uploading summary for '{file_name}' to GitHub...")
        upload_directory_to_github(
            token=GIT_TOKEN,
            repo_owner=GIT_REPO_OWNER,
            repo_name=GIT_REPO_NAME,
            local_directory_path=gemini_paper_dir,
            commit_message=f"Added summary for {file_name}",
            branch=GIT_BRANCH,
        )
    except Exception as e:
        github_error_str = f"GitHub upload error: {e}"
        _log.info(github_error_str)
        await message.reply_text(github_error_str)
        return

    # Construct the URL to the main markdown file in the GitHub repo
    md_repo_path = (
        (gemini_paper_dir / f"{gemini_paper_dir.name}.md")
        .relative_to(CACHE_DIR)
        .as_posix()
    )
    git_url = f"https://github.com/{GIT_REPO_OWNER}/{GIT_REPO_NAME}/blob/{GIT_BRANCH}/{md_repo_path}"

    new_page_data = {
        # Title property ('Title')
        "Title": {"title": [{"text": {"content": paper_data.get("title", None)}}]},
        # Rich Text property ('Summary')
        "Git Summary URL": {"url": git_url},
        # URL property ('URL')
        "URL": {"url": paper_data.get("pdf_url", None)},
        # Date property ('Publication Date')
        "Publication Date": {"date": {"start": paper_data.get("published", None)}},
        "Status": {"select": {"name": "To Read"}},
    }

    try:
        await create_notion_page(data=new_page_data)
        success_message = f"✅ Successfully processed '{file_name}'.\n\nSummary available at: {git_url}"
        await message.reply_text(success_message)
    except Exception as e:
        notion_error_str = f"Notion error: {e}"
        _log.info(notion_error_str)
        await message.reply_text(notion_error_str)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handles incoming Telegram messages.

    If a PDF document is received, it is downloaded and processed.
    If a text message containing an arXiv URL is received, the paper is
    fetched and processed.
    """
    message = update.message
    user = message.from_user
    document = message.document

    if document:
        _log.info(
            f"[{datetime.now()}] Received document '{document.file_name}' from {user.first_name}."
        )
        file = await context.bot.get_file(document.file_id)

        file_path = CACHE_DIR / document.file_name
        await file.download_to_drive(file_path)

        _log.info(f"File saved: {file_path}")
        await message.reply_text(f"Received '{document.file_name}'. Processing...")
        # Run processing in the background
        file_name = file_path.stem
        asyncio.create_task(process_file(message, file_path, file_name))

    elif message.text:
        _log.info(f"[{datetime.now()}] Message from {user.first_name}: {message.text}")
        if "arxiv" in message.text:
            arxiv_url = re.search(r"https?:\/\/\S+", message.text).group()
            paper_name = arxiv_url.split("/")[-1].replace("pdf", "")
            paper_data = parse_arxiv_paper(arxiv_url)
            if "abs" in arxiv_url:
                arxiv_pdf_url = arxiv_url.replace("abs", "pdf")
            else:
                arxiv_pdf_url = arxiv_url  # Assume it's already a PDF link
            await message.reply_text(
                f"Received arXiv paper '{paper_name}'. Processing..."
            )
            # Run processing in the background
            asyncio.create_task(
                process_file(message, arxiv_pdf_url, paper_name, paper_data)
            )
        else:
            doc_not_supported_error = "Given message or document is not supported."
            _log.info(doc_not_supported_error)
            await message.reply_text(doc_not_supported_error)


def main():
    """Main function - simple and robust"""
    print("Starting Telegram bot server...")

    # Create and configure application
    application = (
        Application.builder().token(os.environ.get("TELEGRAM_BOT_KEYS")).build()
    )

    # Add handlers
    application.add_handler(
        MessageHandler(filters.TEXT | filters.Document.PDF, handle_message)
    )

    print("Bot is running. Press Ctrl+C to stop.")

    # Start polling - let the library handle the event loop
    application.run_polling(
        drop_pending_updates=True,
        close_loop=False,  # Important for Windows
    )


if __name__ == "__main__":
    main()
