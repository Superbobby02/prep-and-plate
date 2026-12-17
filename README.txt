Prep & Plate v3 meal planner upgrade

This is a patch for the existing v3 app.js, NOT a complete app ZIP.

1. Back up your existing Prep & Plate GitHub repository and export app data.
2. Download the v3 project files to a computer.
3. Put upgrade.py in the same folder as app.js.
4. Run: python upgrade.py
5. Check the updated app.js and upload it to GitHub to redeploy Render.

New features: generate all 21 weekly slots and replace any individual meal.
Uses existing saved recipes, plus TheMealDB name search if the library is small.
If the search fails, saved recipes are used. Repeats may occur when the pool is small.
Breakfast classification is approximate. Generated recipes are saved to the library.
The patch does not change your other app files.

For a ready-to-upload full build without needing to run a patch, upload your actual v3 project ZIP to Copilot so it can be edited and packaged directly.
