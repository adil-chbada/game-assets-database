# who made each model, where it came from, what we changed. Every fact here was read at the source on the date given.
D='2026-12-27'
RB=dict(author='Rocketbox Studios, published by Microsoft',source='Microsoft Rocketbox Avatar Library',page='https://github.com/microsoft/Microsoft-Rocketbox',licence='MIT',licence_url='https://github.com/microsoft/Microsoft-Rocketbox/blob/master/LICENSE.md',credit=True,credit_text='Microsoft Rocketbox Avatar Library, Copyright (c) 2020 Microsoft, MIT License')
KA=dict(author='Kay Lousberg',source='KayKit : Adventurers Character Pack 1.0',page='https://github.com/KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0',licence='CC0 1.0',licence_url='https://creativecommons.org/publicdomain/zero/1.0/',credit=False,credit_text='KayKit by Kay Lousberg, www.kaylousberg.com (not required)')
KS={**KA,'source':'KayKit : Skeletons Character Pack 1.0','page':'https://github.com/KayKit-Game-Assets/KayKit-Character-Pack-Skeletons-1.0'}
def Q(pack,slug,repo='opengameart-quaternius-3d-art'): return dict(author='Quaternius',source=pack,page=f'https://opengameart.org/content/{slug}',mirror=f'https://github.com/zuujis-cc0/{repo}',licence='CC0 1.0',licence_url='https://creativecommons.org/publicdomain/zero/1.0/',credit=False,credit_text='Quaternius, quaternius.com (not required)')
QC=Q('Ultimate Animated Character Pack','animated-characters-pack'); QF=Q('Farm Animals Pack','lowpoly-animated-farm-animal-pack'); QA=Q('Animated Animals Vol.2','animated-animales-low-poly')
QM=Q('Cute Animated Monsters Pack','textured-cute-monster-pack','opengameart-quaternius-3d-art-2'); QN=Q('Stylized Nature MegaKit (standard)','stylized-nature-megakit','opengameart-quaternius-3d-art-2')
def PH(slug,by): return dict(author=by+' (Poly Haven)',source='Poly Haven',page=f'https://polyhaven.com/a/{slug}',mirror='https://github.com/zuujis-cc0',licence='CC0 1.0',licence_url='https://polyhaven.com/license',credit=False,credit_text='Poly Haven (not required)')
UAL='Universal Animation Library 1 and 2, Quaternius, CC0'
RBA='Microsoft Rocketbox motion capture, MIT'
M={}
def add(id,ar,en,kind,style,era,src,file,changes,moves,verdict,theme=None,base=None): M[id]=dict(base=base,name_ar=ar,name_en=en,kind=kind,style=style,era=era,src=src,file=file,changes=changes,moves=moves,verdict=verdict)
PC=['جمعنا جوج مواد فوحدة: الجسم والراس فتصويرة وحدة','نقصنا التصاور من 2048 لـ 1024','نقصنا العظام من 80 لـ 55 بسميات Godot','زدنا 24 حركة، والسرعة ديال كل مشية مكتوبة باش الرجل ما تزلقش']
for id,ar,en,f,v in(('man_shirt','راجل بقميجة','Man in a shirt','Adults/Male_Adult_08','الوجه والحوايج زوينين من قريب، وخفيف'),('man_hoodie','شاب بجاكيطة','Man in a hooded jacket','Adults/Male_Adult_04','الشعر كثيف، زوين بزاف من قريب'),('man_qamis','راجل بالقميص التقليدي','Man in a qamis','Adults/Male_Adult_15','مادة وحدة غير، من أخف الناس'),('woman_jeans','امرأة بالجينز','Woman in jeans','Adults/Female_Adult_05','زوينة من قريب ومن بعيد'),('woman_hijab','امرأة بالحجاب','Woman in a hijab','Adults/Female_Adult_06','التوب كيتبع الحركة مزيان، بلا فيزيك'),('worker_hivis','خدام ديال البناء','Construction worker','Professions/Construction_Male_08','مادة وحدة، مناسب لبزاف ديال النسخ'),('doctor_woman','طبيبة','Doctor','Professions/Medical_Female_02','أثقل وحدة فالناس الواقعيين'),('carpenter','نجار','Carpenter','Professions/Wood_Male_01','مادة وحدة، من أخف الناس')):
    add(id,ar,en,'people','realistic','present',RB,f'Assets/Avatars/{f}/',PC if v else PC,[RBA,UAL],v)
AC=['صايبنا ليه الحركات كاملين حنا، الأصل كان واقف بلا حركة','زدنا ليه الهجوم، الضربة والموت، والرجلين كيبقاو لاصقين فالأرض','نقصنا التصاور من 2048 لـ 1024','ولات عندو خريطة ديال الضو من التصويرة ديال الحفر']
for id,ar,en,f,v in(('dog','كلب','German shepherd','Dog_GermanShepard_01','كيمشي وكيجري مزيان'),('horse','عود','Horse','Horse_Brown_01','المشية زوينة، والجري مقبول'),('deer','غزالة','Roe deer','Deer_Roe_Tabby_01','الأصل كان راسو لتحت ديما، دابا كيهزو'),('goat','معزة','White goat','Goat_White_01','خفيفة ومفصلة'),('camel','جمل','Dromedary camel','Camel_OneHump_01','كيمشي بحال الجمل بصح: جوج رجلين من نفس الجهة'),('rooster','فروج','Rooster','Bird_Rooster_Brown_01','كيحرك راسو مع المشية وكينقب')):
    add(id,ar,en,'animals','realistic','present',RB,f'Assets/Animals/{f}/',AC,['حركات ديالنا، مكتوبة بالكود (tools/rb_animal.py)'],v)
TC=['الوراق ولاو صور مجموعة على بطاقات عوض ورقة بورقة','الجذع والغصان تنقصو','زدنا ليها الريح']
add('tree_olive','شجرة زيتون قديمة','Old olive-like tree','nature','realistic','present',PH('island_tree_01','Rico Cilliers, Rob Tuytel'),'island_tree_01/1k/',TC,[],'من 1.6 مليون مثلث لأقل من 8 آلاف، وكتبان مزيانة من 3 أمتار لفوق')
add('tree_savanna','شجرة ديال السافانا','Savanna tree','nature','realistic','present',PH('tree_small_02','Rico Cilliers'),'tree_small_02/1k/',TC,[],'من 2 مليون مثلث لأقل من 7 آلاف')
add('tree_fir','شجرة ديال الصنوبر','Young fir','nature','realistic','present',PH('fir_sapling_medium','Rico Cilliers'),'fir_sapling_medium/1k/',TC,[],'خفيفة بزاف، الوراق كيبانو أكثف شوية من الأصل')
RC=['نقصنا المثلثات وخلينا نفس التصويرة']
add('boulder','صخرة','Boulder','nature','realistic','present',PH('boulder_01','Rico Cilliers'),'boulder_01/1k/',RC,[],'من 66 ألف مثلث لـ 2600')
add('rocks_moss','حجرة بالخز','Mossy rock','nature','realistic','present',PH('rock_moss_set_01','Rico Cilliers'),'rock_moss_set_01/1k/',RC,[],'خفيفة وزوينة')
add('fern','نبتة ديال الأرض','Ground plant','nature','realistic','present',PH('fern_02','Rico Cilliers'),'fern_02/1k/',['زدنا ليها الريح','نقينا الجناب ديال الوراق'],[],'مزيانة حدا الشجر')
add('shrub','شجيرة','Shrub','nature','realistic','present',PH('shrub_04','Rico Cilliers'),'shrub_04/1k/',['كبرناها 4 مرات باش تولي شجيرة','نقصنا المثلثات من 27 ألف لـ 4500','زدنا ليها الريح'],[],'ما تديرش منها بزاف، تقيلة شوية')
add('grass_tuft','ربيع','Grass tuft','nature','realistic','present',PH('grass_medium_01','Rico Cilliers'),'grass_medium_01/1k/',['صورنا الربيع على 3 بطاقات متقاطعين: 6 مثلثات','زدنا ليه الريح'],[],'خفيف بزاف، كتقدر تدير منو بالآلاف')
QP=['بدلنا اللون ديال الجلد والعينين: الأصل كحل كامل','زدنا ليه صباط، الأصل بلا رجلين','6 مواد ولاو وحدة','32 عظم ولاو 19 بسميات Godot','زدنا 20 حركة']
for id,ar,en,f in(('toon_man','ولد كرتون','Cartoon man','Casual_Male'),('toon_woman','بنت كرتون','Cartoon woman','Casual_Female'),('toon_worker','خدام كرتون','Cartoon worker','Worker_Male')): add(id,ar,en,'people','cartoon','present',QC,f'FBX/{f}.fbx',QP,[UAL,'Ultimate Animated Character Pack'],'كيتحرك مزيان، والرجلين رقاق من قريب')
KC=['حيدنا السلاحات الزايدين وخلينا غير اللي فيديه','6 د القطع ديال الجسم ولاو وحدة','41 عظم ولاو 23','خلينا 25 حركة من 76 بسميات موحدة','السلاح والقبعة والكاب قطع بوحدهم: تقدر تحيدهم','نقصنا التصويرة من 1024 لـ 512']
for id,ar,en,f in(('knight','فارس','Knight','Knight'),('mage','ساحر','Mage','Mage'),('barbarian','محارب قديم','Barbarian','Barbarian'),('ranger','رامي بالكابوش','Hooded ranger','Rogue_Hooded')): add(id,ar,en,'people','cartoon','past',KA,f'Characters/gltf/{f}.glb',KC,['KayKit, CC0'],'من أزوين الشخصيات اللي لقينا، والحركات كاملين')
for id,ar,en,f in(('skeleton_warrior','هيكل عظمي محارب','Skeleton warrior','Skeleton_Warrior'),('skeleton_mage','هيكل عظمي ساحر','Skeleton mage','Skeleton_Mage')): add(id,ar,en,'creatures','cartoon','past',KS,f'Characters/gltf/{f}.glb',KC,['KayKit, CC0'],'العينين كيضويو، زوين للعدو')
FC=['جوج ولا 3 مواد ولاو وحدة','39 عظم ولاو أقل','ردينا القياس بالمتر']
for id,ar,en,f,s in(('toon_cow','بقرة كرتون','Cartoon cow','Cow',QF),('toon_horse','عود كرتون','Cartoon horse','Horse',QF),('toon_zebra','حمار وحش كرتون','Cartoon zebra','Zebra',QF),('toon_cat','مش كرتون','Cartoon cat','Cat',QA)): add(id,ar,en,'animals','cartoon','present',s,f'FBX/{f}.fbx',FC,['من نفس الباقة، CC0'],'بسيط بزاف وخفيف بزاف')
M['toon_cat']['verdict']='ولا مش بصح: ألوان، عينين، وكيقلس ويغسل وجهو'; M['toon_cat']['moves']=['من نفس الباقة، CC0','المشية والجري والقلسة وكلشي الباقي صايبناهم حنا (tools/moves.py)']
MC=['حيدنا العظام اللي ما كيديرو والو','سميات الحركات توحدو']
for id,ar,en,f in(('monster_alien','وحش فضائي','Alien monster','Alien'),('monster_cactus','وحش الصبار','Cactus monster','Cactus'),('monster_ghost','شبح','Ghost','Ghost'),('monster_demon','وحش بالقرون','Horned monster','Demon'),('monster_panda','وحش الباندا','Panda monster','Panda'),('monster_dragon','تنين صغير','Little dragon','YellowDragon'),('monster_bee','وحش النحلة','Bee monster','Bee')): add(id,ar,en,'creatures','cartoon','present',QM,f'FBX/{f}.fbx',MC,['من نفس الباقة، CC0'],'خفيف وفيه شخصية')
NC=['نقصنا التصاور من 2048 لـ 1024 ولا أقل','زدنا ليها الريح']
for id,ar,en,f in(('toon_tree','شجرة كرتون','Cartoon tree','CommonTree_1'),('toon_tree_big','شجرة كرتون عالية','Tall cartoon tree','CommonTree_3'),('toon_pine','صنوبر كرتون','Cartoon pine','Pine_1'),('toon_twisted','شجرة حمرا ملوية','Twisted red tree','TwistedTree_1'),('toon_bush','شجيرة بالورد','Flower bush','Bush_Common_Flowers'),('toon_grass','ربيع كرتون','Cartoon grass','Grass_Common_Tall'),('toon_flowers','ورد كرتون','Cartoon flowers','Flower_3_Group'),('toon_mushroom','فكيع كرتون','Mushrooms','Mushroom_Common'),('toon_rock','حجرة كرتون','Cartoon rock','Rock_Medium_1'),('toon_fern','سرخس كرتون','Cartoon fern','Fern_1')): add(id,ar,en,'nature','cartoon','present',QN,f'glTF/{f}.gltf',NC if 'rock' not in id and 'mush' not in id else NC[:1],[],'الألوان والشكل ديالو من أحسن ما لقينا فالكرتون')

US=dict(author='Kawakib',source='صايبناه هنا بـ Blender',page='',licence='ديالنا',licence_url='',credit=False,credit_text='')
for id,ar,en,st in(('grass_blades','ربيع بالوراق','Grass, real blades','realistic'),('toon_blades','ربيع كرتون عريض','Cartoon grass, wide blades','cartoon')): add(id,ar,en,'nature',st,'present',US,'tools/blades.py',['صايبناه من الصفر: كل ورقة شكل بوحدها، بلا شفافية','الريح داخل فيه'],[],'هو اللي مغطي الأرض ديال الكوكب')

VR=dict(author='pixiv Inc., VRoid Studio sample models',source='VRoid Studio beta sample models',page='https://vroid.pixiv.help/hc/en-us/articles/4402614652569-Do-VRoid-Studio-s-sample-models-come-with-conditions-of-use-',mirror='https://github.com/madjin/vrm-samples',licence='CC0 1.0',licence_url='https://creativecommons.org/publicdomain/zero/1.0/',credit=False,credit_text='VRoid Studio sample model (not required)')
VC=['بين 14 و17 مادة ولاو جوج، وكل التصاور فتصويرة وحدة','حيدنا الجلد اللي مخبي تحت الحوايج ونقصنا الشعر','بين 91 و149 عظم ولاو 64 بسميات Godot','خلينا 6 تعابير ديال الوجه من قرابة 40','زدنا 23 حركة، ومظهر مرسوم بخط وظل واضح']
for id,ar,en,f,v in(('anime_boy','ولد أنمي بالهودي','Anime boy, white hoodie','HairSample_Male','الوجه زوين بزاف وكيرمش بعينيه'),('anime_girl_white','بنت أنمي بالكسوة البيضا','Anime girl, white dress','HairSample_Female','الكسوة ما كتطيرش مع الريح، باقية تابعة الجسم'),('anime_man_vest','راجل أنمي بالجيلي','Anime man, vest and tie','Sakurada_Fumiriya','طويل ونقي، مزيان للبطل'),('anime_girl_uniform','بنت أنمي بالجيلي','Anime girl, vest and bow','Sendagaya_Shibu','مزيانة للحوار حيت عندها تعابير الوجه'),('anime_girl_red','بنت أنمي بالشعر الحمر','Anime girl, red hair','Darkness_Shibu','الكسوة فيها تفاصيل كتار')): add(id,ar,en,'people','anime','present',VR,f'vroid/beta/{f}.vrm',VC,[UAL],v)
QX=Q('Animated Mech Pack','animated-mech-pack'); QS=Q('Sci-Fi Essentials Kit (standard)','sci-fi-essentials-kit'); QG=Q('Modular SciFi MegaKit (standard)','modular-sci-fi-megakit'); QR=Q('RPG Characters','lowpoly-rpg-characters')
XC=['نقصنا التصويرة من 2048 لـ 1024','حيدنا العظام اللي ما كيحركو والو','15 حركة بسميات موحدة','السرعة ديال المشية تقاست من الرجلين']
for id,ar,en,f,v in(('mech_tall','روبو طويل','Tall mech','George','المشية ديالو تقيلة وزوينة'),('mech_antenna','روبو بالأنتينات','Mech with antennas','Stan','مزيان للعدو الكبير'),('mech_heavy','روبو عريض','Heavy mech','Mike','الشكل ديالو مضحك وقوي'),('mech_scout','روبو كشاف','Scout mech','Leela','أخف واحد فيهم')): add(id,ar,en,'machines','cartoon','future',QX,f'FBX/{f}.fbx',XC,['من نفس الباقة، CC0'],v)
SC=['نقصنا التصاور من 2048 لـ 1024','جوج قطع ولاو وحدة','خلينا الضو ديال الماكينة']
for id,ar,en,f,v in(('drone_eye','درون بعين وحدة','One-eyed drone','Enemy_EyeDrone','طاير فالهوا، ما كيمشيش'),('drone_crab','درون بالرجلين','Legged drone','Enemy_QuadShell','المشية ديالو بأربع رجلين واعرة'),('drone_big','درون كبير','Large walker drone','Enemy_Trilobite','كبير، حسن من بعيد')): add(id,ar,en,'machines','cartoon','future',QS,f'glTF/{f}.gltf',SC,['من نفس الباقة، CC0'],v)
for id,ar,en,f,v in(('alien_cyclops','فضائي بعين وحدة','One-eyed alien','Alien_Cyclop','عندو غير حركة وحدة، الوقفة'),('alien_eyes','فضائي بستة العينين','Many-eyed alien','Alien_Oculichrysalis','طاير، وعندو غير حركة وحدة')): add(id,ar,en,'creatures','cartoon','future',QG,f'glTF/Aliens/{f}.gltf',['الألوان درناهم حنا، الأصل كيجي بلا لون','جوج مواد ولاو وحدة'],['من نفس الباقة، CC0'],v)
RC=['4 حتى 8 د القطع ولاو وحدة، والسلاح بوحدو تقدر تحيدو','44 عظم ولاو 30','نقصنا التصويرة لـ 512']
for id,ar,en,f in(('rpg_wizard','ساحر شايب','Old wizard','Wizard'),('rpg_warrior','محارب بالسيف','Swordsman','Warrior'),('rpg_rogue','متسلل بالخنجر','Hooded rogue','Rogue'),('rpg_cleric','كاهن بالعصا','Masked cleric','Cleric')): add(id,ar,en,'people','cartoon','past',QR,f'FBX/{f}.fbx',RC,['من نفس الباقة، CC0'],'الوجه بلا عينين، حسن من الفوق ولا من بعيد')
def var(id,ar,en,st,era,base,v): add(id,ar,en,'nature',st,era,M[base]['src'],M[base]['file'],['خدينا '+M[base]['name_ar']+' وبدلنا ليها الألوان لهاد الكوكب'],[],v,base=base)
var('sakura','شجرة ساكورا عالية','Tall cherry blossom','anime','present','toon_tree_big','الوردي ديالها كيعطي الجو ديال الأنمي')
var('sakura_small','شجرة ساكورا صغيرة','Small cherry blossom','anime','present','toon_tree','مزيانة على جنب الطريق')
var('anime_tree','شجرة أنمي خضرا','Green anime tree','anime','present','toon_tree','خضورية باردة، كتبان مرسومة')
var('anime_bush','شجيرة أنمي','Anime bush','anime','present','toon_bush','خفيفة'); var('anime_rock','حجرة أنمي','Anime rock','anime','present','toon_rock','بنفسجية شوية')
var('autumn_tree','شجرة الخريف','Autumn tree','cartoon','past','toon_tree','دافية'); var('autumn_big','شجرة صفرا عالية','Tall yellow tree','cartoon','past','toon_tree_big','دافية'); var('old_rock','حجرة ديال التراب','Sandstone rock','cartoon','past','toon_rock','بسيطة')
var('glow_tree','شجرة كتضوي','Glowing tree','cartoon','future','toon_twisted','كتبان بزاف بالليل'); var('glow_pine','صنوبر بنفسجي','Purple pine','cartoon','future','toon_pine','غريبة وزوينة'); var('glow_mushroom','فكيع كبير كيضوي','Giant glowing mushroom','cartoon','future','toon_mushroom','كبرناه 3 مرات'); var('glow_fern','سرخس أزرق','Blue fern','cartoon','future','toon_fern','للأرض'); var('moon_rock','حجرة ديال القمر','Moon rock','cartoon','future','toon_rock','بسيطة')
for id,ar,en,st,era in(('anime_blades','ربيع أنمي','Anime grass','anime','present'),('old_blades','ربيع يابس','Dry grass','cartoon','past'),('glow_blades','ربيع كيضوي','Glowing grass','cartoon','future')): add(id,ar,en,'nature',st,era,US,'tools/blades.py',['صايبناه من الصفر: كل ورقة شكل بوحدها، بلا شفافية','الريح داخل فيه'],[],'هو اللي مغطي الأرض ديال الكوكب')

# ---- added in the second round of work
def mv(id,moves=None,verdict=None):
    if moves: M[id]['moves']=moves
    if verdict: M[id]['verdict']=verdict
for i in('alien_cyclops','alien_eyes'): mv(i,['الوقفة من نفس الباقة، CC0','6 حركات صايبناهم حنا (tools/moves.py)'],'دابا كيتحرك وكيضرب وكيموت، مزيان لعدو طاير')
mv('rpg_wizard',verdict='دابا عندو عينين، زوين من قريب ومن بعيد'); mv('rpg_warrior',verdict='دابا عندو عينين، زوين من قريب ومن بعيد')
PX=['جمعنا المواد فوحدة ولا جوج','نقصنا التصاور من 2048 لـ 1024','نقصنا العظام من 80 لـ 55 بسميات Godot','زدنا 36 حركة: المشية، الضربة، المسدس، الهزة والدفعة']
for id,ar,en,f,v in(('soldier','عسكري','Soldier','Professions/Military_Male_02','اللباس العسكري مفصل، وكيشد المسدس مزيان'),('police_officer','بوليسي','Police officer','Professions/Police_Male_03','أثقل واحد فالناس الواقعيين، 12 ألف مثلث'),('firefighter','رجل المطافئ','Firefighter','Professions/Fire_Male_03','الكاسك واللباس مفصلين بزاف')): add(id,ar,en,'people','realistic','present',RB,f'Assets/Avatars/{f}/',PX,[RBA,UAL],v)
ZC=['خدينا إنسان عادي ورجعناه زومبي: الجلد شاحب، دم، جروح وعينين بيضين، كلشي مصبوغ بالكود','نقصناه لـ 5000 مثلث باش تقدر تدير منو بزاف','مادة وحدة وتصويرة وحدة','55 عظم بسميات Godot','10 حركات ديال الزومبي، والجري مخلط من جوج حركات']
for id,ar,en,f,v in(('zombie_man','زومبي','Zombie','Adults/Male_Adult_09','مزيان للمجموعات الكبار'),('zombie_woman','زومبية','Zombie woman','Adults/Female_Adult_08','مزيانة للمجموعات الكبار'),('zombie_office','زومبي ديال المكتب','Office zombie','Professions/Business_Male_06','الكوستيم الموسخ كيبان مزيان'),('zombie_doctor','زومبي طبيب','Doctor zombie','Professions/Medical_Male_03','زوين لسبيطار مهجور'),('zombie_qamis','زومبي بالقميص التقليدي','Zombie in a qamis','Adults/Male_Adult_15','مناسب لسوق ولا مدينة قديمة'),('zombie_runner','زومبي كيجري بالتيشورت الحمر','Zombie runner, red shirt','Adults/Male_Adult_09','اللون الحمر كيبان من بعيد: مناسب للنوع السريع'),('zombie_seller','زومبي بالكاسكيطة','Zombie with a cap','Professions/Wood_Male_01','مناسب لسوق ولا ورشة')): add(id,ar,en,'creatures','realistic','present',RB,f'Assets/Avatars/{f}/',ZC,[RBA,UAL],v)
# what changed after version 1 ; the file of version 1 stays beside the original
D2='2026-12-27'; V2={}
for i in 'man_shirt man_hoodie man_qamis woman_jeans woman_hijab worker_hivis doctor_woman carpenter'.split(): V2[i]=['زدنا 12 حركة: المسدس، الهزة، الدفعة، الخدمة على الركبة، الشعلة والطيحة من الضربة','الضربة والرمية ولاو كيدوزو بشوية، اليد ما بقاتش كتنقز']
for i in('worker_hivis','doctor_woman'): V2[i].append('الحوايج الصغار كياخدو بلاصة أقل فالتصويرة')
for i in 'anime_boy anime_girl_white anime_man_vest anime_girl_uniform anime_girl_red'.split(): V2[i]=['نقصنا المثلثات من 17 حتى 20 ألف لقرابة 13 ألف','الراس تقاد: كان ديما هابط شوية لتحت','الضربة والرمية ولاو كيدوزو بشوية','زدنا 8 حركات، منهم المسدس والدفعة']
V2['anime_man_vest'].insert(0,'الشعر من لور كان بنفسجي وكيبان بحال شي غلطة: ولا بلون الشعر')
for i in 'toon_man toon_woman toon_worker'.split(): V2[i]=['الضربة والرمية ولاو كيدوزو بشوية','زدنا 12 حركة، منهم المسدس والدفعة والمشية وهو هابط']
V2['toon_cat']=['كان كيمشي على جنبو: دابا كيشوف لقدام','النسخة 1 كانت بيضا كاملة بالغلط: ولا ليموني بخطوط وعينين خضرين ونيف','كانو عندو جوج حركات: دابا 10، المشية والجري صايبناهم من جديد باش الرجل ما تزلقش']
for i in('alien_cyclops','alien_eyes'): V2[i]=['كانت عندو حركة وحدة: زدنا 6، المشي والضربة والموت وغيرهم']
V2['alien_eyes'].append('نقصنا المثلثات من 6440 لـ 3400')
for i in('rpg_wizard','rpg_warrior'): V2[i]=['الوجه كان بلا عينين: زدناهم']
for i in 'knight mage barbarian ranger skeleton_warrior skeleton_mage'.split(): V2[i]=['الرجلين كانو كيدخلو فالأرض فالمشية والرمية: طلعناهم']
V2['monster_cactus']=['كان هابط 9 سنتيم فالأرض: طلعناه']; V2['monster_ghost']=['كان كيدخل فالأرض فالمشية: طلعناه']; V2['mech_scout']=['الرجل كانت كتدخل فالأرض فالضربة: تقادات']
for i in('drone_eye','drone_crab','drone_big'): V2[i]=['نقصنا تصاور الحفر والمعدن لـ 512: نفس الشكل والذاكرة أقل']
for i in('zombie_man','zombie_woman','zombie_office','zombie_doctor'): V2[i]=['زدنا الجرح والدم على الكتاف والظهر: هادشي اللي كيبان فالألعاب اللي الكاميرا ديالها من الفوق']

# ---- third round of work, the night of Dec 28
N3={} # id -> the day it came in
def nw(*ids):
    for i in ids: N3[i]='2026-12-28'
KC3=[x for x in PX if '36' not in x]+['زدنا 18 حركة، بلا سلاح ولا ضرب']
P3=[('woman_pink','امرأة بالقميجة الوردية','Woman in a pink shirt','شعر زعر، زوينة للشخصيات العاديين'),('woman_shirt','امرأة بالصاية','Woman in a skirt','مزيانة للمكتب والمدرسة'),('woman_boots','امرأة بالبوط','Woman in boots','لباس ديال المغامرة'),('woman_abaya','امرأة بالعباية','Woman in an abaya','التوب كيتبع الرجلين بلا فيزيك'),('woman_sport','بنت بلباس الرياضة','Woman in sports clothes','مزيانة للجري'),('woman_dress','امرأة بالكسوة القصيرة','Woman in a short dress','الشعر مكرد وكثيف'),('woman_older','امرأة بالجاكيطة','Woman in a jacket','مزيانة لشخصية كبيرة فالقصة'),
 ('man_older','راجل كبير فالسن','Older man','الشعر شايب والوجه مكمش'),('man_grey','راجل ديال الخمسين','Man in his fifties','عادي، مزيان لسكان المدينة'),('man_tracksuit','شاب بالسورفيت','Man in a tracksuit','مزيان للجري والعصابة'),('man_denim','راجل بجاكيطة الجينز','Man in a denim jacket','خفيف'),('man_hooded','راجل بالكابوش','Man with his hood up','الوجه نص مخبي، مزيان للغامضين'),('man_ghutra','راجل بالغترة','Man in a ghutra','اللباس الخليجي كامل'),('man_red','راجل بالسويتر الحمر','Man in a red hoodie','كيبان من بعيد'),('man_sweater','راجل بالتريكو','Man in a sweater','مزيان لأستاذ ولا جار'),
 ('boy','ولد صغير','Boy','حركات بلا سلاح ولا ضرب'),('boy_orange','ولد بالتيشورت الليموني','Boy in an orange shirt','حركات بلا سلاح ولا ضرب'),('girl_hijab','بنت صغيرة بالحجاب','Girl in a hijab','حركات بلا سلاح ولا ضرب'),('girl_blonde','بنت صغيرة','Girl','حركات بلا سلاح ولا ضرب'),
 ('business_man','راجل بالكوستيم','Man in a suit','مزيان للمدير والحارس'),('business_woman','امرأة بالطايور','Woman in a suit','مزيانة للمكتب'),('cook','طباخة','Cook','مزيانة للمطعم'),('mechanic','خدام بالسالوبيط','Worker in overalls','مزيان للكاراج والمعمل'),('lumberjack','راجل بالقميجة الحمرا','Man in a red plaid shirt','مزيان للغابة'),('gardener','جردي','Gardener','بالبوط الصفر'),('paramedic','مسعفة','Paramedic','كتبان من بعيد بالزرق والضواية'),('surgeon','جراح','Surgeon','بالماسك'),('nurse','ممرضة','Nurse','مزيانة للسبيطار'),('pilot','ربان ديال الطيارة','Pilot','لباس كامل'),('special_police','بوليس خاص بالكاسك','Special police','مغطي كامل، مزيان للعدو والمجموعات'),('guard','حارس','Security guard','مزيان للباب والمحطة'),('footballer','لاعب ديال الكرة','Footballer','مزيان لألعاب الرياضة')]
SRC3={l.split()[0]:l.split()[1] for l in open('/home/user/tools/batch3_people.txt') if l.strip()}
for id,ar,en,v in P3: add(id,ar,en,'people','realistic','present',RB,f'Assets/Avatars/{SRC3[id]}/',KC3 if SRC3[id].startswith('Children') else PX,[RBA,UAL],v)
nw(*[p[0] for p in P3])
for id,ar,en,f,v in(('hen','دجاجة','Hen','Bird_Chicken_Brown_01','كتنقب وكتمشي'),('duck','بركة','Duck','Bird_Duck_Male_01','كتمشي وكتنقب، ما كتعومش'),('goose','وزة','Goose','Bird_Goose_White_01','خفيفة بزاف'),('sparrow','برطال','Sparrow','Bird_Sparrow_01','على الأرض غير'),('bull','تور','Bull','Bull_Brown_01','ثقيل ومفصل'),('camel_two','جمل بجوج سنامات','Two-humped camel','Camel_TwoHump_01','كيمشي بحال الجمل بصح'),('cow','بقرة','Cow','Cow_Brown_01','مزيانة للفيرمة'),('dog_beagle','كلب صغير','Beagle','Dog_Beagle_01','مزيان للدار'),('donkey','حمار','Donkey','Donkey_Grey_01','مزيان للسوق والبادية'),('pig','حلوف','Pig','Pig_Pink_01','مزيان للفيرمة'),('sheep','حولي','Sheep','Sheep_White_01','الصوف كيبان مزيان من قريب')):
    add(id,ar,en,'animals','realistic','present',RB,f'Assets/Animals/{f}/',AC,['حركات ديالنا، مكتوبة بالكود (tools/rb_animal.py)'],v); nw(id)

for id,ar,en,b,ch,v in(('wolf','ذيب','Wolf','dog','الجلد ولا رمادي، العنق غلاظ، وكبرناه شوية','عدو مزيان للغابة والثلج'),('boar','حلوف الغابة','Wild boar','pig','الجلد ولا كحل بالشعر الخشين، زدنا ليه النياب والظهر عالي','كيهاجم براسو'),('zebra','زيبرا','Zebra','donkey','صبغنا الخطوط على الجسم براسو، ماشي تصويرة','الخطوط كيدورو على العنق والرجلين'),('crow','غراب','Crow','sparrow','كبرناه وولا كحل كيلمع','مزيان لألعاب الخوف'),('horse_white','عود بيض','White horse','horse','الجلد ولا بيض والرجلين رماديين','نفس الحركات ديال العود')):
    add(id,ar,en,'animals','realistic','present',RB,M[b]['file'],['خدينا '+M[b]['name_ar']+' من المكتبة',ch,*AC[:2]],['حركات ديالنا، مكتوبة بالكود (tools/rb_animal.py, tools/beast_moves.py)'],v,base=b); nw(id)

# ---- monsters out of our own zombies (tools/monsters.py)
for id,ar,en,b,ch,v in(('stalker','مطارد طويل','Tall stalker','zombie_man','طول ليه اليدين والعنق والرجلين، رققناه، والجلد ولا شاحب بالعروق','كيبان مزيان فالضباب وفالضلمة'),('brute','وحش ضخم','Brute','zombie_office','كبرنا ليه الكتاف، الصدر واليدين، والجلد مبقع','خليه للحراس ولا آخر المرحلة'),('burnt','زومبي محروق','Burnt zombie','zombie_doctor','الجلد والحوايج تحرقو، والشقوق كيضويو','كيبان من بعيد فالليل، بلا ضو زايد'),('demon','عفريت','Demon','zombie_runner','القرون، الجلد حمر، اليدين كبار بالمخالب','مزيان لألعاب الخيال والرعب')):
    add(id,ar,en,'creatures','realistic','present',RB,M[b]['file'],['خدينا '+M[b]['name_ar']+' من المكتبة',ch,'العظام تبدلو فالطول والعرض، والحركات تحسبو من جديد باش الرجلين يبقاو على الأرض'],[RBA,UAL],v,base=b); nw(id)

# ---- cars, from numbers (tools/cars.py): no brand, no copy of a real one
for id,ar,en,v in(('car_hatch','طاكسي صغير','Small taxi','بحال الطاكسيات الصغار ديال المدن'),('car_sedan','طوموبيل قديمة','Old saloon car','مزيانة للزنقة والمطاردات'),('car_4x4','كاط كاط','Off-road car','للصحرا والغابة، بالرف والرويضة لور'),('car_pickup','بيكوب','Pickup truck','الكاشة الخاوية كيتحطو فيها الحوايج'),('car_van','فورگون','Van','ديال السلعة ولا الإسعاف'),('car_bus','طوبيس','City bus','طوله 10 متر ونص')):
    add(id,ar,en,'vehicles','realistic','present',US,'tools/cars.py',['صاوبناها من الصفر بالأرقام، بلا ماركة','الرويضات بوحدهم: كيدورو وكيتلواو','الصباغة كتاخد أي لون، والغبرة كتقدر تنقص ولا تزاد'],[],v); M[id]['group']='vehicles'; nw(id)
for id,ar,en in(('car_hatch','طاكسي صغير خردة','Wrecked small taxi'),('car_sedan','طوموبيل خردة','Wrecked saloon car'),('car_pickup','بيكوب خردة','Wrecked pickup'),('car_van','فورگون خردة','Wrecked van'),('car_bus','طوبيس خردة','Wrecked bus')):
    add(id+'_wreck',ar,en,'vehicles','realistic','present',US,'tools/cars.py',['خدينا '+M[id]['name_ar']+' من المكتبة','الصدا فين كيكون بصح: التحت، فوق الرويضات والسقف','رويضات مفشوشين وضو مهرس'],[],'لألعاب الزومبي ونهاية العالم',base=id); M[id+'_wreck']['group']='vehicles'; nw(id+'_wreck')

# ---- things for maps: props, buildings
import json as _j, os as _o
_I=_j.load(open('/home/user/tools/ph_info.json')); _P=_j.load(open('/home/user/tools/props3.json'))
def _n(x): return f'{x:,}'
for l in open('/home/user/tools/props3.txt'):
    if l[0]=='#' or not l.strip(): continue
    id,src,ar,en,g,era,rx=l.rstrip('\n').split('|',6); sp=f'/home/user/out/{id}/stats.json'
    if not _o.path.exists(sp): continue
    s=_j.load(open(sp)); a,b=s['v0']['tris'],s['v1']['tris']; ch=[]
    if b<a*.95: ch.append(f'نقصنا المثلثات من {_n(a)} لـ {_n(b)}، والضو باقي ديال الأصل')
    ch.append(f'التصاور ولاو {_P[id]["texsize"]} على حساب القد ديالو'); 
    if _P[id].get('asm'): ch.insert(0,'كان مفرق قطع قطع: ركبناه')
    elif rx: ch.insert(0,'خدينا هاد القطعة بوحدها من المجموعة')
    ch.append('زدنا ليه الجسم اللي كيحبس اللاعب')
    q=dict(PH(src,_I[src]['by'])); q['mirror']='https://github.com/zuujis-cc0/'+_I[src]['repo']
    add(id,ar,en,'vehicles' if g=='vehicles' or id=='car_covered' else 'props','realistic',era,q,f'{src}/1k/',ch,[],'واجد للماب' if b>400 else 'خفيف بزاف'); M[id]['group']=g; nw(id)
_B=_j.load(open('/home/user/tools/buildings.json'))
for id,ar,en,era,v in(('apart_white','عمارة بيضا','White apartment building','present','4 د الطوابق، مزيانة لشارع ديال كازا'),('apart_ochre','عمارة صفرا','Ochre apartment building','present','3 د الطوابق'),('apart_rose','عمارة وردية كبيرة','Large rose apartment building','present','5 د الطوابق، أكبر وحدة'),('apart_blue','دار زرقا ضيقة','Narrow blue house','present','3 د الطوابق، كتجي بين جوج عمارات'),('apart_brick','عمارة بالتراب الحمر','Terracotta apartment building','present','4 د الطوابق'),('factory_hall','معمل كبير','Factory hall','present','شراجم عالين، جوج بيبان كبار'),('factory_office','بيروات ديال المعمل','Factory offices','present','3 د الطوابق'),('warehouse','مخزن','Warehouse','present','بابين كبار ديال الكاميوات'),('fort_tower','برج ديال القلعة','Fort tower','past','عالي بـ 13 متر'),('fort_wall','سور ديال القلعة','Fort wall','past','كيتلصق مع الباقي'),('fort_wall_broken','سور ديال القلعة بالشراجم','Fort wall with openings','past','كيتلصق مع الباقي'),('fort_wall_thin','سور رقيق','Thin fort wall','past','كيتلصق مع الباقي'),('fort_gate','باب ديال السور','Fort gate','past','كيدوز منو اللاعب'),('fort_stairs','دروج ديال السور','Fort stairs','past','كيطلعو للسور'),('fort_corner','ركن ديال السور','Fort corner','past','كيتلصق مع الباقي'),('fort_walkway','ممر بالأقواس','Fort walkway with arches','past','الأقواس كيبانو مزيان')):
    sp=f'/home/user/out/{id}/stats.json'
    if not _o.path.exists(sp): continue
    s=_j.load(open(sp)); src={'apart':'modular_urban_apartments_facade','factory':'modular_factory_facade','fort':'modular_fort_01'}[_B[id]['kit']]; q=dict(PH(src,_I[src]['by'])); q['mirror']='https://github.com/zuujis-cc0/'+_I[src]['repo']
    ch=['ركبناه حنا من القطع ديال المجموعة: الحيوط، البيبان، الشراجم والحواشي',f'القطع كانو {_n(s["had"])} مثلث، ولاو {_n(s["v1"]["tris"])}','التصاور مشتركين بين كاع البنايات، ما كيتعاودوش فالذاكرة','زدنا ليه الجسم اللي كيحبس اللاعب']
    if _B[id]['kit']=='fort': ch[0]='قطعة وحدة من المجموعة، بوحدها'; ch[1:2]=[]
    add(id,ar,en,'buildings','realistic',era,q,f'{src}/1k/',ch,[],v); M[id].update(origin='assembled',materials=s['materials'],group='fort' if _B[id]['kit']=='fort' else 'city'); nw(id)

# ---- rocks, plants and trees for nature maps
_N=_j.load(open('/home/user/tools/nature3.json')); _T=dict(tree_jacaranda='jacaranda_tree',tree_wind='island_tree_02',tree_low='island_tree_03',tree_fir_tall='fir_tree_01')
for l in open('/home/user/tools/nature3.txt'):
    id,ar,en,v=l.rstrip('\n').split('|'); sp=f'/home/user/out/{id}/stats.json'
    if not _o.path.exists(sp): continue
    s=_j.load(open(sp)); a,b=s['v0']['tris'],s['v1']['tris']; src=_T.get(id) or _N[id]['file'].split('/')[5]; ch=[]
    if id in _T: ch=[TC[0],f'من {_n(a)} مثلث لـ {_n(b)}',TC[2]]
    else:
        if b<a*.95: ch.append(f'نقصنا المثلثات من {_n(a)} لـ {_n(b)}'+('، والضو باقي ديال الأصل' if _N[id].get('keepn') else ''))
        if _N[id].get('black'): ch.append('الوراق كان عندهم إطار كحل: قطعناه')
        if _N[id].get('scale'): ch.append(f'بدلنا القد ديالو {_N[id]["scale"]} مرة')
        if _N[id].get('wind'): ch.append('زدنا ليه الريح')
        if _N[id].get('keepn'): ch.append('زدنا ليه الجسم اللي كيحبس اللاعب')
    q=dict(PH(src,_I[src]['by'])); q['mirror']='https://github.com/zuujis-cc0/'+_I[src]['repo']
    add(id,ar,en,'nature','realistic','present',q,f'{src}/1k/',ch,[],v); M[id]['group']='rocks' if not _N.get(id,{}).get('wind') and id not in _T else 'plants'; nw(id)

# ---------- cartoon people, animals and monsters, night of Dec 28
for l in open('/home/user/tools/toon_people.txt'):
    id,ar,en,era,g,f=l.rstrip('\n').split('|'); z='zombie' in id
    add(id,ar,en,'creatures' if z else 'people','cartoon',era,QC,f'FBX/{f}.fbx',(['زدنا ليه صباط، الأصل بلا رجلين'] if z or 'goblin' in id else QP[:2])+['المواد كاملين ولاو وحدة',QP[3],QP[4] if not z else 'زدنا ليه حركات ديال الزومبي'],[UAL,'Ultimate Animated Character Pack'],{'martial':'مزيان لألعاب القتال','pirates':'كيجي مع خليج القراصنة وطقم القراصنة','west':'مزيان لألعاب الغرب الأمريكي','fantasy':'مزيان لألعاب المغامرة والسيوف','undead':'مزيان للمجموعات الكبار، خفيف'}.get(g,'خفيف ومزيان باش تعمر المدينة')); M[id]['group']=g; nw(id)
QS=Q('Animated Fish Pack','animated-fish'); QO=Q('Animated Monster Pack','lowpoly-animated-monsters'); QR=Q('Animated Robot','animated-lowpoly-robot'); PL='المواد كاملين ولاو وحدة'; SZ='ردينا القياس بالمتر'; EY_='زدنا ليه العينين: الأصل بلا بيهم'
OA=['من نفس الباقة، CC0','المشية والجري والقلسة وكلشي الباقي صايبناهم حنا (tools/moves.py)']; CW=['من نفس الباقة، CC0','المشية والجري والموت مأخودين من البقرة ديال نفس الباقة وتقادو على القد ديالو']; OWNC=['من نفس الباقة، CC0']
for id,ar,en,k,era,s,f,ch,mo,v,g,fl in(
 ('toon_dog','كلب كرتون','Cartoon dog','animals','present',QA,'FBX/Dog.fbx',['لوناه من جديد، الأصل بلون واحد',EY_,SZ],OA,'كيمشي وكيجري وكيقلس','land',0),
 ('toon_wolf','ديب كرتون','Cartoon wolf','animals','any',QA,'FBX/Wolf.fbx',['لوناه من جديد، الأصل بلون واحد',EY_,SZ],OA,'مزيان للعدو فالغابة والثلج','land',0),
 ('toon_fox','ثعلب كرتون','Cartoon fox','animals','any',QA,'FBX/Wolf.fbx',['خدينا الديب، صغرناه ولوناه ثعلب',EY_],OA,'هو الديب بلون وقد آخرين','land',0),
 ('toon_eagle','نسر','Eagle','animals','any',QA,'FBX/Eagle.fbx',['من 24,800 مثلث لـ 3,600','لوناه: الأصل أبيض كامل'],OWNC,'كيطير غير، ما كيمشيش','air',2.0),
 ('toon_pug','كلب صغير بگ','Pug','animals','present',QF,'FBX/Pug.fbx',[PL,EY_,SZ],CW,'عندو المشي والجري دابا','land',0),
 ('toon_pig','حلوف كرتون','Cartoon pig','animals','present',QF,'FBX/Pig.fbx',[PL,EY_,SZ],CW,'مزيان للضيعة','land',0),
 ('toon_sheep','حولي كرتون','Cartoon sheep','animals','present',QF,'FBX/Sheep.fbx',[PL,EY_,SZ],CW,'مزيان للضيعة','land',0),
 ('toon_llama','لاما','Llama','animals','present',QF,'FBX/Llama.fbx',[PL,EY_,SZ],CW,'مزيانة للضيعة','land',0),
 ('dolphin','دلفين','Dolphin','animals','any',QS,'FBX/Dolphin.fbx',[PL,EY_,SZ],OWNC,'كيعوم غير','water',1.2),
 ('shark','قرش','Shark','animals','any',QS,'FBX/Shark.fbx',[PL,EY_,SZ],OWNC,'كيعوم غير، ما عندوش عضة','water',1.6),
 ('whale','حوت كبير','Whale','animals','any',QS,'FBX/Whale.fbx',[PL,EY_,SZ],OWNC,'طولو 13 متر','water',4.0),
 ('manta_ray','راية ديال البحر','Manta ray','animals','any',QS,'FBX/Manta ray.fbx',[PL,EY_,SZ],OWNC,'كتعوم بجناحها','water',1.2),
 ('fish_grey','حوتة','Fish','animals','any',QS,'FBX/Fish1.fbx',[PL,EY_,SZ],OWNC,'خفيفة، دير منها بزاف','water',1.0),
 ('fish_tall','حوتة زرقا','Blue tropical fish','animals','any',QS,'FBX/Fish2.fbx',[PL,EY_,SZ],OWNC,'مزيانة للبحر السخون','water',1.1),
 ('fish_striped','حوتة ليمونية بخطوط','Striped orange fish','animals','any',QS,'FBX/Fish3.fbx',[PL,EY_,SZ],OWNC,'مزيانة للبحر السخون','water',1.0),
 ('piranha','بيرانا','Piranha','animals','any',QA,'FBX/Piranha.fbx',['لوناها: الأصل أبيض كامل',PL,SZ],OWNC,'كتعوم وكتعض','water',1.1),
 ('bat','خفاش','Bat','creatures','any',QO,'FBX/Bat.fbx',[PL,'العينين تلصقو مع الراس',SZ],OWNC,'عدو طاير، ضربتين والموت','air',.7),
 ('dragon_small','تنين حمر','Red dragon','creatures','past',QO,'FBX/Dragon.fbx',[PL,'العينين تلصقو مع الراس',SZ],OWNC,'عدو طاير، ضربتين والموت','air',.5),
 ('slime','وحش العجينة','Slime','creatures','any',QO,'FBX/Slime.fbx',[PL,SZ],OWNC,'أسهل عدو كيبدا بيه اللاعب','land',0),
 ('robot_friend','روبو صاحبك','Friendly robot','machines','future',QR,'FBX/Robot.fbx',['14 قطعة ولاو وحدة',PL,SZ],OWNC,'14 حركة، مزيان لصاحب اللاعب','land',0)):
    add(id,ar,en,k,'cartoon',era,s,f,ch,mo,v); M[id]['group']=g; nw(id)
    if fl: M[id]['floats']=fl

# ---------- Kenney's little people and animals: all from three packs that share their movement
def KN(p,s): return dict(author='Kenney',source=p,page=f'https://opengameart.org/content/{s}',mirror='https://github.com/zuujis-cc0/opengameart-kenney-3d-art',licence='CC0 1.0',licence_url='https://creativecommons.org/publicdomain/zero/1.0/',credit=False,credit_text='Kenney (kenney.nl) (not required)')
KS_={'cube':KN('Cube Pets','cube-pets'),'mini':KN('Mini Characters','mini-characters'),'block':KN('Blocky Characters','blocky-characters')}
for l in open('/home/user/tools/kenney_people.txt'):
    id,f,h,ar,en,era,g=l.rstrip('\n').split('|')
    k='animals' if g=='cube' else 'creatures' if id in('mini_zombie','block_l','block_o','mini_alien') else 'machines' if id in('mini_robot','block_g','block_h') else 'people'
    ch=['ردينا القياس بالمتر','القطع اللي كانو مفرقين تجمعو فجسم واحد: طلب رسم واحد فبلاصة %d'%{'cube':6,'mini':2,'block':6}[g]]
    mo=['المشية والجري من نفس الباقة، CC0','الوقفة، القفزة، الماكلة، الضربة والموت صايبناهم حنا (tools/moves.py)'] if g=='cube' else ['من نفس الباقة، CC0']
    add(id,ar,en,k,'cartoon',era,KS_[g],f'GLB format/{f}.glb',ch,mo,{'cube':'خفيف بزاف، مزيان لألعاب التلفون','mini':'خفيف، 22 حركة، مزيان للألعاب من الفوق وللتلفون','block':'خفيف بزاف، 20 حركة، دير منهم بزاف'}[g]); M[id]['group']=g; nw(id)
for id,ar,en,b,v in(('slime_king','ملك العجينة','Slime king','slime','زدنا ليه تاج، كبرناه 3 مرات وبدلنا اللون'),('dragon_boss','التنين الكبير','Great dragon','dragon_small','كبرناه 3 مرات وبدلنا الألوان ديالو كاملين')):
    add(id,ar,en,'creatures','cartoon','past',M[b]['src'],M[b]['file'],['خدينا '+M[b]['name_ar']+' من المكتبة',v],OWNC,'عدو كبير لآخر المرحلة',base=b); M[id]['group']='boss'; nw(id)
M['dragon_boss']['floats']=.3

for id,b,ar,en in(('hands_hoodie','man_hoodie','يدين بالهودي','Hands, hoodie'),('hands_soldier','soldier','يدين ديال العسكري','Hands, soldier'),('hands_woman','woman_jeans','يدين ديال بنت','Hands, woman')):
    add(id,ar,en,'people','realistic','present',M[b]['src'],M[b]['file'],['قطعنا اليدين من '+M[b]['name_ar'],'الصفر ولا بين العينين: لصقهم مع الكاميرا وصافي','بقاو 11 حركة: المسدس، الضربة، الرمية وغيرهم'],['نفس الحركات ديال الشخصية'],'لألعاب إطلاق النار من عين اللاعب',base=b); M[id]['group']='hands'; M[id]['floats']=1.5; nw(id)

# ---- more anime people: four samples of the same CC0 set, three in other clothes and hair (tools/anime_var.py)
for id,ar,en,f,v in(('anime_girl_black','بنت أنمي بالشعر الكحل','Anime girl, long black hair','Sendagaya_Shino','الشعر الطويل زوين من ورا'),('anime_girl_star','مغنية أنمي','Anime singer','Victoria_Rubin','للشخصيات المميزة: الحوايج كلهم تفاصيل'),('anime_cyber','بنت أنمي ديال المستقبل','Anime girl from the future','Vita','عينين بجوج ألوان، مزيانة لألعاب المستقبل'),('anime_girl_green','بنت أنمي بالكسوة الخضرا','Anime girl, green dress','Vivi','مزيانة لحانوت ولا قرية')):
    add(id,ar,en,'people','anime','present',VR,f'vroid/beta/{f}.vrm',VC,[UAL],v); nw(id)
for id,ar,en,b,v in(('anime_boy_dark','ولد أنمي بالشعر البيض','Anime boy, white hair','anime_boy','بطل ولا منافس'),('anime_boy_green','ولد أنمي بالهودي الخضر','Anime boy, green hoodie','anime_boy','صاحب البطل'),('anime_man_dark','راجل أنمي بالشعر الكحل','Anime man, dark hair','anime_man_vest','أستاذ، نادل ولا عدو')):
    add(id,ar,en,'people','anime','present',VR,M[b]['file'],['خدينا '+M[b]['name_ar']+' من المكتبة','بدلنا الحوايج، الشعر، العينين والبشرة: التجاعيد ديال الثوب بقاو كيما هما'],[UAL],v,base=b); nw(id)

# cartoon animals that could only walk now fight too (tools/toon_fight.py)
for i in 'toon_wolf toon_dog toon_cat toon_fox toon_cow toon_pig toon_horse toon_llama toon_sheep toon_zebra toon_pug toon_eagle shark dolphin whale manta_ray fish_grey fish_striped'.split():
    if i in M: M[i]['moves']=list(M[i].get('moves') or [])+['الهجمة، الضربة والموت صايبناهم حنا (tools/toon_fight.py)']
M['toon_eagle']['changes']=list(M['toon_eagle'].get('changes') or [])+['كان كيشوف لور: ولا كيطير لقدام']

