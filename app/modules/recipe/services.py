from pydantic import BaseModel, Field

from app.modules.recipe.utils import apify_client, oai_client
from .prompts import GENERATE_QUERIES, SUMMARIZE_SYSTEM_PROMPT, SYNTHESIZE_SYSTEM_PROMPT


class Queries(BaseModel):
    queries: list[str] = Field(description="The search queries to find the recipe")


def generate_queries(food_name: str) -> list[str]:
    """Ask OpenAI to generate targeted search queries for a given food name."""
    res = oai_client.beta.chat.completions.parse(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": GENERATE_QUERIES},
            {"role": "user", "content": food_name},
        ],
        response_format=Queries,
    )

    content = res.choices[0].message.parsed
    if content is None:
        raise ValueError("No queries were generated")

    return content.queries


def search_recipes(query: str) -> str:
    """
    Use Apify's Google Search Scraper actor to find recipe pages,
    then scrape the top result with the Website Content Crawler.
    Returns a summarized text of the scraped content.
    """
    # Step 1: Google Search via Apify actor
    search_run = apify_client.actor("apify/google-search-scraper").call(
        run_input={
            "queries": query,
            "maxPagesPerQuery": 1,
            "resultsPerPage": 5,
            "languageCode": "en",
            "countryCode": "us",
        }
    )

    # Domains to skip (social media, video platforms that block scraping)
    BLOCKED_DOMAINS = (
        "instagram.com", "tiktok.com", "facebook.com",
        "twitter.com", "x.com", "youtube.com", "pinterest.com",
    )

    # Collect top result URLs from the search
    urls: list[str] = []
    search_dataset = apify_client.dataset(search_run.default_dataset_id)
    for item in search_dataset.iterate_items():
        organic_results = item.get("organicResults", [])
        for result in organic_results:
            url = result.get("url")
            if url and not any(domain in url for domain in BLOCKED_DOMAINS):
                urls.append(url)
            if len(urls) >= 3:  # top 3 scrapeable URLs
                break
        if urls:
            break  # only need results from the first page

    if not urls:
        return f"No results found for query: {query}"

    # Step 2: Scrape the content of the top URLs using Website Content Crawler
    crawl_run = apify_client.actor("apify/website-content-crawler").call(
        run_input={
            "startUrls": [{"url": u} for u in urls[:2]],  # scrape top 2 URLs
            "maxCrawlDepth": 0,  # only the landing page, no deep crawl
            "maxCrawlPages": 2,
        }
    )

    # Collect scraped text content
    raw_texts: list[str] = []
    crawl_dataset = apify_client.dataset(crawl_run.default_dataset_id)
    for item in crawl_dataset.iterate_items():
        text = item.get("text", "")
        url = item.get("url", "")
        if text:
            raw_texts.append(f"Source: {url}\n\n{text[:3000]}")  # cap per page

    if not raw_texts:
        return f"Could not extract content for query: {query}"

    combined = "\n\n---\n\n".join(raw_texts)
    full_text = f"Original Search Query: {query}\n\n{combined}"

    return summarize(full_text)


def summarize(text: str) -> str:
    """Summarize raw scraped text into structured recipe notes."""
    res = oai_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": SUMMARIZE_SYSTEM_PROMPT},
            {"role": "user", "content": text},
        ],
    )

    content = res.choices[0].message.content
    return content or ""


def synthesize_recipe(food_name: str, context: str) -> str:
    """Synthesize a final comprehensive recipe report from all gathered context."""
    res = oai_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": SYNTHESIZE_SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"Food Name: {food_name}\n\nGathered Recipe Data:\n{context}",
            },
        ],
    )

    content = res.choices[0].message.content
    return content or ""
