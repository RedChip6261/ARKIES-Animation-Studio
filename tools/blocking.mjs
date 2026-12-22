import {teacher} from '../src/writing.js';
// Editorial choices only. Never writes into canon or changes a dialogue line.
import fs from 'node:fs';
import {cut,key} from '../studio/project.js';
let cuts=[];
function a(id,x=0,z=0,yaw=0,motion='idle',expression='neutral',extra={}){
 return {id,x,z,yaw,motion,expression,seed:{krishna:1,shiva:4,guru:9,boy:2,student:8}[id]??1,...extra}
}
const K=(...p)=>a('krishna',...p),S=(...p)=>a('shiva',...p),T=(...p)=>a('student',...p),B=(...p)=>a('boy',...p);
const G=(m='talk')=>a('guru',406,-372,-18,m,'neutral',{headPitch:m==='idle'?17:0});
function frame(start,label,actors,mode,az,el,dist,point=[],opt={},tracks={}){
 const s=cut(start,0);if(cuts.length)cuts.at(-1).end=start;
 Object.assign(s,{label,environment:'courtyard',actors,camera:{mode,az,el,dist,...(point.length?{x:point[0],y:point[1],z:point[2]}:{})},register:true,board:start>=4712&&start<6156,wind:.75,dash:start>=1880?1:0,...opt});
 s.notes=tracks;cuts.push(s);return s;
}
function save(id,n){
 cuts.at(-1).end=n;
 for(const c of cuts){
  const len=c.end-c.start;
  for(let [p,values] of Object.entries(c.notes)){
   if(!p.includes('.'))p=({az:1,el:1,dist:1,x:1,y:1,z:1}[p]?'camera.':'')+p;
   values.forEach((v,i)=>key(c,p,Array.isArray(v)?v[0]:Math.round((len-1)*i/(values.length-1)),Array.isArray(v)?v[1]:v))
  }
  delete c.notes
 }
 fs.writeFileSync('projects/'+id+'.json',JSON.stringify({id,fps:48,frames:n,status:'working direction',cuts},null,2)+'\n');cuts=[]
}
const pair=[K(-203,307,42,'reach','worry',{headPitch:14}),S(64,330,-43,'beckon','smile')];
frame(0,'The test courtyard',[...pair,G('idle'),T(-404,64,52)],'fixed',-28,24,2150,[0,310,78],{},{el:[15.7,10],dist:[2480,2190],az:[14,7],y:[333,346]});
frame(94,'Come forward',[pair[1],pair[0]],'portrait',-15,1,564,[],{},{az:[-12,-25],dist:[634,490],'actors.0.headYaw':[0,-8,5],'actors.0.gazeX':[-.4,-.7]});
frame(266,'A quiet promise',[pair[0],S(64,330,-43,'talk','smile')],'fixed',0,3,1260,[-56,412,303],{},{dist:[1520,1425],'actors.0.headPitch':[15,-3]});
frame(389,'I will try',[K(-203,307,42,'talk','resolve')],'portrait',18,1,485,[],{},{dist:[554,461],'actors.0.gazeX':[.6,.05],'actors.0.headPitch':[6,-2]});
frame(552,'Rehearsing the palm',[K(-203,307,42,'reach','determined',{offset:82})],'hand',84,7,279,[],{side:'Near'},{'actors.0.grip':[.8,.16,0],az:[82,63]});
frame(651,'Next in line',[S(0,434,180,'walk'),G('idle')],'fixed',-53,7,1390,[12,343,79],{},{dist:[1520,1230],az:[-49,-68]});
frame(746,'Before the seal',[S(0,0,180,'stoneOne','resolve'),G('idle')],'fixed',-56,6,1020,[0,396,-85],{},{dist:[1120,920]});
frame(800,'Shiva • response',[S(0,0,180,'stoneOne','resolve',{offset:54})],'fixed',67,8,539,[48,412,-147],{},{stoneGlow:[[0,0],[8,.45],[23,1],[66,.78],[92,0]],dist:[593,425],az:[66,58]});
frame(894,'The teacher calls Krishna',[G()],'portrait',-1,3,612,[],{},{dist:[642,514],'actors.0.headYaw':[4,-7,6]});
frame(1022,'His turn',[K(0,468,180,'walk','worry'),G('idle')],'fixed',-65,8,1500,[10,285,133],{},{az:[-70,-55],dist:[1488,1320]});
frame(1130,'The promise',[K(0,0,180,'talk','determined')],'portrait',119,3,376,[],{},{'actors.0.headPitch':[-3,7],az:[112,120],dist:[470,402]});
frame(1242,'Two palms',[K(0,0,180,'stone','resolve')],'fixed',-77,9,870,[0,420,-70],{},{dist:[957,723],az:[-77,-68]});
frame(1326,'Cold stone',[K(0,0,180,'stone','worry',{offset:84})],'fixed',45,12,641,[14,411,-150],{},{dist:[623,507],az:[45,58]});
frame(1448,'No response',[K(0,0,180,'stone','disappointed',{offset:206})],'face',-112,2,327,[],{},{dist:[357,261],'actors.0.headPitch':[0,7],'actors.0.gazeY':[0,-.7]});
frame(1593,'Wait for a sign',[K(0,0,180,'stone','disappointed',{offset:351})],'fixed',84,3,902,[0,386,-83],{},{dist:[906,1010]});
frame(1720,'Release',[K(0,0,180,'withdraw','disappointed')],'fixed',-67,7,727,[0,417,-110],{},{dist:[744,981]});
frame(1799,'One dash',[teacher],'fixed',0,73,660,[410,330,-220],{},{dash:[[0,0],[25,0],[57,1]],x:[410,436],dist:[789,765]});
frame(1880,'The next child',[G(),T(0,282,150,'idle')],'portrait',-7,2,674,[],{},{'actors.0.headPitch':[16,0]});
frame(1968,'Again',[K(-192,185,37,'talk','disappointed')],'portrait',19,1,487,[],{},{dist:[561,468],'actors.0.headPitch':[0,16],'actors.0.gazeY':[0,-.6]});
frame(2155,'The register',[],'fixed',0,76,554,[434,330,-189],{},{dist:[617,509]});
frame(2244,'Step aside',[K(-79,68,-26.6,'walk','disappointed',{headPitch:13,speed:.47}),T(0,0,180,'idle')],'fixed',-20,5,1482,[-211,285,196],{},{x:[-82,-212],z:[77,355]});
const boy=B(43,504,-56,'point','laugh'),school=T(202,406,-43,'laugh','smile');
frame(2400,'Through the circle',[K(-79,68,-26.6,'walk','disappointed',{headPitch:13,speed:.47,offset:156}),boy,school],'feet',62,5,493,[],{},{az:[27,46],dist:[541,680]});
frame(2480,'A mocking voice',[boy,school],'portrait',-31,0,532,[],{},{dist:[628,463],'actors.0.headRoll':[0,8,-3]});
frame(2637,'Let him pass',[S(-47,272,35,'talk','determined'),K(-254,256,25,'idle','worry')],'portrait',7,0,601,[],{},{dist:[672,425],az:[-7,15],'actors.0.headYaw':[2,-7,4]});
frame(2830,'No insult',[S(-47,272,35,'talk','resolve',{offset:193}),boy,K(-254,256,25,'idle','worry')],'fixed',-27,5,1547,[-65,370,355],{},{az:[-25,-7],y:[346,402]});
frame(2974,'He stays quiet',[K(-254,256,25,'breathe','disappointed')],'face',3,2,309,[],{},{'actors.0.headPitch':[1,9],dist:[346,282]});
frame(3164,'Dust on his palm',[K(-254,256,25,'rub','disappointed')],'chest',42,11,409,[],{},{dist:[612,413],y:[0,-9],z:[0,76]});
frame(3249,'The taunt',[B(43,504,-56,'talk','laugh'),school],'portrait',-28,2,602,[],{},{az:[-31,-45],dist:[690,532]});
frame(3434,'Look at his hand',[S(-47,272,29,'point','determined'),K(-254,256,25,'rub','disappointed')],'portrait',16,2,631,[],{},{dist:[567,785],az:[23,3],'actors.0.headYaw':[6,-12,-6]});
frame(3664,'Let it go',[K(-254,256,25,'talk','worry')],'portrait',-8,0,525,[],{},{'actors.0.headPitch':[10,-5,3]});
frame(3814,'The way out',[S(-48,281,37,'idle','resolve'),K(-254,256,25,'idle','worry'),B(126,515,40,'walk')],'fixed',12,9,1452,[-85,280,340],{},{az:[21,-4],dist:[1620,1405]});
frame(4028,'The saffron edge',[K(-224,148,0,'pull','worry',{shoulder:[149,346,42]}),S(0,148,-13,'idle','resolve')],'fixed',12,6,838,[-92,397,169],{grasp:true},{dist:[1058,918],az:[21,3],
 'actors.0.headYaw':[7,14,23,25],'actors.0.headPitch':[5,18,14,-6],
 'actors.0.gazeY':[-.53,-.9,-.2,.44],'actors.0.gazeX':[.2,.62,.85,.65],
 'actors.1.headYaw':[0,-1,-14,-27],'actors.1.headPitch':[0,5,22,6],
 'actors.1.gazeY':[0,-.67,-.83,-.2],'actors.1.gazeX':[0,-.17,-.55,-.7]});
frame(4138,'A request',[K(-205,148,16,'talk','worry')],'portrait',1,4,480,[],{},{'actors.0.gazeX':[.6,0,.65],dist:[572,472]});
frame(4356,'A friend answers',[S(0,148,-42,'talk','smile')],'portrait',-22,2,568,[],{},{dist:[605,473],'actors.0.headPitch':[1,6,-1]});
// Both angles sample the same pair of paths and continue the stride clock through the cut.
const exitWalk=[K(-205,148,-40.89,'walk','worry',{speed:.659,headPitch:6}),S(7,138,-34.53,'walk','neutral',{offset:5,speed:.612})];
frame(4652,'Together',exitWalk,'fixed',4,5,1440,[-151,295,278],{},{x:[-105,-226],z:[149,277],dist:[1622,1660]});
frame(4712,'Toward the exit',exitWalk,'fixed',145,7,1534,[-298,316,381],{offset:60},{x:[-211,-347],z:[249,479],az:[-154,-166]});
frame(4800,'The list',[],'fixed',180,1,1518,[-520,423,720],{},{dist:[1650,1250]});
frame(4875,'Wait',[S(-229,481,159,'talk','worry')],'portrait',138,4,505,[],{},{az:[133,151],'actors.0.headYaw':[-12,7]});
frame(5020,'A streak of dust',[],'fixed',-18,6,681,[25,425,-176],{streak:1},{dist:[722,422]});
frame(5115,'My handprints',[K(-482,468,120,'talk','worry')],'portrait',98,2,534,[],{streak:1},{dist:[550,425]});
frame(5320,'Back to the stone',[S(-229,481,154.54,'walk','worry',{speed:1.026})],'full',26,5,1500,[39,21,-21],{streak:1},{az:[25,51],dist:[1690,1533]});
frame(5434,'Look closer',[S(0,0,180,'stoneOne','worry',{wipeLead:true})],'fixed',75,10,894,[12,417,-80],{streak:1},{dist:[960,764]});
frame(5500,'Wipe the dust',[S(0,0,180,'wipe','worry')],'fixed',54,10,515,[52,421,-147],{streak:1},{prints:[[0,0],[2,.1],[68,1]],dist:[550,455]});
frame(5628,'Five traces',[],'fixed',13,4,438,[47,424,-179],{prints:1},{dist:[474,366]});
frame(5753,'What did I see',[S(0,0,133,'talk','worry')],'portrait',96,4,425,[],{prints:1},{'actors.0.headPitch':[12,-3]});
frame(5827,'I want to know',[K(-311,351,138,'talk','resolve')],'portrait',152,4,483,[],{prints:1},{dist:[548,469]});
frame(5969,'The stone stays silent',[],'fixed',-12,4,900,[0,398,-180],{prints:1},{dist:[752,1310],az:[-14,8]});
frame(6156,'An unanswered question',[K(-268,326,12,'breathe','worry'),S(-50,288,-23,'idle','worry')],'fixed',4,5,1255,[-154,393,324],{prints:1},{dist:[1400,1138],'actors.0.headPitch':[4,12]});
frame(6330,'Leaving',[K(-268,326,-8,'walk','worry',{speed:.5}),S(-50,288,-8,'walk','neutral',{speed:.5})],'fixed',8,7,1530,[-182,307,466],{prints:1},{x:[-159,-203],z:[306,622]});
frame(6474,'A pulse',[K(-311,633,5,'wrist','worry',{curlSequence:true})],'portrait',-10,7,722,[],{prints:1},{dist:[764,603]});
frame(6536,'The knot',[K(-311,633,5,'wrist','worry',{curlSequence:true,offset:62})],'wrist',-42,26,199,[],{fx:'glimmer',power:0,prints:1},{power:[[0,0],[12,.54],[23,.23],[31,.31],[42,0]],az:[-48,-26],dist:[250,304]});
frame(6640,'Only warmth',[K(-311,633,5,'wrist','worry',{curlSequence:true,offset:166})],'portrait',-9,4,487,[],{prints:1},{'actors.0.headPitch':[0,-18],'actors.0.headYaw':[0,24],'actors.0.gazeY':[-.82,-.33,.22],'actors.0.gazeX':[-.45,.23,.79],dist:[559,440]});
frame(6810,'The first secret',[K(-311,633,18,'idle','worry'),S(-95,611,-15,'breathe','neutral')],'fixed',-6,4,1270,[-203,413,622],{prints:1},{dist:[1132,1510],'actors.0.headYaw':[16,-4]});
frame(7042,'Unspoken',[K(-311,633,18,'breathe','resolve')],'portrait',-7,2,481,[],{prints:1},{dist:[579,528],'actors.0.headPitch':[8,-2]});
save('E001',7200);
frame(0,'Krishna • resolve',[K(0,0,-8,'breathe','resolve')],'portrait',-28,3,540,[],{environment:'terrace',register:false},{az:[-32,9],dist:[606,441]});
frame(110,'Shiva • reassurance',[S(0,0,-7,'beckon','smile')],'portrait',24,1,720,[],{environment:'terrace',register:false},{az:[23,-7],dist:[747,583]});
frame(222,'Shiva • the test',[S(0,0,180,'stoneOne','resolve')],'fixed',-71,7,1110,[0,369,-91],{},{az:[-86,-52],dist:[1224,790],stoneGlow:[[0,0],[56,0],[78,1],[111,.55],[129,0]]});
frame(352,'Krishna • silence',[K(0,0,180,'stone','worry')],'fixed',65,7,855,[0,415,-88],{},{az:[79,51],dist:[967,663]});
frame(464,'Friendship',[K(-110,0,16,'breathe','resolve'),S(110,0,-16,'idle','smile')],'fixed',-5,4,1531,[0,310,0],{environment:'terrace',register:false},{az:[-12,10],dist:[1554,1431]});
save('PERF',576);
