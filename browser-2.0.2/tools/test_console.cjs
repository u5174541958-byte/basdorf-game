const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const canvas=new Proxy({createLinearGradient:()=>({addColorStop(){}})}, {get(t,k){return t[k]??(()=>{})},set(t,k,v){t[k]=v;return true}});
const context=vm.createContext({assert,canvas,console,performance:{now:()=>2000},game:{mode:'car',c:{x:0,z:0,yaw:0,v:5},lights:false,act(){}},maps:{ground(){},names(){},scale(){},icon(){},drawMini(){}},navWaypoint:null,document:{},URL:{},window:{open(){}},$:()=>({click(){}})});
vm.runInContext(fs.readFileSync('dist/driving.js','utf8')+'\n'+fs.readFileSync('dist/console.js','utf8')+`
MBU.audio={paused:true,muted:false,volume:.75,duration:100,currentTime:0,pause(){this.paused=true},play(){this.paused=false;return Promise.resolve()}};
DRIVE.panel=true;
const render=()=>drawConsole(canvas,true);
const hit=(x,y)=>{const b=MBU.buttons.find(b=>x>=b.X&&x<=b.X+b.w&&y>=b.Y&&y<=b.Y+b.h);assert(b,'hit '+x+','+y);b.fn(.5);render()};
for(const tab of ['home','nav','media','phone','car','settings']){DRIVE.tab=tab;render();assert(MBU.buttons.length>=6)}
DRIVE.tab='home';render();hit(650,390);assert.equal(MBU.temperature,20);hit(875,390);assert.equal(DRIVE.tab,'car');assert(MBU.climate);hit(640,260);assert.equal(MBU.fan,1);
hit(550,490);assert.equal(DRIVE.tab,'phone');hit(820,195);assert(MBU.calling);hit(480,375);assert(!MBU.calling);hit(440,118);hit(125,277);assert.equal(MBU.inbox,1);hit(396,377);assert.equal(MBU.reply,'Еду');
hit(400,490);assert.equal(DRIVE.tab,'media');hit(155,390);assert(MBU.playlist);hit(840,112);assert(!MBU.playlist);hit(100,326);assert(MBU.shuffle);hit(220,326);assert(MBU.repeat);
hit(240,490);assert.equal(DRIVE.tab,'nav');hit(720,300);assert(MBU.picker);hit(840,116);assert(!MBU.picker);
console.log('Connect: all six screens render; home, climate, phone, messaging, media and map controls passed');
`,context);
