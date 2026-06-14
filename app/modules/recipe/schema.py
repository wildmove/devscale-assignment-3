from pydantic import BaseModel


class CreateRecipeJob(BaseModel):
    food_name: str
