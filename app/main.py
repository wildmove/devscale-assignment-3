from fastapi import FastAPI
from scalar_fastapi import get_scalar_api_reference

from app.modules.recipe.router import recipe_router

app = FastAPI(title="Find Recipe API")

app.include_router(recipe_router)


@app.get("/scalar")
def get_scalar():
    return get_scalar_api_reference(
        openapi_url="/openapi.json",
        title="Find Recipe API Reference",
    )
