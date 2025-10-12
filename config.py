"""
# @ Author: Meet Patel
# @ Create Time: 2025-10-05 14:53:48
# @ Modified by: Meet Patel
# @ Modified time: 2025-10-12 23:15:51
# @ Description:
"""

import logging
from dotenv import load_dotenv
import os
from pathlib import Path

import warnings

# Load variables from the .env file into the environment
load_dotenv()

BASE_DIR = Path(__file__).parent.resolve()
CACHE_DIR = BASE_DIR / "cache"
CACHE_DIR.mkdir(exist_ok=True)

IMAGE_RESOLUTION_SCALE = 5.0

_log = logging.getLogger(__name__)
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)

# Silence noisy library loggers
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("telegram").setLevel(logging.WARNING)

# Suppress the specific UserWarning from torch.utils.data.dataloader
warnings.filterwarnings(
    "ignore",
    message=".*'pin_memory' argument is set as true but no accelerator is found.*",
)

GEMINI_MODEL_NAME = "gemini-2.5-flash"

NOTION_TEXT_LIMIT = 2000  # Notion API limit for rich text content

# --- GITHUB CONFIGURATION ---
GIT_TOKEN = os.environ.get("GIT_TOKEN")
GIT_REPO_OWNER = "meet-minimalist"
GIT_REPO_NAME = "Paper-Summaries"
GIT_BRANCH = "main"

# --- GEMINI PROMPT INSTRUCTION ---
GEMINI_INSTRUCTION = """
---
Act as an expert research analyst. Your task is to provide a detailed summary of the document above. Please format the entire response using Markdown.

Structure your summary with the following sections:

1.  **Problem Statement**: What is the core problem or research gap the paper addresses?
2.  **Methodology**: Describe the key techniques, architecture, or approach proposed by the authors.
3.  **Key Results & Analysis**: Summarize the main experimental findings. **Present quantitative results, such as model performance metrics, benchmark comparisons, or ablation study outcomes, in a Markdown table for clarity.**
4.  **Core Contribution**: What is the single most significant and novel contribution of this work to the field?
5.  **Open Source Contributions**: Identify any open-source contributions mentioned (e.g., code, datasets). Provide links if available in the text.
6.  **Noteworthy Citations**: List 2-3 of the most relevant cited papers that a reader might want to explore for further context.

Keep each section concise but informative. Focus on the most important aspects that would help someone understand the paper's value quickly.

If any images are relevant to the summary, you MUST include their corresponding tags (e.g., [Image 1], [Image 2]) directly in the text where they are relevant.
"""
