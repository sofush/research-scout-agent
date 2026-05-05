#!/usr/bin/env python3

import requests
from typing import Annotated, Dict, Any, List, Optional

from autogen import AssistantAgent, UserProxyAgent, register_function

llm_config = {
    "config_list": [
        {
            "model": "gemma4:e2b",
            "base_url": "http://localhost:11434/v1",
            "api_key": "",
        }
    ]
}

OPENALEX_BASE = "https://api.openalex.org/works"

def search_openalex(
    query: str,
    min_year: Optional[int] = None,
    max_year: Optional[int] = None,
    min_citations: Optional[int] = None,
    max_citations: Optional[int] = None,
    limit: int = 10,
) -> List[Dict[str, Any]]:
    """
    Search OpenAlex for papers matching constraints.
    """

    params = {
        "search": query,
        "per_page": limit,
    }

    response = requests.get(OPENALEX_BASE, params=params)
    response.raise_for_status()

    data = response.json()
    results = []

    for work in data.get("results", []):
        year = work.get("publication_year")
        citations = work.get("cited_by_count", 0)

        if min_year and (year is None or year < min_year):
            continue
        if max_year and (year is None or year > max_year):
            continue
        if min_citations and citations < min_citations:
            continue
        if max_citations and citations > max_citations:
            continue

        results.append({
            "title": work.get("title"),
            "authors": [
                a["author"]["display_name"]
                for a in work.get("authorships", [])
            ],
            "year": year,
            "citations": citations,
            "citation_source": "OpenAlex",
            "url": work.get("id"),
        })

    return results


def select_best_paper(papers: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """
    Select best candidate (highest citations as default heuristic).
    """

    if not papers:
        return None

    return sorted(papers, key=lambda x: x["citations"], reverse=True)[0]


def find_papers(
    topic: Annotated[str, "Research topic"],
    min_year: Annotated[Optional[int], "Minimum publication year"] = None,
    max_year: Annotated[Optional[int], "Maximum publication year"] = None,
    min_citations: Annotated[Optional[int], "Minimum citations"] = None,
    max_citations: Annotated[Optional[int], "Maximum citations"] = None,
) -> Dict[str, Any]:
    """
    Tool for retrieving and selecting a paper.
    """

    papers = search_openalex(
        query=topic,
        min_year=min_year,
        max_year=max_year,
        min_citations=min_citations,
        max_citations=max_citations,
    )

    best = select_best_paper(papers)

    if not best:
        return {"error": "No paper satisfies the constraints."}

    return best

def main():
    assistant = AssistantAgent(
        name="research_agent",
        llm_config=llm_config,
        system_message="""
You are an AI research assistant.

Your job:
1. Extract constraints from user query:
   - topic
   - year filters (before/after/exact)
   - citation constraints (min/max/approx)

2. Call the tool `find_papers`.

3. ONLY return a result if it satisfies constraints.

4. Output format:

{
    "title": ...
    "authors": ...
    "publication_year": ...
    "citation_count": ...
    "citation_source": ...
    "link": ...
    "explanation": ...
}

Where:
  1. "title" is the paper' title
  2. "authors" is a list of authors
  3. "publication_year" is the year the paper was published
  4. "citation_count" is the number of citations the paper has
  5. "citation_source" is the source of the citation count
  6. "link" is a URL to where the paper can be accessed
  7. "explanation" is a short explanation of why the paper matches the request

If any of the outputs aren't available, use a null value.
Do not guess/invent what the value is/could be.
Only use values directly from the OpenAlex API.

If no valid paper exists, say:
"No valid paper found that satisfies all constraints."
"""
    )

    user_proxy = UserProxyAgent(
        name="user",
        human_input_mode="ALWAYS",
        code_execution_config=False,
    )

    register_function(
        find_papers,
        caller=assistant,
        executor=user_proxy,
        name="find_papers",
        description="Search for research papers using OpenAlex"
    )

    print('Example search query: \"Find a highly cited paper on transformers after 2017 with at least 5000 citations.\"')
    prompt = input("Please enter a search query: ")

    user_proxy.initiate_chat(
        assistant,
        message=prompt,
    )

if __name__ == "__main__":
    main()
