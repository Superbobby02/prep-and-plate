import json,unittest
from bs4 import BeautifulSoup
import server
class TestImporter(unittest.TestCase):
 def test_grouping(self):
  html='''<div class="wprm-recipe-ingredient-group"><h4 class="wprm-recipe-group-name">For the sauce</h4><ul><li class="wprm-recipe-ingredient"><span>1 1/2</span> <span>cups</span> <span>cream</span></li></ul></div><div class="wprm-recipe-ingredient-group"><h4 class="wprm-recipe-group-name">For the chicken</h4><ul><li class="wprm-recipe-ingredient">2 lbs chicken</li></ul></div>'''
  groups=server.ingredient_groups(BeautifulSoup(html,'html.parser'),['1 1/2 cups cream','2 lbs chicken'])
  self.assertEqual([x['section'] for x in groups],['For the sauce','For the chicken'])
 def test_import(self):
  payload={'@graph':[{'@type':'Recipe','name':'Sample','recipeYield':'4 servings','recipeIngredient':['1 1/2 cups cream','2 lbs chicken'],'recipeInstructions':[{'@type':'HowToStep','text':'Cook safely.'}]}]}
  html='<script type="application/ld+json">'+json.dumps(payload)+'</script>'
  html+='<div class="wprm-recipe-ingredient-group"><h4 class="wprm-recipe-group-name">Sauce</h4><li class="wprm-recipe-ingredient">1 1/2 cups cream</li></div>'
  old=server.get;server.get=lambda url:BeautifulSoup(html,'html.parser')
  try:r=server.import_recipe('https://example.com/recipe')
  finally:server.get=old
  self.assertEqual(r['ingredients'][0]['section'],'Sauce')
  self.assertEqual(r['ingredients'][0]['text'],'1 1/2 cups cream')
  self.assertEqual(r['steps'],['Cook safely.'])
if __name__=='__main__':unittest.main()
