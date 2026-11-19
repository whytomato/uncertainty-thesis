import sys,secrets
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from lab_support import *
with Lab('mealie',46908) as l:
 volume=l.volume('data')
 app=l.run('app','ghcr.io/mealie-recipes/mealie:v3.30.0',env={'DB_ENGINE':'sqlite','ALLOW_SIGNUP':'false','BASE_URL':l.base,'TZ':'UTC'},volumes={volume:{'bind':'/app/data','mode':'rw'}},port=9000)
 l.ready('/api/app/about',timeout=240)
 s,r=l.http('POST','/api/auth/token',data={'username':'changeme@example.com','password':'MyPassword'});assert s==200,(s,r);l.session.headers['Authorization']='Bearer '+r['access_token'];l.verified('bootstrap_login')
 queries={'recipes':'select id,slug,name,group_id,user_id from recipes order by id','plans':'select id,date,entry_type,recipe_id,user_id from group_meal_plans order by id','lists':'select id,name,user_id from shopping_lists order by id','items':'select id,shopping_list_id,note,quantity,checked from shopping_list_items order by id'}
 def snap(label):return l.snapshot(label,l.sql(volume,'mealie.db',queries))
 b=snap('recipe_before');s,r=l.http('POST','/api/recipes',{'name':'Coverage Soup'});assert s==201,(s,r);slug=r;s,recipe=l.http('GET','/api/recipes/'+slug);assert s==200;rid=recipe['id'];a=snap('recipe_after');assert len(a['recipes'])==len(b['recipes'])+1;l.verified('create_recipe','recipe_before','recipe_after')
 s,r=l.http('POST','/api/households/mealplans',{'date':'2026-11-10','entryType':'dinner','recipeId':rid});assert s==201,(s,r);a=snap('plan_after');assert len(a['plans'])==1 and a['plans'][0]['recipe_id'].replace('-','')==rid.replace('-','');l.verified('plan_recipe_for_dinner','recipe_after','plan_after')
 s,r=l.http('POST','/api/households/shopping/lists',{'name':'Research groceries'});assert s==201,(s,r);lid=r['id']
 s,r=l.http('POST','/api/households/shopping/items',{'shoppingListId':lid,'note':'Carrots','quantity':2});assert s==201,(s,r);item=r['createdItems'][0];iid=item['id'];a=snap('shopping_after');assert len(a['lists'])==1 and len(a['items'])==1 and a['items'][0]['quantity']==2;l.verified('create_grocery_list_and_item','plan_after','shopping_after')
 item['checked']=True;s,r=l.http('PUT','/api/households/shopping/items/'+iid,item);assert s==200,(s,r);a=snap('checked_after');assert a['items'][0]['checked']==1;l.verified('check_grocery_item','shopping_after','checked_after')
 s,r=l.http('POST','/api/households/mealplans',{'date':'not-a-date','entryType':'dinner','recipeId':rid});assert s==422,(s,r);assert snap('invalid_after')==a;l.verified('invalid_date_no_write','checked_after','invalid_after')
 lock=l.lock(volume,'mealie.db')
 try:
  s,r=l.http('POST','/api/recipes',{'name':'Recovery Soup'});assert s==500,(s,r);assert snap('locked_after')==a
 finally:l.unlock(lock)
 l.verified('database_lock_no_partial_recipe','invalid_after','locked_after')
 s,r=l.http('POST','/api/recipes',{'name':'Recovery Soup'});assert s==201,(s,r);a=snap('recovery_after');assert sum(x['name']=='Recovery Soup' for x in a['recipes'])==1;l.verified('database_lock_recovery','locked_after','recovery_after')
 app.restart(timeout=20);l.ready('/api/app/about',timeout=180);s,r=l.http('GET','/api/households/shopping/items/'+iid);assert s==200 and r['checked'];s,r=l.http('GET','/api/recipes/'+slug);assert s==200 and r['id']==rid;assert snap('restart_after')==a;l.verified('restart_persistence','recovery_after','restart_after')
 l.success(__file__,database='SQLite persistent /app/data/mealie.db',business='recipe/meal plan/shopping list/item completion',limits='optional AI and external recipe import not configured or verified')
