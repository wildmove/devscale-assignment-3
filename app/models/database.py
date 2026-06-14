from sqlmodel import Field, SQLModel


class Recipe(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    food_name: str
    content: str
