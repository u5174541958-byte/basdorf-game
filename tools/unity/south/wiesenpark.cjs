"use strict";
const {local} = require("./geodata.cjs");
const {dist,lerp,normal} = require("./models.cjs");

// The 20 surveyed blocks between Anemonenweg and Kornblumenweg.
const ids=new Set([..."GI6CioyuEgAs8eamwckq"].map(c=>"DEBBAL01000cGBl"+c));
function isBlock(b){return ids.has(b.id);}

// Pedestrian courtyards measured on DOP20, EPSG:25833. Entries meet the municipal sidewalks.
// Individual small stepping stones are represented as a single narrow walk.
function paths(paved){
    function walk(width,...points){
        for(let i=1;i<points.length;i++){
            const a=local(...points[i-1]),b=local(...points[i]);
            paved.push({a,b,width,kind:3,length:dist(a,b)});
        }
    }
    // Local image coordinates u,v at 4 px/m, from E394670 N5840730.
    function line(width,...uv){
        walk(width,...uv.map(([u,v])=>[394670+u*.25,5840730-v*.25]));
    }
    for(const [x,y,ex,ey] of [[194,374,222,497],[414,317,435,443],[622,275,643,386],[891,216,916,343]]){
        line(1.75,[x,y],[ex,ey]);
    }
    line(1.05,[194,374],[297,345],[414,317],[393,215]);
    line(1.05,[297,345],[285,281]);
    line(1.05,[622,275],[747,244],[891,216]);
    line(1.05,[747,244],[735,191]);
    line(1.05,[622,275],[599,178]);
    line(1.45,[66,287],[156,266]);
    line(1.45,[244,251],[280,243]);
    line(1.45,[377,221],[393,215],[500,194]);
    line(1.45,[514,196],[599,178]);
    line(1.45,[682,157],[743,144]);
    line(1.45,[832,125],[869,118],[996,92]);
    for(const [x,y] of [[299,449],[357,437],[750,354],[807,340]]){
        line(1.25,[x,y],[x+7,y+28]);
    }
}

function facade(mesh,b){
    const white=[218,216,208], dark=[53,48,44], bronze=[92,73,60], glass=[68,88,100];
    const walls=b.faces.filter(f=>f.kind==="WallSurface");
    const floor=Math.min(...walls.flatMap(f=>f.outer.map(p=>p[1])));
    const story=b.height/3;
    for(const f of walls){
        const n=normal(f.outer), base=f.outer.filter(p=>p[1]<floor+.12);
        if(base.length!==2)continue;
        const a=[base[0][0],base[0][2]],c=[base[1][0],base[1][2]],len=dist(a,c);
        const point=(s,d)=>{
            const p=lerp(a,c,s/len);
            return [p[0]+n[0]*d,p[1]+n[2]*d];
        };
        function slab(s,w,d,depth,y,h,col){
            mesh.box([point(s-w/2,d),point(s+w/2,d),point(s+w/2,d+depth),point(s-w/2,d+depth)],y,y+h,col);
        }
        // Three storeys. Dark reveals and projecting sills give depth at street level.
        slab(len/2,len+.08,-.10,.17,floor+b.height-.09,.13,dark);
        const villa=len>15&&len<16.2, long=len>24, row=len>=18&&len<20;
        const south=n[2]<-.75;
        const front=south||row&&n[0]>.75;
        const bays=len<13?2:Math.round(len/3.3), pitch=len/bays;
        for(let level=0;level<3;level++){
            const y=floor+level*story;
            for(let i=0;i<bays;i++){
                const s=(i+.5)*pitch;
                const entry=level===0 && i===Math.floor(bays/2) && n[2]>.75 && len>14;
                const tall=entry || front || (villa && i%2===0);
                const w=entry?1.27:front && i%2===0?2.04:1.04;
                const h=tall?2.29:1.55, sill=entry ? .03 : tall ? .18 : .92;
                const bottom=y+sill;
                slab(s,w+.16,0,.055,bottom-.04,h+.12,dark);
                slab(s,w,.05,.025,bottom,h,glass);
                if(w>1.6)slab(s,.065,.07,.027,bottom,h,dark);
                if(!tall || entry)slab(s,w+.18,.05,.13,bottom-.08,.075,white);
                if(!long && !front && i===1)slab(s-.88,.64,0,.08,bottom-.04,h+.12,bronze);
                if(level>0 && front && long && i%2===0 && i+1<bays){
                    const center=s+.42*pitch, span=1.40*pitch;
                    slab(center,span,0,1.52,y,.17,white);
                    slab(center,span,1.45,.055,y+1.12,.055,dark);
                    for(const k of [-1,1])slab(center+k*(span/2-.025),.055,0,1.48,y+.17,.99,dark);
                    for(let j=0;j<=22;j++)slab(center+span*(j/22-.5),.03,1.46,.04,y+.17,.96,[153,151,143]);
                }
            }
            if(villa && south && level>0) {
                for(const s of [len*.22,len*.78]){
                    slab(s,len*.43,0,1.56,y,.17,white);
                    slab(s,len*.43,1.42,.14,y+.17,.94,white);
                    slab(s,len*.43,1.41,.16,y+1.11,.06,dark);
                    for(const side of [-1,1])slab(s+side*(len*.215-.07),.14,0,1.42,y+.17,.94,white);
                }
            }
        }
    }
}
module.exports={isBlock,facade,paths};
