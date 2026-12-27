"""Editable relative-unit concept layouts; NOT measured production geometry.
Every scene has its own occurrence identity. Reused layout families are proposed
spatial typologies, not assertions that generic labels refer to one physical set.
DSL: R/C,x,y,width,height,extrusion,material,label; coordinates in relative units.
R=rectangular footprint, C=elliptical footprint; trees have canopy material."""
MATERIALS={
'earth':('#bd966b','packed Deccan earth'),'sand':('#d0aa78','sand / pale earth'),'stone':('#85817a','weathered granite'),
'brick':('#a65c45','terracotta / masonry'),'plaster':('#e2cba6','lime-plastered brick'),'wood':('#795139','timber / woven detail'),
'water':('#639da8','water surface'),'grass':('#7c966c','dry garden / vegetation'),'tree':('#739063','canopy / roots'),
'cloth':('#ae7859','handloom cloth'),'bronze':('#c2a164','bronze / earthenware accents'),'dark':('#494759','dark rock / source shadow'),
'gold':('#e4b45d','warm lamp / gold accents'),'light':('#adc8d0','fictional energy / atmosphere'),'void':('#302f40','unresolved depth')}
# Each open proposal has physically distinct footprint and landmark relationships.
# Do not interpret the dimensions as meters or actual approved set design.
RAW={
'testing':('Village testing courtyard','earth','R,2,1,8,6,0,stone,Court paving;R,3.9,2.4,4.2,2.4,.35,brick,Testing dais;C,5.25,2.85,1.5,1.5,.8,stone,Test stone;R,1.2,1,1.2,5.8,.3,wood,Witness shade;R,9.9,1,1.1,5.8,.3,wood,Queue side;R,1,0.4,10,.35,1.2,plaster,Boundary wall'),
'test_dais':('Testing dais and steps','earth','R,3,1.8,6,3.5,.5,stone,Raised platform;C,5,2.4,2,1.7,.85,stone,Measuring stone;R,3.9,5.25,4.2,.5,.12,brick,Lower step;R,4.25,4.95,3.5,.5,.25,brick,Upper step;R,1,1,1.1,5.8,0,earth,Waiting line;R,10,2,1,4.5,.45,wood,Examiner station'),
'village_lane':('Village lane / path','earth','R,.5,.5,11,7,0,earth,Open lane;R,.9,.7,2.7,2.6,1.8,plaster,House frontage A;R,8.6,3.9,2.9,3.5,1.7,plaster,House frontage B;R,3.6,.7,1.4,2,.3,wood,Veranda;C,10.3,1.0,.9,.9,1.6,tree,Shade tree;R,2.2,5.8,1.3,1.1,.4,stone,Low threshold'),
'home':('Village house courtyard','earth','R,1.3,1.1,9.3,2.7,.45,brick,Veranda;R,1.3,.45,9.3,.45,2.35,plaster,Rear wall;R,2,.6,1.7,.5,1.3,wood,Door;R,4,3.75,3,.65,.2,stone,Step seat;R,7.6,4.6,1.6,1.15,.45,wood,Work stool;C,9.2,2.8,1.0,1.0,.8,earth,Water pot;C,2.1,5.3,.85,.85,1.5,tree,Plant pot'),
'home_room':('Small village interior','earth','R,1.6,.9,8.8,5.8,0,brick,Interior floor;R,1.6,.7,8.8,.35,2.2,plaster,Back wall;R,1.6,.9,.35,5.8,2.2,plaster,Side wall;R,7.1,1.45,2.7,1.55,.4,wood,Bed or resting mat;R,2.5,1.5,1.5,1.2,.4,wood,Low chest;R,7.3,.65,1.8,.32,.8,wood,Window;R,4.8,5.6,1.3,.5,.16,stone,Threshold'),
'kitchen':('Village kitchen / threshold','earth','R,1.7,1,8.5,5.9,0,brick,Kitchen floor;R,1.7,.55,8.5,.45,2.2,plaster,Wall;R,2.2,1.35,3.25,1.8,.55,brick,Clay hearth counter;C,3.1,1.6,1.4,1.2,.7,bronze,Cooking vessel;R,7,1.4,2.3,1.3,.6,wood,Vessel ledge;R,7.8,4.4,1.4,1.3,.4,wood,Work stool;R,4.5,5.9,2,.45,.15,stone,Doorway step'),
'tree_rest':('Tree shade / roots','earth','C,3.1,.8,4.0,3.9,2.7,tree,Shade tree;C,4.3,2,1.6,1.6,.22,earth,Root base;R,2.3,5.2,4.0,1.3,.22,stone,Resting edge;R,.7,5.2,10.5,1.75,0,earth,Footpath;C,9.2,2.2,1.5,1.1,1.1,tree,Brush'),
'forest':('Forest edge / footpath','grass','R,4.7,0,2.3,8,0,earth,Forest path;C,.6,.7,3.5,3.5,3,tree,Canopy west;C,8.1,.4,3.3,3.5,3,tree,Canopy east;C,1.2,4.8,3,2.7,2.6,tree,Tree group;C,8.4,5.1,3,2.5,2.6,tree,Edge vegetation;R,4.1,3.2,3.8,1.6,0,earth,Open clearing'),
'pond':('Village pond and bank','earth','C,1.0,.7,8.9,5.8,0,water,Pond surface;C,.5,3.2,1.0,1.5,.15,grass,Reed edge west;R,8.6,5,2.8,1.4,.2,stone,Bank ledge;R,1.3,6.1,9,1.35,0,earth,Bank path;C,10.3,1.3,.9,.95,2,tree,Bank shade;R,2.2,1.2,1.6,.65,.1,grass,Reed shallows'),
'pond_crossing':('Pond causeway / crossing','earth','R,.6,.85,10.8,5.8,0,water,Water body;R,4.8,.25,2.5,7.5,.2,stone,Causeway;R,4.5,5.9,3.2,.7,.12,brick,Near bank step;R,4.5,.5,3.2,.7,.12,brick,Far bank step;C,1.2,1.8,1.4,2.2,.2,grass,Reed margin;C,9.5,5.2,1.0,1.5,.2,grass,Reed margin'),
'temple':('Temple mandapam / altar','stone','R,1.1,.9,9.8,6.2,.22,stone,Mandapam floor;R,1.1,.45,9.8,.4,2.6,dark,Rear sanctum wall;R,4.45,1.25,3.1,1.8,.6,stone,Altar plinth;C,5.4,1.5,1.2,1.15,.7,bronze,Altar object;R,2,2.1,.52,.52,2.65,stone,Pillar west;R,9.5,2.1,.52,.52,2.65,stone,Pillar east;R,2,5.25,.52,.52,2.65,stone,Front pillar;R,9.5,5.25,.52,.52,2.65,stone,Front pillar;R,4.3,6.55,3.4,.5,.12,stone,Temple threshold'),
'temple_passage':('Ruined temple passage','stone','R,3.1,.4,5.8,7.2,0,stone,Passage floor;R,2.65,.4,.5,7.2,2.4,dark,Wall west;R,8.9,.4,.5,7.2,2.4,dark,Wall east;R,3.1,1,1.8,.38,1.8,stone,Recess A;R,7.1,4.8,1.8,.38,1.8,stone,Recess B;R,4.1,.4,3.8,.4,1.9,stone,Arch opening;R,5,5.6,1.2,.75,.12,stone,Fallen fragment'),
'temple_steps':('Temple entrance and steps','stone','R,1.5,.7,9,3.3,.75,stone,Entry platform;R,3.8,.6,4.4,.6,2.4,stone,Door frame;R,2.6,4,6.8,.7,.55,stone,Step 3;R,2.6,4.7,6.8,.7,.35,stone,Step 2;R,2.6,5.4,6.8,.7,.17,stone,Step 1;R,1.5,1.3,.65,.65,2.2,stone,Pillar west;R,9.85,1.3,.65,.65,2.2,stone,Pillar east'),
'temple_court':('Temple courtyard','earth','R,1.6,1.3,8.8,5.8,0,stone,Courtyard court;R,2.4,.5,7.2,1.3,.65,stone,Temple facade;R,4.6,.3,2.8,.45,2.4,stone,Entrance;C,8.5,2.5,1.4,1.4,.55,bronze,Stone urn;R,1.6,1.2,.32,5.6,1.3,stone,Low boundary;R,10.1,1.2,.32,5.6,1.3,stone,Low boundary'),
'well':('Village well','earth','C,4.2,2.2,3.6,3.6,.8,stone,Well ring;C,4.7,2.7,2.6,2.6,-.2,water,Well water;R,4.3,1.5,.3,2,2.1,wood,Well post;R,7.4,1.5,.3,2,2.1,wood,Well post;R,2.0,6,8,1.1,0,earth,Path / queue;C,8,4.9,1,1,.6,earth,Water jars;C,1.3,1.4,1.4,1.4,2,tree,Shade'),
'market':('Village festival market','earth','R,3.1,.45,5.8,7,0,earth,Centre aisle;R,.75,1.4,2.6,2.2,1.2,wood,Vendor stall A;R,.75,4.1,2.6,2.2,1.2,wood,Vendor stall B;R,8.75,1.4,2.5,2.2,1.2,wood,Vendor stall C;R,8.75,4.1,2.5,2.2,1.2,wood,Vendor stall D;R,4.8,.6,2.5,.7,.5,cloth,Festival gate'),
'registration':('Festival registration booth','earth','R,1,.9,10,4.6,0,stone,Queue court;R,4,1.6,4,1.15,.65,wood,Registration table;R,3.5,.4,5,.7,1.5,cloth,Booth canopy;R,2.1,3,1.1,3.8,0,earth,Queue entrance;R,8.9,2.9,1.15,3.8,0,earth,Exit aisle;R,4.4,1.8,1,.35,.12,bronze,Ledger station'),
'race':('Festival race course','earth','R,.6,1.1,10.8,5.7,0,stone,Race field;R,1.2,1.55,9.5,.48,.03,brick,Lane marker 1;R,1.2,2.9,9.5,.48,.03,brick,Lane marker 2;R,1.2,4.25,9.5,.48,.03,brick,Lane marker 3;R,1.3,1.2,.35,5.4,.1,cloth,Start line;R,10.1,1.2,.35,5.4,.1,cloth,Finish line;R,4,.2,4,.5,.45,wood,Spectator strip'),
'archery':('Archery ground','earth','R,1,.9,10,6.2,0,earth,Archery range;R,1.4,1.35,.35,5.25,.06,stone,Shooting line;C,9.3,1.6,1.15,1.15,.7,wood,Target A;C,9.3,3.4,1.15,1.15,.7,wood,Target B;C,9.3,5.2,1.15,1.15,.7,wood,Target C;R,11,.9,.25,6.2,1.3,wood,Backstop;R,.65,6.3,3.25,.7,.36,stone,Spectator dais'),
'ring':('Sparring practice ring','earth','C,2.3,1.1,7.4,5.8,.15,stone,Round ring;C,2.75,1.5,6.5,5,.04,earth,Action ground;R,.75,1.8,1.1,4.5,.4,wood,Spectator bench;R,10.1,1.8,1.1,4.5,.4,wood,Marshal edge;R,5,6.4,2,.6,.12,stone,Ring steps'),
'pavilion':('Festival pavilion','earth','R,2.1,1.15,7.8,5.7,.35,stone,Pavilion platform;R,2.2,1.2,.5,.5,2.4,wood,Post NW;R,9.3,1.2,.5,.5,2.4,wood,Post NE;R,2.2,6.25,.5,.5,2.4,wood,Post SW;R,9.3,6.25,.5,.5,2.4,wood,Post SE;R,3.7,2.15,4.6,1.15,.55,wood,Meeting bench;R,4.7,6.8,2.6,.5,.15,stone,Front steps'),
'academy_court':('Academy courtyard','stone','R,1,.8,10,6.4,0,stone,Formal court;R,1,.4,10,.5,2.8,plaster,Rear academy wall;R,4.6,.4,2.8,.6,2,stone,Training doorway;R,1,1.1,.7,5.5,.4,brick,West arcade plinth;R,10.3,1.1,.7,5.5,.4,brick,East arcade plinth;R,4.2,4.1,3.6,1.4,.22,stone,Assembly dais'),
'academy_gate':('Academy service entrance','stone','R,3.8,.15,4.4,7.45,.05,stone,Entry passage;R,1,.65,3,.55,2.7,stone,Boundary west;R,8,.65,3,.55,2.7,stone,Boundary east;R,3.35,.7,.55,1.1,2.9,stone,Gate pier;R,8.1,.7,.55,1.1,2.9,stone,Gate pier;R,4.7,3.1,2.6,1.2,.35,stone,Water/entry stairs;R,1.5,5.4,2,1.3,.5,wood,Service waiting area'),
'academy_room':('Service chamber / bedroom','stone','R,1.1,.8,9.8,6.4,0,stone,Room floor;R,1.1,.55,9.8,.35,2.2,plaster,Back wall;R,1.1,.8,.35,6.4,2.2,plaster,Wall;R,8.1,1.2,2.1,2.1,.35,wood,Resting cot;R,2,1.3,2,1.5,.45,wood,Storage trunk;R,5.1,6.6,1.8,.4,.12,stone,Door step'),
'gong':('Academy gong hall','stone','R,1.1,.6,9.8,6.7,.18,stone,Hall paving;R,3.8,1.2,4.4,2.2,.55,stone,Gong platform;C,5.0,1.6,2,1.9,2.1,bronze,Gong;R,4.3,1.1,.3,2.2,2.6,wood,Gong support;R,7.4,1.1,.3,2.2,2.6,wood,Gong support;R,2,4.8,8,1.3,0,stone,Assembly row'),
'water_hall':('Academy water hall','stone','R,.9,.65,10.2,6.7,.12,stone,Hall floor;R,3,1.15,6,4.4,.08,water,Water practice basin;R,2.2,1.0,.8,4.8,.2,stone,West basin edge;R,9,1.0,.8,4.8,.2,stone,East basin edge;R,4.5,5.65,3,.7,.14,stone,Training step;R,10.1,1.2,.5,5.5,2.25,stone,Hall pillar line'),
'corridor':('Academy corridor','stone','R,3.15,.25,5.7,7.5,0,stone,Long passage;R,2.55,.25,.6,7.5,2.4,plaster,Wall west;R,8.85,.25,.6,7.5,2.4,plaster,Wall east;R,3.15,1.3,1.12,1.5,.1,wood,Door recess;R,7.7,4.8,1.15,1.4,.1,wood,Door recess;R,5.0,6.9,2,.5,.12,stone,Exit threshold'),
'balcony':('Academy balcony / terrace','stone','R,1.25,1.1,9.5,4.8,.35,stone,Balcony floor;R,1.25,1.1,9.5,.4,1.2,stone,Parapet;R,1.25,1.5,.4,4.4,1.1,stone,Return;R,10.35,1.5,.4,4.4,1.1,stone,Return;R,5,5.9,2,1.3,.18,stone,Stair access;R,2.35,2.25,2.8,.65,.45,wood,Bench'),
'ledger':('Academy ledger room / alcove','stone','R,1,.7,10,6.7,0,stone,Record room floor;R,1,.45,10,.35,2.45,plaster,Back wall;R,1.3,1,1.35,5.05,2,wood,Ledger shelves west;R,9.3,1,1.35,5.05,2,wood,Ledger shelves east;R,4.2,2.7,3.6,1.65,.65,wood,Ledger worktable;R,5.05,3.1,1.2,.65,.08,cloth,Open record;R,4.7,6.65,2.5,.4,.12,stone,Room doorway'),
'infirmary':('Academy infirmary','stone','R,1,.65,10,6.8,0,stone,Infirmary floor;R,1,.45,10,.35,2.4,plaster,Rear wall;R,2,1.3,2.7,1.2,.55,wood,Cot west;R,7.1,1.3,2.7,1.2,.55,wood,Cot east;R,4.8,1.2,.25,3.4,1.65,cloth,Screen;R,2.5,5.2,2.25,1.4,.7,wood,Medicine table;R,6.9,5.25,2.1,1.2,.5,wood,Supply shelf'),
'garden':('Quiet academy garden','grass','R,4.8,.4,2.4,7.2,0,stone,Garden path;C,1,.9,3.4,2.6,.15,grass,Flower bed west;C,7.6,4.3,3.4,2.5,.15,grass,Flower bed east;C,.8,4.5,2.7,2.5,2.5,tree,Shade tree;R,7.5,1.1,2.9,1.1,.4,stone,Garden bench;C,5.55,2.75,.7,.7,.4,bronze,Diya stand'),
'mountain_road':('Mountain road / southern path','earth','R,4.4,.2,3.1,7.6,0,earth,Mountain road;R,.2,.6,3.7,6.8,2.4,stone,Rock face west;R,8.5,.2,3.3,5.3,2.1,stone,Rock face east;R,8.1,5.8,3.6,1.5,1,stone,Rocky edge;C,3,2.1,1,1.1,1.35,tree,Brush;C,8.05,4.55,.9,.9,1.2,tree,Sparse vegetation'),
'road_shelter':('Roadside rain shelter','earth','R,1.0,5.3,10,1.8,0,earth,Road;R,2.1,1,7.8,3.9,.23,stone,Shelter platform;R,2.2,1.05,.4,.4,2.2,wood,Post;R,9.4,1.05,.4,.4,2.2,wood,Post;R,2.2,4.5,.4,.4,2.2,wood,Post;R,9.4,4.5,.4,.4,2.2,wood,Post;R,3.1,1.2,5.8,.4,1.8,plaster,Shelter back wall;R,3.4,2.0,2.7,1,.4,wood,Bench'),
'road_camp':('Road camp / caravan stop','earth','R,.7,5.75,10.7,1.5,0,sand,Travel path;R,1.5,1.1,3.1,2.25,.85,cloth,Camp shade west;R,8,1.3,2.7,2.2,.85,cloth,Camp shade east;C,5.25,2.7,1.5,1.5,.2,bronze,Fire circle;R,2.8,4.1,2.0,.8,.3,wood,Belongings;R,7.1,4.1,2,.8,.3,wood,Water storage'),
'village_hut':('Pond-side hut','earth','R,1.4,1.25,5.7,4.25,1.8,plaster,Hut body;R,2.9,4.85,2.05,.8,.3,brick,Doorway;R,1.25,5.65,6.1,.65,0,earth,Doorstep path;C,7.6,.7,3.7,5.5,0,water,Pond edge;C,7.3,5.4,1.2,1.3,1.65,tree,Brush'),
'village_square':('Village public square','earth','R,1.1,1,9.8,6,0,stone,Public ground;R,1.1,.5,9.8,.45,1.9,plaster,House edge;R,1.2,1.5,1.3,4.9,.4,wood,Stall edge;R,9.5,1.5,1.3,4.9,.4,wood,Witness edge;C,4.2,2.1,3.6,3.6,.1,light,Scene focal boundary;R,4.6,6.8,2.8,.45,.15,stone,Street exit'),
'wind_shrine':('Wind shrine on road','stone','R,2.25,1,7.5,5.5,.2,stone,Shrine court;R,4.4,1.55,3.2,1.75,.65,stone,Shrine plinth;C,5.35,1.8,1.3,1.3,1.6,stone,Standing shrine;R,2.5,2,.3,2.5,1.8,wood,Wind marker pole;R,9.2,2,.3,2.5,1.8,wood,Wind marker pole;R,4.8,6.5,2.4,.75,.12,stone,Approach path'),
'desert':('Desert dunes / pass','sand','C,.2,1.0,4.8,5.9,.8,sand,Dune west;C,7.1,.4,4.8,5.2,.85,sand,Dune east;R,4.65,.2,2.6,7.5,0,sand,Wind-cut route;C,8.6,5.5,2.9,2.1,.6,sand,Ridge;C,1.4,5.8,2.2,1.7,.4,sand,Low drift'),
'desert_camp':('Desert evening camp','sand','C,.25,.5,4.6,3.4,.6,sand,Windbreak dune;R,4.5,1.8,2.8,2.1,.8,cloth,Cloth shelter;C,6.5,4.6,1.5,1.3,.16,bronze,Fire ring;R,2.3,5.6,7.5,1.05,0,sand,Camp approach;C,9.0,.8,2.4,2.0,.45,sand,Far ridge;R,8,3.5,1.45,1.05,.25,wood,Supplies'),
'desert_shrine':('Desert shrine','sand','R,3.3,1.1,5.4,5.5,.35,stone,Weathered platform;R,4.2,1.5,3.6,1.65,1.4,stone,Ancient shrine;R,4.65,6.4,2.7,.62,.15,stone,Steps;C,.8,.9,2.2,5.1,.55,sand,Dune windbreak;C,9.3,3.1,2,3.2,.55,sand,Dune windbreak;R,2.65,2,.3,3,.8,stone,Standing fragment'),
'fortress_hidden':('Hidden fortress chamber','dark','R,1.2,.65,9.6,6.7,0,stone,Chamber floor;R,1.2,.35,9.6,.5,2.55,dark,Rear rock wall;R,1.2,.8,.48,6.55,2.55,dark,West rock wall;R,10.3,.8,.48,6.55,2.55,dark,East rock wall;R,4.2,2.0,3.6,2.0,.55,stone,Central chamber focal;R,4.8,6.8,2.4,.45,.1,stone,Hidden exit;C,8.8,4.6,.9,.9,.2,light,Dim source'),
'fortress_corridor':('Fortress corridor / turn','dark','R,3.0,.3,5.9,7.4,0,stone,Corridor;R,2.45,.3,.55,7.4,2.9,dark,Rock wall west;R,8.9,.3,.55,7.4,2.9,dark,Rock wall east;R,3,2.45,1.3,.5,1.9,dark,Blind recess;R,7.6,5.4,1.3,.45,1.9,dark,Gate recess;R,4.65,.5,2.7,.5,.15,stone,Arch;R,4.65,6.9,2.7,.5,.15,stone,Exit'),
'fortress_prison':('Shunya Durg prison','dark','R,1.3,.8,9.4,6.4,0,stone,Prison floor;R,1.3,.45,9.4,.5,2.75,dark,Rear stone wall;R,1.3,.9,.55,6.35,2.75,dark,West wall;R,10.1,.9,.55,6.35,2.75,dark,East wall;R,3.4,1.2,5.2,3.1,.2,stone,Prisoner area;R,3.2,4.9,5.6,.22,1.8,wood,Barrier / grille;R,4.6,6.5,2.75,.5,.12,stone,Gate threshold;R,7.8,1.65,.9,1.0,.12,cloth,Bedding'),
'city_council':('Akashanagari council hall','stone','R,1.0,.75,10,6.6,.2,stone,Council floor;R,2.1,1.1,7.8,1,.65,stone,Rear seat dais;R,2.1,2.1,1.4,3.8,.38,wood,West council seating;R,8.5,2.1,1.4,3.8,.38,wood,East council seating;C,4.0,2.45,4,3.55,.08,light,Central speaking zone;R,4.5,6.55,3,.5,.15,stone,Main entry;R,1.15,.45,9.8,.35,2.6,plaster,Hall back'),
'royal':('Suryavarta royal hall','stone','R,1.0,.6,10,6.7,.2,stone,Audience floor;R,3.6,1.0,4.8,1.6,.65,stone,Royal dais;R,4.6,1.2,2.8,1.05,1.05,wood,Throne;R,4.05,2.6,3.9,.55,.35,stone,Throne step;R,2,2,.55,.55,2.7,stone,Pillar;R,9.4,2,.55,.55,2.7,stone,Pillar;R,2,5,.55,.55,2.7,stone,Pillar;R,9.4,5,.55,.55,2.7,stone,Pillar;R,4.3,6.9,3.4,.4,.15,stone,Palace threshold'),
'canal':('Jalapura canals and landing','stone','R,3.8,.0,4.5,8,0,water,Canal;R,.65,.15,3.15,7.6,.18,stone,West quay;R,8.3,.15,3.15,7.6,.18,stone,East quay;R,2.6,3,2.4,1.6,.35,wood,Landing deck;R,8.3,1.1,2.7,2.0,1.8,plaster,Canal house;R,.9,5.2,2.6,2.2,1.8,plaster,Canal house;R,4.1,5.7,1.1,1.75,.2,wood,Boat position'),
'archery_terrace':('Vayudurga elevated archery terrace','stone','R,1.0,1,10,6,.35,stone,Terrace platform;R,1,1,10,.35,1.4,stone,Windward parapet;R,2.0,2.0,.38,4.2,.08,bronze,Archery line;C,8.9,2.15,1.1,1.1,.85,wood,Target west;C,8.9,4.8,1.1,1.1,.85,wood,Target east;R,4.7,7,2.4,.55,.12,stone,Access stair;R,9.8,1.5,1.0,1.2,2.3,stone,Lookout edge'),
'watchtower':('Watchtower / guard ledge','stone','R,3.0,1.0,6.0,5.9,.6,stone,Tower platform;R,3,1,6,.45,1.4,stone,Parapet north;R,3,1.4,.45,5.5,1.4,stone,Parapet west;R,8.55,1.4,.45,5.5,1.4,stone,Parapet east;R,4.5,6.7,3,.7,.2,stone,Access;R,5.3,2,1.5,2.45,.35,wood,Observation point'),
'ancestral':('Prithvigiri ancestral shrine','stone','R,1.6,1.0,8.8,6.1,.25,stone,Shrine terrace;R,3.5,1.15,5,2.6,.85,stone,Ancestral shrine;R,4.6,1.45,2.8,1.55,1.35,stone,Relief slab;R,3.9,3.75,4.2,.65,.45,stone,Shrine step;R,1.9,2,.5,.5,2.45,stone,Pillar;R,9.6,2,.5,.5,2.45,stone,Pillar;R,4.7,6.7,2.6,.5,.15,stone,Approach'),
'observatory':('Akashanagari observatory','stone','C,2.25,.75,7.5,6.6,.25,stone,Circular observation floor;C,4.25,2.0,3.5,3.55,.1,light,Observation instrument zone;R,5.6,1.1,.75,4.5,.45,bronze,Sight-axis instrument;R,1.35,1.4,1.0,4.9,1.2,stone,West parapet;R,9.65,1.4,1.0,4.9,1.2,stone,East parapet;R,4.8,6.9,2.4,.6,.12,stone,Access stairs'),
'fortress_outer':('Shunya Durg outer approach','dark','R,3.5,.2,5,7.4,0,stone,Approach road;R,.45,.65,3.05,4,2.6,dark,Outer wall west;R,8.5,.65,3.05,4,2.6,dark,Outer wall east;R,3.4,.5,.55,1.75,3.1,stone,Gate pier;R,8.05,.5,.55,1.75,3.1,stone,Gate pier;R,4.1,1.4,3.8,.5,1.9,wood,Gate opening;R,1.6,5.7,1.8,1.1,.15,stone,Outer terrace edge'),
'fortress_gate':('Shunya Durg gate / gate ledge','dark','R,2.5,.6,7,6.8,0,stone,Gate court;R,2.1,.6,1.2,2.5,3.2,dark,Gate pier west;R,8.7,.6,1.2,2.5,3.2,dark,Gate pier east;R,3.3,1.3,5.4,.5,2.5,wood,Gate barrier;R,4.2,3.3,3.6,1.5,.28,stone,Gate ledge;R,4.45,6.8,3.1,.5,.15,stone,Lower approach'),
'city_siege':('Akashanagari siege approach','stone','R,3.35,.4,5.3,7.1,0,stone,City route;R,.5,.7,2.8,3.05,2.4,plaster,City block west;R,8.7,.7,2.8,3.05,2.4,plaster,City block east;R,.7,4.4,2.4,2.65,1.8,plaster,City block west;R,8.9,4.4,2.4,2.65,1.8,plaster,City block east;R,5.0,1.8,2,1.1,.2,stone,Route obstruction'),
'city_bridge':('Akashanagari city bridge','void','R,4.05,.15,3.9,7.7,.3,stone,Bridge deck;R,4.05,.15,.3,7.7,1.1,stone,West rail;R,7.65,.15,.3,7.7,1.1,stone,East rail;R,2.2,.05,7.6,1.1,.45,stone,Far landing;R,2.2,6.85,7.6,1.1,.45,stone,Near landing;R,3.8,2.6,.55,2.2,1.85,stone,Bridge pier;R,7.65,2.6,.55,2.2,1.85,stone,Bridge pier'),
'tower':('Central tower / evacuation ledge','void','R,2.0,.75,8.0,6.5,.4,stone,Tower floor;C,4.2,1.65,3.6,3.6,2.3,stone,Tower central core;R,2.0,.75,.38,6.5,1.15,stone,West rail;R,9.62,.75,.38,6.5,1.15,stone,East rail;R,4.1,6.25,3.8,1.2,.22,stone,Evacuation ledge;R,6.7,3.1,2.8,.75,.1,stone,Access route'),
'ledge':('High ledge / lower ground','void','R,1.1,1.35,9.9,4.9,.5,stone,Ledge surface;R,1.1,1.35,9.9,.4,2.1,dark,Rock or wall behind;R,2.2,5.6,7.8,.4,.16,stone,Edge boundary;R,9.4,6.1,1.15,1.7,.22,stone,Access steps;R,2.4,2.55,3.4,1.0,.15,stone,Safe waiting zone'),
'refugee':('Refugee camp / ground shrine','earth','R,.7,5.6,10.6,1.9,0,earth,Camp access;R,1.1,1.05,2.85,2.3,.9,cloth,Shelter A;R,8.0,1.05,2.85,2.3,.9,cloth,Shelter B;R,1.1,3.65,2.85,1.9,.8,cloth,Shelter C;R,8.0,3.65,2.85,1.9,.8,cloth,Shelter D;C,5.1,2.9,1.8,1.8,.2,stone,Ground shrine;C,5.45,3.15,1.0,1.0,.45,bronze,Lamp zone'),
'patala_gate':('Pātāla-Dvāra entrance and deep gate','dark','R,2.0,.85,8,6.2,.25,stone,Gate terrace;R,2.6,1,2.0,2.3,2.9,dark,West rock pier;R,7.4,1,2.0,2.3,2.9,dark,East rock pier;R,4.6,1.1,2.8,.55,2.4,stone,Deep gate aperture;C,4.0,3.2,4,2.7,.1,light,Threshold focal zone;R,4.3,6.85,3.4,.65,.15,stone,Approach steps'),
'patala_passage':('Underground passage','dark','R,4.0,.2,4.0,7.5,0,stone,Underground route;R,.75,.4,3.25,7.15,2.5,dark,Rock mass west;R,8,.4,3.25,7.15,2.5,dark,Rock mass east;R,4.55,2.4,2.9,.45,.14,stone,Threshold slab;C,4.8,5,2.4,1.3,.18,light,Dim path glow'),
'patala_chamber':('Patala subterranean chamber','dark','C,1.2,.65,9.6,6.7,.12,stone,Cavern floor;C,3.5,1.55,5,3.5,.2,light,Chamber focal surface;R,1.1,1.7,1.2,4.5,2.45,dark,Rock wall west;R,9.7,1.7,1.2,4.5,2.45,dark,Rock wall east;R,4.1,5.9,3.8,.95,.25,stone,Stone ledge;R,4.4,.6,3.2,.5,.15,stone,Deep access'),
'mountain_base':('Sahasrāra Śikhara base','stone','R,4.4,.45,3.2,7.1,0,stone,Mountain ascent;R,.5,.65,3.8,5.8,2.8,stone,Rock mass west;R,7.7,.65,3.8,5.8,2.8,stone,Rock mass east;R,4.2,2.1,3.6,.55,.2,stone,Lower stair;R,4.45,1.4,3.1,.6,.4,stone,Upper stair;R,3.65,6.15,4.7,1.15,.25,stone,Assembly terrace'),
'lotus_stairs':('Lotus stairs and summit path','void','C,3.1,1.0,5.8,5.8,.2,stone,Lotus landing;R,4.2,5.1,3.6,.65,.3,stone,Step one;R,4.5,4.5,3,.65,.55,stone,Step two;R,4.8,3.9,2.4,.6,.8,stone,Step three;C,5.1,1.3,1.8,1.8,1.15,light,Upper landing;R,4.7,6.85,2.6,.8,.15,stone,Approach'),
'lotus_court':('Sahasrāra lotus court','void','C,2.1,.65,7.8,6.7,.25,stone,Lotus court base;C,4.65,2.75,2.7,2.5,.5,light,Central focal petal;C,3.0,1.55,2.4,2.4,.15,stone,Petal NW;C,6.6,1.55,2.4,2.4,.15,stone,Petal NE;C,3.0,4.2,2.4,2.4,.15,stone,Petal SW;C,6.6,4.2,2.4,2.4,.15,stone,Petal SE;R,4.8,6.7,2.4,.72,.16,stone,Entry'),
'summit':('Sahasrāra summit / inner gate','void','R,2.0,.95,8,6.0,.4,stone,Summit platform;R,2.0,.95,8,.35,1.2,stone,Far boundary;R,4.0,1.15,4,1.45,1,stone,Inner gate;C,3.85,3.2,4.3,3.1,.1,light,Domain focal;R,4.5,6.65,3,.6,.22,stone,Stabilized steps;R,2.4,1.7,.55,3.9,.65,stone,Side return'),
'hollow_court':('Hollow fortress courtyard','dark','R,1.15,.7,9.7,6.6,.05,stone,Hollow court;R,1.15,.4,9.7,.45,2.9,dark,Rear wall;R,1.15,.8,.45,6.45,2.9,dark,West wall;R,10.4,.8,.45,6.45,2.9,dark,East wall;C,4.2,2.3,3.6,3.6,.05,light,Central danger zone;R,4.2,1.1,3.6,.65,1.8,stone,Inner gate frame;R,4.55,6.75,2.9,.5,.18,stone,Approach'),
'inner_gate':('Fortress inner gate / console','dark','R,1.8,.65,8.4,6.6,.15,stone,Inner gate room;R,2.2,1.0,2.0,2.15,2.9,dark,Gate west;R,7.8,1.0,2,2.15,2.9,dark,Gate east;R,4.25,1.2,3.5,.45,2.4,stone,Gate aperture;R,7.55,4.0,1.8,1.45,.6,stone,Gate console;R,3.4,4.5,3.6,1.0,.25,stone,Safe ledge;R,4.5,6.6,3,.65,.12,stone,Entry stairs'),
'final_hall':('Final hall entrance / safe ledge','dark','R,2.15,.6,7.7,6.8,.18,stone,Entrance landing;R,2.15,.6,7.7,.45,2.8,dark,Hall wall;R,4.4,.75,3.2,.65,1.8,stone,Final doorway;R,2.5,2.15,1.5,3.8,.45,stone,Safe ledge west;R,8,2.15,1.5,3.8,.45,stone,Safe ledge east;R,4.6,6.65,2.8,.55,.18,stone,Approach'),
'throne_hall':('Hollow throne hall','dark','R,1.0,.65,10,6.7,.1,stone,Throne hall floor;R,1,.4,10,.45,3.1,dark,Rear wall;R,3.55,1.05,4.9,1.8,.9,stone,Throne dais;R,4.65,1.2,2.7,1.1,1.45,dark,Hollow throne;R,4.2,2.85,3.6,.65,.45,stone,Throne steps;R,2,2.0,.65,.65,2.85,dark,Pillar;R,9.35,2,.65,.65,2.85,dark,Pillar;R,2,5.3,.65,.65,2.85,dark,Pillar;R,9.35,5.3,.65,.65,2.85,dark,Pillar;R,4.7,6.85,2.6,.5,.16,stone,Entrance'),
'domains':('Intersecting narrative domains','void','C,1.25,1.0,5.8,5.8,.1,light,Domain A visual region;C,4.95,1.0,5.8,5.8,.12,gold,Domain B visual region;C,4.55,2.5,2.9,2.9,.25,stone,Intersection center;R,4.8,6.35,2.4,.75,.1,stone,Safe approach'),
'aftermath':('Aftermath in hollow hall','dark','R,1.2,.75,9.6,6.5,.1,stone,Remaining hall;R,3.8,1.1,4.4,1.6,.65,stone,Throne dais;R,4.7,1.3,2.6,1.0,.9,dark,Throne remnant;R,2.2,3.1,2.1,1.1,.13,stone,Fallen fragment;R,8.0,4.6,2,1,.13,stone,Fallen fragment;R,4.8,6.7,2.4,.6,.1,stone,Exit route')
}
def parse_layout(name):
    title,bg,raw=RAW[name]
    features=[]
    for n,row in enumerate(raw.split(";"),1):
        typ,x,y,w,h,z,mat,label=row.split(",",7)
        features.append(dict(id=f"P{n:02}",kind=typ,x=float(x),y=float(y),w=float(w),h=float(h),height=float(z),material=mat,label=label))
    return dict(family=name,title=title,ground=bg,features=features)
# Explicit scene routing. These are layout FAMILY assignments, not merged physical-set IDs.
E=[]
def ep(*names): assert len(names)==3; E.append(names)
ep('testing','testing','village_lane') #001
ep('home','home','kitchen') #002 native overrides
ep('village_lane','tree_rest','village_lane')
ep('testing','test_dais','test_dais')
ep('village_lane','village_lane','road_camp')
ep('pond','pond','pond')
ep('pond_crossing','pond_crossing','pond_crossing')
ep('home_room','forest','tree_rest')
ep('temple','temple','temple_steps')
ep('temple_steps','temple','temple')
ep('temple','temple','temple_passage')
ep('temple','temple','temple_steps')
ep('home','home','home')
ep('temple','temple','temple_steps')
ep('well','home','village_lane')
ep('temple','temple','temple_steps')
ep('temple_court','temple_court','temple')
ep('temple_passage','temple_passage','temple_steps')
ep('forest','home','kitchen')
ep('home','kitchen','home_room')
ep('village_lane','tree_rest','forest')
ep('temple','temple','temple_steps')
ep('market','registration','market')
ep('registration','registration','race')
ep('race','race','race')
ep('race','race','village_lane')
ep('archery','archery','archery')
ep('ring','ring','ring')
ep('home','home','home')
ep('village_lane','village_lane','home')
ep('market','pond','pond')
ep('ring','ring','ring')
ep('pavilion','pavilion','village_lane')
ep('home','home','home')
ep('tree_rest','tree_rest','village_lane')
ep('temple','temple','temple_steps')
ep('mountain_road','academy_gate','academy_gate')
ep('academy_court','academy_gate','academy_room')
ep('gong','gong','corridor')
ep('water_hall','corridor','balcony')
ep('ring','ring','ring')
ep('ring','ring','ring')
ep('corridor','balcony','academy_room')
ep('ledger','ledger','corridor')
ep('ledger','ledger','corridor')
ep('academy_court','academy_gate','water_hall')
ep('well','well','infirmary')
ep('infirmary','infirmary','infirmary')
ep('academy_room','corridor','academy_room')
ep('corridor','ledger','ledger')
ep('ledger','ledger','corridor')
ep('ledger','ledger','corridor')
ep('balcony','balcony','pond')
ep('garden','garden','garden')
ep('garden','garden','academy_gate')
ep('mountain_road','mountain_road','academy_gate')
ep('village_lane','village_lane','village_hut')
ep('mountain_road','mountain_road','village_lane')
ep('village_lane','home','village_lane')
ep('pond','pond','pond')
ep('village_hut','village_hut','pond')
ep('village_square','village_square','village_square')
ep('village_square','village_square','village_square')
ep('village_square','village_square','village_lane')
ep('home','village_lane','village_lane')
ep('road_shelter','road_shelter','mountain_road')
ep('mountain_road','mountain_road','mountain_road')
ep('road_shelter','road_shelter','mountain_road')
ep('mountain_road','wind_shrine','mountain_road')
ep('mountain_road','road_camp','mountain_road')
ep('village_lane','village_lane','road_camp')
ep('desert','desert','desert_camp')
ep('desert','desert','desert_camp')
ep('desert_shrine','desert_shrine','desert')
ep('fortress_hidden','fortress_prison','fortress_corridor')
ep('desert','desert','desert')
ep('city_council','city_council','balcony')
ep('royal','royal','academy_gate')
ep('canal','canal','canal')
ep('archery_terrace','archery_terrace','watchtower')
ep('ancestral','ancestral','ancestral')
ep('city_council','city_council','city_council')
ep('observatory','observatory','balcony')
ep('fortress_outer','fortress_corridor','fortress_prison')
ep('fortress_prison','fortress_prison','fortress_gate')
ep('fortress_corridor','fortress_corridor','fortress_outer')
ep('city_siege','city_bridge','tower')
ep('tower','ledge','ledge')
ep('refugee','refugee','refugee')
ep('patala_gate','patala_passage','patala_gate')
ep('patala_chamber','patala_chamber','ledge')
ep('patala_chamber','patala_chamber','ledge')
ep('patala_chamber','patala_chamber','patala_gate')
ep('mountain_base','lotus_stairs','summit')
ep('lotus_court','lotus_court','lotus_court')
ep('summit','summit','lotus_stairs')
ep('summit','domains','summit')
ep('fortress_outer','ledge','road_camp')
ep('fortress_gate','hollow_court','inner_gate')
ep('inner_gate','inner_gate','ledge')
ep('fortress_corridor','fortress_corridor','fortress_gate')
ep('fortress_hidden','fortress_hidden','inner_gate')
ep('final_hall','final_hall','ledge')
ep('fortress_corridor','fortress_corridor','fortress_corridor')
ep('throne_hall','domains','throne_hall')
ep('throne_hall','throne_hall','throne_hall')
ep('throne_hall','throne_hall','aftermath')
ep('village_square','pond','pond')
assert len(E)==108,len(E)
assert all(n in RAW for row in E for n in row)
