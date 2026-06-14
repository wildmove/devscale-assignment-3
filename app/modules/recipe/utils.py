from apify_client import ApifyClient
from openai import OpenAI

from app.core.settings import settings

oai_client = OpenAI(api_key=settings.openai_api_key)
apify_client = ApifyClient(token=settings.apify_api_key)
