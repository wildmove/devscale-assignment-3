from app.modules.recipe.services import (
    generate_queries,
    search_recipes,
    synthesize_recipe,
)
from app.worker import celery_app


@celery_app.task
def start_find_recipe(food_name: str):
    print(f"[find-recipe] Generating search queries for: {food_name}")
    queries = generate_queries(food_name)

    all_recipe_data = ""

    for query in queries:
        print(f"[find-recipe] Scraping web for query: {query}")
        result = search_recipes(query)
        if result:
            all_recipe_data += f"\n\n{result}"

    print("[find-recipe] Synthesizing final recipe report...")
    recipe_report = synthesize_recipe(food_name, all_recipe_data)
    if not recipe_report:
        raise ValueError("Failed to synthesize recipe report")

    # Save to markdown file
    safe_name = food_name.lower().replace(" ", "_")
    output_path = f"recipe_{safe_name}.md"
    print(f"[find-recipe] Saving report to {output_path}")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(recipe_report)

    print(f"[find-recipe] Done! Report saved to {output_path}")
