"""Select one recipe or a compact index. Does not generate an image or choose for the user."""
from pathlib import Path
import json
CATALOG=Path(__file__).resolve().parent.parent/'references'/'recipes.json'

def select_recipe(identifier,catalog_path=CATALOG):
    if type(identifier) is not int or not 1<=identifier<=50:raise ValueError('RECIPE_ID_1_TO_50_REQUIRED')
    data=json.loads(Path(catalog_path).read_text(encoding='utf-8'))
    matches=[r for r in data['recipes'] if r.get('id')==identifier]
    if len(matches)!=1:raise ValueError('RECIPE_ID_MISSING_OR_DUPLICATED')
    return {'global_rule':data['global_rule'],'source_status':'COMMUNITY_ADAPTATION','recipe':matches[0]}

def recipe_index(family=None,catalog_path=CATALOG):
    data=json.loads(Path(catalog_path).read_text(encoding='utf-8'))
    if family is not None and family not in {r['family'] for r in data['recipes']}:raise ValueError('UNKNOWN_RECIPE_FAMILY')
    return [{'id':r['id'],'title':r['source_title'],'family':r['family']} for r in data['recipes'] if family is None or r['family']==family]

def main():
    import argparse
    p=argparse.ArgumentParser(description=__doc__);g=p.add_mutually_exclusive_group(required=True);g.add_argument('--id',type=int);g.add_argument('--list',action='store_true');g.add_argument('--family')
    a=p.parse_args()
    try:r=select_recipe(a.id) if a.id is not None else recipe_index(a.family)
    except (ValueError,OSError,KeyError) as e:p.exit(2,f'Input error: {e}\n')
    print(json.dumps(r,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
