"use strict";

const geo=require("./geodata.cjs");

// Find crowns from heights above bare earth. Never infer a tree from a green pixel alone.
// Suppress duplicates in descending height order, also across survey/tile boundaries.
function crowns(cache,absolute,ortho,bounds,plant){
    const top=geo.readHeights(cache,"bdom");
    const [west,south,east,north]=bounds, candidates=[];
    for(let z=south+3;z<north-3;z+=1.8)for(let x=west+3;x<east-3;x+=1.8){
        const y=top(x,z),h=y-absolute(x,z);
        if(!(h>=3.8 && h<40))continue;
        const heights=[top(x-1,z),top(x+1,z),top(x,z-1),top(x,z+1)];
        if(heights.some(t=>t>y+.42) || heights.filter(t=>t>y-4).length<2)continue;
        let green=0;
        for(const [u,v] of [[0,0],[1,0],[-1,0],[0,1],[0,-1]]){
            const [r,g,b]=ortho(x+u,z+v);
            if(g>r*.96 && g>b*1.04 && r+g+b<455)green++;
        }
        if(green>=2)candidates.push({x,z,h});
    }
    const cells=new Set(),key=(i,j)=>i*10000+j;
    for(const {x,z,h} of candidates.sort((a,b)=>b.h-a.h)){
        const i=Math.floor(x/3.6),j=Math.floor(z/3.6);
        if(cells.has(key(i,j)))continue;
        const p=[x,z],variant=Math.abs(Math.round(x*13+z*17))%2;
        const pine=h>16, name=(pine?"pine":"linden")+(variant+1);
        const base=(pine?[18.48,20.89]:[14.35,15.65])[variant];
        if(!plant(p,name,Math.min(1.42,h/base),x*3.1%6.28))continue;
        const r=h>12?1:0;
        for(let a=i-r;a<=i+r;a++)for(let b=j-r;b<=j+r;b++)cells.add(key(a,b));
    }
}
module.exports={crowns};
