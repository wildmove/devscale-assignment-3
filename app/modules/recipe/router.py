from fastapi import APIRouter, status

from app.modules.recipe.schema import CreateRecipeJob
from app.modules.recipe.tasks import start_find_recipe

recipe_router = APIRouter(prefix="/recipe", tags=["recipe"])


@recipe_router.post("/", status_code=status.HTTP_202_ACCEPTED)
def create_recipe_job(payload: CreateRecipeJob):
    """
    Submit a background job to find and compile a recipe for the given food name.
    The result will be saved as a markdown file once the job completes.
    """
    start_find_recipe.delay(payload.food_name)  # type: ignore

    return {
        "message": f"Recipe search job started for '{payload.food_name}'!",
        "note": "The report will be saved as recipe_<food_name>.md when done.",
    }
