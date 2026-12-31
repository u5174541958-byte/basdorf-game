// Original graphics laid out for mip-safe regions of the exterior atlas.
const {createCanvas}=require('@napi-rs/canvas'),fs=require('fs');
const c=createCanvas(1024,1024),g=c.getContext('2d');
function fill(x,y,w,h,color){g.fillStyle=color;g.fillRect(x,y,w,h)}
function type(t,x,y,h,w,color,stroke=0){
 g.font='bold '+h+'px "DejaVu Sans",sans-serif';g.textAlign='center';g.textBaseline='middle';
 if(stroke){g.strokeStyle='#111322';g.lineJoin='round';g.lineWidth=stroke;g.strokeText(t,x,y,w)}
 g.fillStyle=color;g.fillText(t,x,y,w)
}
const cream='#fff9e7',red='#d00c22';
fill(0,0,1024,1024,'#323334');
fill(0,0,384,512,'#151d26');
type('PREISE FEIERN,',192,48,37,331,cream);type('WIE SIE FALLEN.',192,92,37,331,cream);
g.save();g.translate(190,248);
for(let k=0;k<40;k++){
 g.rotate(Math.PI/20);fill(-1,78+k%5*6,2,20+k%3*11,k%2?'#eead7b':'#b39478')
}
const shine=g.createRadialGradient(-34,-42,1,0,-12,95);
shine.addColorStop(0,'#fff');shine.addColorStop(.4,'#849eac');shine.addColorStop(.6,'#344959');shine.addColorStop(1,'#131517');
g.beginPath();g.arc(0,0,90,0,7);g.fillStyle=shine;g.fill();g.clip();
for(let i=-90;i<=90;i+=15){fill(-90,i,180,1,'#152332');fill(i,-90,1,180,'#152332')}
g.restore();fill(16,380,352,2,'#dfd1c1');type('9.99',104,435,70,152,cream);fill(205,405,152,56,red);type('REWE',281,434,41,132,'white');
fill(384,0,384,512,'#f4ebd4');fill(403,18,346,119,'#276052');type('FRISCH',576,60,55,277,cream);type('AUS DER REGION',576,111,25,298,cream);
for(let j=0;j<3;j++)for(let i=0;i<4;i++){
 const x=458+i*76+(j%2)*11,y=206+j*67+Math.sin(i*5+j)*12;
 const r=g.createRadialGradient(x-13,y-14,2,x,y,44);
 r.addColorStop(0,'#fff2b7');r.addColorStop(.25,'#ff7e30');r.addColorStop(1,'#991126');
 g.fillStyle=r;g.beginPath();g.arc(x,y,42,0,7);g.fill();
 g.beginPath();g.ellipse(x+12,y-36,19,7,-.6,0,7);g.fillStyle='#3d7138';g.fill()
}
fill(403,406,346,85,red);type('REWE',576,452,59,265,'white');
fill(768,0,256,512,'#32353c');type('REWE',896,68,64,225,'#ff1326');type('Siebert',896,130,32,206,'#ff1326');
type('Abholservice',896,211,39,225,'#ff1326');fill(782,256,228,112,'white');type('dm',893,302,86,174,'#163890');
g.strokeStyle='#f69718';g.lineWidth=10;g.beginPath();g.moveTo(816,352);g.bezierCurveTo(853,329,913,370,979,343);g.stroke();
fill(890,388,104,104,'#1260b5');type('P',941,444,87,75,'white');type('‹‹',833,434,92,84,'white');
// Blue hand-lettered cabinet motif, based on the supplied street view.
fill(0,512,768,384,'#777d7e');g.save();g.translate(382,696);g.transform(1,-.09,-.14,1,0,0);
g.font='900 340px "DejaVu Sans"';g.lineJoin='round';g.textBaseline='middle';
for(const [d,w,c] of [[0,48,'#bec9d0'],[0,31,'#0d1621'],[0,9,'#15668c']]){
 g.lineWidth=w;g.strokeStyle=c;g.strokeText('BSG',d,16,679)
}
let grad=g.createLinearGradient(0,-126,0,154);grad.addColorStop(0,'#618aa7');grad.addColorStop(.67,'#138bbd');grad.addColorStop(1,'#035582');g.fillStyle=grad;g.fillText('BSG',0,16,679);g.restore();
for(let x of [255,510])fill(x,512,3,384,'#243541');
fill(768,512,256,384,'#e5c995');
for(let i=0;i<21;i++)fill(768,527+i*17,256,3,'#d3ab76');
fill(0,896,1024,128,'#b51d2b');type('Abholservice',512,962,97,916,'white');
fs.writeFileSync('dist/rewe-front.png',c.toBuffer('image/png'));
