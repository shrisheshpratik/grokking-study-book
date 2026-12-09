import json, os

raw = json.load(open(r'C:\Shri\Temp\grokking-study\raw\eval\21-0.json'))
verdicts = [
 "core","extended","core","extended","core","extended","extended","core","extended","extended",
 "extended","extended","extended","extended","core","core","core","core","extended","extended",
 "core","extended","extended","extended","extended","extended","extended","extended","extended","extended",
 "extended","core","extended",
]
patterns = [
 "G2",None,"G2",None,"G2",None,None,"G4",None,None,
 None,None,None,None,"G6","G2","G2","G2",None,None,
 "G2",None,None,None,None,None,None,None,None,None,
 None,"G2",None,
]
reasons = [
 "canonical level-order BFS grouping",
 "alternating-output variant of level order",
 "classic O(1)-space level linking",
 "harder tie-break variant of vertical order",
 "classic mirror-symmetry check",
 "no tagged pattern in chapter",
 "cross-level variant of next pointers",
 "classic BST two-sum via inorder",
 "no tagged pattern in chapter",
 "paid LCA-distance variant",
 "no tagged pattern in chapter",
 "per-level average aggregate variant",
 "no tagged pattern in chapter",
 "paid multi-source BFS variant",
 "classic column-grouping BFS order",
 "canonical BFS shortest depth to leaf",
 "classic heap-index width",
 "classic same-level different-parent check",
 "imperfect-tree variant of next pointers",
 "level-max variant of level order",
 "classic tree-as-graph BFS from target",
 "near-duplicate tree-as-graph BFS",
 "paid nearest-leaf graph variant",
 "cousin-sum variant of level aggregates",
 "last-level sum variant",
 "paid level-sum variant",
 "level-sum extremum variant",
 "kth-level-sum variant",
 "paid niche zigzag-sum variant",
 "bottom-left variant of level order",
 "paid niche level median",
 "classic BFS null-gap completeness",
 "level-parity variant",
]
assert len(verdicts)==len(raw)==len(patterns)==len(reasons), (len(verdicts),len(raw),len(patterns),len(reasons))
out=[]
for x,v,p,r in zip(raw,verdicts,patterns,reasons):
    out.append({"title":x["title"],"verdict":v,"pattern":p,"reason":r})
os.makedirs(r'C:\Shri\Temp\grokking-study\content\evals', exist_ok=True)
path=r'C:\Shri\Temp\grokking-study\content\evals\21-0.json'
json.dump(out, open(path,'w'), indent=2)
json.load(open(path))
cores=sum(1 for o in out if o['verdict']=='core')
ext=sum(1 for o in out if o['verdict']=='extended')
print('core',cores,'extended',ext)
PY