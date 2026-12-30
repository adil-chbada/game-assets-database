import json
P='/home/user/dl/ph/'; N='/home/user/dl/src/q2/stylized-nature-megakit/**/glTF/'; C={}
def ph(n,**k): return dict(file=f'{P}{n}/1k/{n}_1k.gltf',**k)
C['boulder']=ph('boulder_01',tris=2600); C['rocks_moss']=ph('rock_moss_set_01',mesh=['rock_moss_set_01_rock05'],tris=1500)
C['fern']=ph('fern_02',mesh=['fern_02_b'],wind=.35,texsize=1024); C['grass_tuft']=ph('grass_medium_01',mesh=['grass_medium_01_tall_a_LOD0','grass_medium_01_tall_b_LOD0'],wind=.6,bend=1.3,texsize=512)
C['shrub']=ph('shrub_04',wind=.4,tris=4500,scale=4.0,texsize=512)
def q(n,**k): return dict(file=f'{N}{n}.gltf',centre=k.pop('centre',False),**k)
C['toon_tree']=q('CommonTree_1',wind=1,texsize=1024); C['toon_tree_big']=q('CommonTree_3',scale=.8,wind=1,texsize=1024); C['toon_pine']=q('Pine_1',wind=.8,texsize=1024); C['toon_twisted']=q('TwistedTree_1',scale=.55,wind=.8,texsize=1024)
C['toon_bush']=q('Bush_Common_Flowers',wind=.4,texsize=512,crown=.3); C['toon_grass']=q('Grass_Common_Tall',scale=.34,wind=.6,bend=1.3,texsize=256,crown=.1); C['toon_flowers']=q('Flower_3_Group',scale=.33,wind=.5,texsize=512); C['toon_mushroom']=q('Mushroom_Common',texsize=512); C['toon_rock']=q('Rock_Medium_1',scale=.8,texsize=512); C['toon_fern']=q('Fern_1',scale=.8,wind=.4,texsize=512)
json.dump(C,open('/home/user/tools/static.json','w'),indent=1); print('\n'.join(C))
