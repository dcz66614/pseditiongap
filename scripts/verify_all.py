import json,os,sys
ROOT=os.path.join(os.path.dirname(__file__),'..')
s=json.load(open(os.path.join(ROOT,'summary.json')))
assert abs(s['main']['headline_weighted']-0.7028272051975941)<1e-9
assert s['main']['headline_k']==838 and s['main']['eligible']==1192
assert s['pilot']['pilot_pass']
assert s['audit']['agree']==80
for f in ['README.md','RESULTS_SUMMARY.md','SPEC_FREEZE.md','paper/paper.pdf','figures/fig1.png']:
 assert os.path.exists(os.path.join(ROOT,f)),f
print('ALL PASS')
