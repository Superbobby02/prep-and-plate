# Prep & Plate v3: personal Android web app

## Run locally

Install Python 3, then in this folder:

1. `pip install -r requirements.txt`
2. `python server.py`
3. Visit `http://localhost:8000` on the same computer.

## Deploy on Render

1. Keep your current live app and data intact until this version is tested. Export a backup from your current app if available.
2. Put the contents of this folder at the root of a **new** GitHub repository, or update your existing repository **only after backing it up**.
3. Create a Render Blueprint using `render.yaml` (or configure a Python web service: build `pip install -r requirements.txt`, start `python server.py`, health `/health`).
4. Open the HTTPS Render URL in Chrome on Android. Use Chrome's Add to Home screen / Install app option if offered.
5. Test importing a recipe, scaling `1 1/2`, editing sections, and adding an extra grocery item.

## Features

- TheMealDB name search (development API), save and view recipes
- Structured website recipe importer with WP Recipe Maker and some Tasty Recipes ingredient group support
- Mixed fractions (`1 1/2`, `1-1/2`, `1½`, `½`), decimal quantities and servings scaling
- Edit imported recipes, ingredient sections and instructions, create your own recipe
- Weekly breakfast/lunch/dinner planner
- Grocery list with manual extra items, checkmarks and removal
- Pantry list, meal prep checklists, nutrition goals (only sourced nutritional values)
- Export and restore **v3** JSON backups; phone-friendly PWA shell

## Honest limitations

- Ingredient groups are only automatic when source HTML has recognizable group markup. Use Edit to correct missing sections.
- TheMealDB free test key `1` is intended for development. It is not a search engine for all websites.
- No TikTok/Instagram video analysis, cloud sync, accounts, accurate nutrition estimation for missing data, unit conversions, or automatic pantry subtraction.
- Browser storage is local and may be lost if browser data is cleared. **v3 does not automatically migrate v2 or earlier browser data.**
- Importing is limited to public HTTPS pages with JSON-LD recipes; sites may block server-side access. No guarantee every Chunky Chef page imports correctly.
- The nutrition screen shows totals for the entire planned week alongside daily goals, so don't treat the comparison as a daily intake report.
- This is a development test build, not a published Play Store app. The site is publicly reachable unless you add authentication.
