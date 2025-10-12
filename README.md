# Paper Summarizer Telegram Bot

This project is a Telegram bot that automates the process of summarizing academic papers from arXiv. You can send the bot an arXiv paper URL or a PDF file, and it will process the document, generate a detailed summary using the Gemini API, upload the summary to a GitHub repository, and create an entry in a Notion database with the paper's details and a link to the summary.

## Features

- **Telegram Bot Interface**: Interact with the summarizer easily through Telegram.
- **Process arXiv URLs**: Simply send a link to an arXiv paper abstract or PDF.
- **Process PDF Files**: Upload a PDF document directly to the bot.
- **Document Parsing**: Uses `docling` to parse PDF content, including text and images, into Markdown.
- **AI-Powered Summarization**: Leverages Google's Gemini Pro to generate structured summaries of the paper's content.
- **GitHub Integration**: Automatically uploads the generated Markdown summary and associated images to a designated GitHub repository.
- **Notion Integration**: Creates a new entry in a Notion database with the paper's title, URL, publication date, and a link to the summary on GitHub.
- **Asynchronous Processing**: Handles file downloads and API calls asynchronously to ensure the bot remains responsive.

## Workflow

1.  **Input**: A user sends a message to the Telegram bot containing either an arXiv URL or a PDF file.
2.  **Download & Parse**:
    -   For an arXiv URL, the bot fetches the paper's metadata and PDF.
    -   For a file, the bot downloads the PDF.
    -   The PDF is processed by `docling` to extract text and images into a local Markdown file.
3.  **Summarize**: The Markdown content and images are sent to the Gemini API, which returns a structured summary based on a predefined prompt.
4.  **Upload to GitHub**: The generated summary (as a `.md` file) and any extracted images are uploaded to a specified GitHub repository.
5.  **Log to Notion**: A new page is created in a Notion database containing the paper's metadata (Title, URL, Publication Date) and a link to the summary file in the GitHub repository.
6.  **Notification**: The user receives a confirmation message on Telegram once the process is complete, or an error message if a step fails.

## Setup

1.  **Clone the repository**:
    ```bash
    git clone <repository-url>
    cd <repository-directory>
    ```

2.  **Create a virtual environment and install dependencies**:
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
    pip install -r requirements.txt
    ```

3.  **Create a `.env` file** in the root directory and add your API keys and IDs. You can use an `.env.example` file as a template:
    ```env
    TELEGRAM_BOT_KEYS="your_telegram_bot_token"
    GEMINI_API_KEYS="your_gemini_api_key"
    NOTION_KEYS="your_notion_integration_token"
    DATABASE_ID="your_notion_database_id"
    GIT_TOKEN="your_github_personal_access_token"
    ```

4.  **Configure `config.py`**: Update the GitHub repository details (`GIT_REPO_OWNER`, `GIT_REPO_NAME`, `GIT_BRANCH`) in the `config.py` file to point to your repository.

5.  **Run the bot**:
    ```bash
    python main.py
    ```
