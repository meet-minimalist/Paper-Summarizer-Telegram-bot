"""
# @ Author: Meet Patel
# @ Create Time: 2025-10-06 09:02:31
# @ Modified by: Meet Patel
# @ Modified time: 2025-10-12 23:15:39
# @ Description:
"""

import arxiv


def parse_arxiv_paper(arxiv_url):
    """
    Parses an arXiv URL to extract paper metadata.

    Args:
        arxiv_url: The URL of the arXiv paper (abstract or PDF).

    Returns:
        A dictionary containing the paper's title, authors, abstract,
        publication date, and PDF URL.
    """
    # Extract arXiv ID from URL
    arxiv_id = arxiv_url.split("/")[-1]
    if "v" in arxiv_id:
        arxiv_id = arxiv_id.split("v")[0]

    # Search for the paper
    search = arxiv.Search(id_list=[arxiv_id])
    paper = next(search.results())

    # Extract information
    paper_info = {
        "title": paper.title,
        "authors": [author.name for author in paper.authors],
        "abstract": paper.summary,
        "published": paper.published.strftime("%Y-%m-%d"),
        "pdf_url": paper.pdf_url,
    }

    return paper_info


if __name__ == "__main__":
    # Example usage
    url = "https://arxiv.org/abs/1706.03762"
    paper_data = parse_arxiv_paper(url)
    print(f"Title: {paper_data['title']}")
    print(f"Authors: {', '.join(paper_data['authors'])}")
    print(f"Abstract: {paper_data['abstract'][:200]}...")
