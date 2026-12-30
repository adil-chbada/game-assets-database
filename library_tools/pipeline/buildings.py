import json
wl,ws,wd='window_centered_large_0','window_centered_small_0','window_centered_double_0'
def ap(paint,w,d,f,seed,gr,up,**k): return dict(kit='apart',paint='kit_apart_plaster'+paint,wide=w,deep=d,floors=f,seed=seed,front=[gr]+up,back=[['plain',ws+'1'],['plain',ws+'2'],[ws+'3','plain']],left=[['plain'],['plain',ws+'2','plain']],right=[['plain'],['plain',ws+'2','plain']],lines=[1],tris=k.get('tris',14000))
B={}
B['apart_white']=ap('_white',5,4,4,1,['door_centered_small_01',wl+'1','door_centered_large_01',wl+'1',ws+'1'],[[wl+'2',wd+'2',wl+'2'],[wd+'2',wl+'2',wd+'2'],[ws+'3',wd+'3',ws+'3']])
B['apart_ochre']=ap('_ochre',3,4,3,2,[wl+'1','door_centered_small_01',wl+'1'],[[wd+'2',ws+'2',wd+'2'],[wd+'3',ws+'3',wd+'3']],tris=9000)
B['apart_rose']=ap('_rose',6,4,5,3,['door_centered_large_01',wl+'1',wd+'1'],[[wl+'2',ws+'2'],[wd+'2',wl+'2',ws+'2'],[wl+'2',ws+'2'],[wd+'3',wl+'3']],tris=20000)
B['apart_blue']=ap('_blue',2,4,3,4,['door_centered_small_01',wl+'1'],[[wl+'2'],[wl+'3']],tris=6500)
B['apart_brick']=ap('',4,4,4,5,[wd+'1','door_centered_large_01',wd+'1',ws+'1'],[[wd+'2'],[wl+'2',ws+'2'],[wd+'3']],tris=13000)
tl,ts='window_tall_large_0','window_tall_small_0'
B['factory_hall']=dict(kit='factory',wide=8,deep=5,floors=2,front=[['door_garage_centered_01','x',tl+'1','door_centered_small_01',tl+'1','door_garage_centered_01','x','plain'],[tl+'3']],back=[[tl+'1','plain'],[tl+'3','plain']],left=[[tl+'1'],[tl+'3']],right=[[tl+'1'],[tl+'3']],lines=[],tris=16000)
B['factory_office']=dict(kit='factory',wide=4,deep=3,floors=3,front=[['door_recessed_large_01',wl+'1','window_centered_medium_01',wl+'1'],[wl+'1','window_centered_medium_01'],[wl+'3','window_centered_medium_03']],back=[[ws+'1','plain'],[ws+'2'],[ws+'3']],left=[['plain'],[wd+'2'],[wd+'3']],right=[['plain'],[wd+'2'],[wd+'3']],lines=[1],tris=12000)
B['warehouse']=dict(kit='factory',wide=6,deep=5,floors=1,front=[['door_garage_double_01','x','x','door_centered_small_01','window_centered_medium_01','plain']],back=[['plain',ws+'2']],left=[['plain',ws+'2']],right=[['plain',ws+'2']],lines=[],tris=7000)
for i,p in(('fort_tower','tower_round'),('fort_wall','wall_thick_straight_01'),('fort_wall_broken','wall_thick_straight_02'),('fort_wall_thin','wall_thin_straight_01'),('fort_gate','wall_thin_gate_01'),('fort_stairs','wall_stairs_straight_01'),('fort_corner','wall_thick_corner_01'),('fort_walkway','wall_walkway_straight_01')): B[i]=dict(kit='fort',piece=p,tris=4800)
json.dump(B,open('/home/user/tools/buildings.json','w'),indent=0); print(' '.join(B))
