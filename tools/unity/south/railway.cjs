"use strict";

const { strip, dist } = require("./models.cjs");
const pack = require("./packs.cjs");

// Southbound from the cut in the old mesh. life.track stores rail head height.
function railway(osm, lookup, height, north, south) {
    const old = lookup("life.track").data, counts = lookup("life.trackn").data;
    const origin = [old.readFloatLE(0),old.readFloatLE(4),old.readFloatLE(8)];
    const ways = osm.filter(w => w.id === 47316704 || w.id === 77000762);
    const lines = ways.map(({id,tags,points}) => {
        const live = tags.railway === "rail";
        if (tags.gauge !== "1435") throw Error("Check rail gauge");
        const segments = points.slice(1).map((b,i) => [points[i],b])
            .filter(([a,b]) => a[1] < north+30 && b[1] > south-30);
        function center(z) {
            const pair=segments.find(([a,b]) => a[1]<=z && b[1]>=z);
            if (!pair) throw Error("Incomplete rail "+id+" at "+z);
            const [a,b]=pair;
            return a[0]+(b[0]-a[0])*(z-a[1])/(b[1]-a[1]);
        }
        const start = origin[0]+(north-origin[2])*(old.readFloatLE(12)-origin[0])/(old.readFloatLE(20)-origin[2]);
        const adjust=live ? start-center(north) : 0;
        if(Math.abs(adjust)>.25) throw Error("Rail alignment error");
        const x = z => center(z) + adjust * Math.max(0,1-(north-z)/40);
        const level = [];
        for(let i=0;i<=(north-south)/2+1;i++) {
            const z=north-i*2;
            let y=0;
            for(let k=-8;k<=8;k++) y+=height(x(z+k),z+k)/17;
            level.push(y);
        }
        const lift=live ? origin[1]-.26-level[0] : 0;
        const bed = z => {
            const t=Math.max(0,(north-z)/2), i=Math.floor(t);
            return level[i]+(level[i+1]-level[i])*(t-i)+lift*Math.max(0,1-t/20);
        };
        return {live,id,x,bed,adjust};
    });
    const main=lines.find(l=>l.live);
    if(!main || lines.length!==2) throw Error("Missing mapped railway");
    function grade(xx,z,y) {
        if (xx < -195 || xx > -150) return y;
        for(const line of lines){
            const d=Math.abs(xx-line.x(z));
            const weight=Math.max(0,Math.min(1,(3.4-d)/1.8,(north-z)/4.8));
            y+=(line.bed(z)-y)*weight;
        }
        return y;
    }
    function draw(at,paved) {
        for(const {x,bed,live} of lines) {
            const sleeper=live?[132,126,116]:[82,74,60], steel=live?[155,157,152]:[104,78,59];
            const pt=(z,offset)=>[x(z)+offset,z];
            const edge = (z,side) => pt(z,side*(.7525-(live ? .035 : 0)*Math.max(0,1-(north-z)/15)));
            // A single continuous pair of strips, even where a tile boundary cuts a sleeper.
            for(let z=north;z>south+.0001;z-=1.2) {
                const end=Math.max(south,z-1.2), mesh=at(pt((z+end)*.5,0)).mesh;
                paved.push({a:pt(z,0),b:pt(end,0),kind:4,width:live?4.6:3.2,rail:true});
                for(const sign of [-1,1]) {
                    const a=edge(z,sign), b=edge(end,sign);
                    mesh.box(strip(a,b,.035),(_,v)=>bed(v)+.10,(_,v)=>bed(v)+.26,steel);
                    mesh.box(strip(a,b,.073),(_,v)=>bed(v)+.088,(_,v)=>bed(v)+.119,[85,75,63]);
                }
                for(const d of [.3,.9]) {
                    const v=z-d;
                    if(v<south) break;
                    mesh.box(strip(pt(v,-1.27),pt(v,1.27),.117),bed(v)-.067,bed(v)+.095,sleeper);
                }
            }
        }
    }
    // Continue the disused siding north to the two measured rail ends on the old depot tile.
    // No passenger paths are routed onto this track.
    function spur(put){
        const depot=-100.805, route=ways.find(w=>w.tags.railway==="disused").points;
        const line=lines.find(l=>!l.live), parts=new Map();
        function axis(z){
            const i=route.findIndex(p=>p[1]>=z),a=route[i-1],b=route[i];
            return a[0]+(b[0]-a[0])*(z-a[1])/(b[1]-a[1]);
        }
        const offset=-177.395-axis(depot);
        function center(z){
            return axis(z)+offset*Math.max(0,1-(depot-z)/24);
        }
        function ground(z){
            const tile=parts.get(Math.floor(z/153.6));
            const j=((tile.iz+1)*153.6-z)/1.2,i=(center(z)+307.2)/1.2;
            const y=(i,j)=>{
                const k=129*j+i;
                return (tile.hh.a+tile.hh.data[k]+tile.hh.data[k+16641]*256)/1000;
            };
            const u=Math.min(127,Math.floor(i)),v=Math.min(127,Math.floor(j));
            return (y(u,v)*(1-i+u)+y(u+1,v)*(i-u))*(1-j+v)+(y(u,v+1)*(1-i+u)+y(u+1,v+1)*(i-u))*(j-v);
        }
        for(let iz=-4;iz<0;iz++){
            const k="-2_"+iz+".",info=lookup(k+"in").data;
            const mesh=new (require("./models.cjs").Geometry)(info.readFloatLE(0),info.readFloatLE(8));
            parts.set(iz,{mesh,k,iz,origin:info.readFloatLE(4),hh:lookup(k+"hh")});
        }
        const start=line.bed(north)+.26, span=depot-north, steps=Math.ceil(span/.6);
        function head(z){
            let h=0;
            for(let j=-4;j<=4;j++)h+=ground(Math.min(depot,Math.max(north,z+j*.6)))/9;
            const s=Math.max(0,1-(z-north)/8),t=Math.max(0,1-(depot-z)/8);
            return (h+.22)*(1-s-t)+s*start+t*1.34;
        }
        for(let i=0;i<steps;i++){
            const z=north+span*i/steps,end=north+span*(i+1)/steps,mid=(z+end)*.5;
            const {mesh,origin}=parts.get(Math.floor(mid/153.6));
            const y0=head(z)-origin,y1=head(end)-origin;
            const y=v=>y0+(y1-y0)*(v-z)/(end-z);
            const half=v=>.7525-.035*Math.max(0,1-(depot-v)/15);
            for(const sign of [-1,1]){
                const a=[center(z)+sign*half(z),z],b=[center(end)+sign*half(end),end];
                mesh.box(strip(a,b,.035),(_,v)=>y(v)-.15,(_,v)=>y(v),[104,78,59]);
            }
            // Leave the mapped pedestrian crossing at Bahnstraße clear of high sleepers.
            if(Math.abs(mid+502.5)>1.2){
                mesh.box(strip([center(mid)-1.27,mid],[center(mid)+1.27,mid],.108),y(mid)-.31,y(mid)-.15,[82,74,60]);
            }
        }
        for(const {mesh,k} of parts.values()){
            const m=pack.mesh(mesh.vertices,[mesh.opaque]);
            put(k+"rv",m.data,m.length);put(k+"ri",m.indices,m.indices.length/4);put(k+"rb",m.bounds);
        }
        return span;
    }
    function trains(put) {
        const lengths=[], paths=[];
        for(let i=0,pos=0;i<counts.length;i+=4) {
            const n=counts.readInt32LE(i), path=old.subarray(pos,pos+n*12);
            pos+=path.length;
            const forward = Math.abs(path.readFloatLE(8)-origin[2])<.01;
            const at=forward?0:(n-1)*12;
            if(Math.abs(path.readFloatLE(at)-origin[0])>.01 || Math.abs(path.readFloatLE(at+8)-origin[2])>.01)
                throw Error("Unknown endpoint on route "+i/4);
            let length=0;
            for(let j=12;j<path.length;j+=12) length+=Math.hypot(...[0,4,8].map(k=>path.readFloatLE(j+k)-path.readFloatLE(j+k-12)));
            const step=length/(n-1), extra=[];
            for(let s=step;origin[2]-s>=south;s+=step) {
                const z=origin[2]-s;
                extra.push([main.x(z),main.bed(z)+.26,z]);
            }
            if(forward) paths.push(pack.floats(extra.reverse().flat()),path);
            else paths.push(path,pack.floats(extra.flat()));
            lengths.push(n+extra.length);
        }
        const sizes=Buffer.alloc(counts.length);
        lengths.forEach((v,i)=>sizes.writeInt32LE(v,4*i));
        put("life.trackn",sizes);
        put("life.track",Buffer.concat(paths));
        return {lengths,spurNorth:spur(put),liveMeters:north-south,joinCorrection:main.adjust};
    }
    return {grade,draw,trains,lines};
}
module.exports={ railway };
