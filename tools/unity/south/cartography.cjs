"use strict";

const pack=require("./packs.cjs"),model=require("./models.cjs");

// North-up map. Include the 114.4 m of terrain beyond the edge of the old map picture.
function chart(tiles,blocks,lookup,buildings,rail,bounds,put) {
    const [west,south,east,north]=bounds, w=Math.round((east-west)/.6), h=Math.round((north-south)/.6);
    const pixels=Buffer.alloc(w*h*4), get=new Map(blocks.map(b=>[b.key,b]));
    const greens=[[49,64,58],[215,214,199],[175,174,157],[126,134,119],[105,108,95],[37,53,46]];
    function paint(i,j,rgb){
        const p=4*(j*w+i);
        pixels[p]=rgb[0];pixels[p+1]=rgb[1];pixels[p+2]=rgb[2];pixels[p+3]=255;
    }
    const ground=new Map(tiles.map(t=>[t.id,t]));
    for(let ix=-4;ix<=9;ix++)for(let iz=-8;iz<=-4;iz++){
        const id=ix+"_"+iz, k=id+".kd",tile=ground.get(id);
        const kind=pack.gridUnpack((get.get(k)||lookup(k)).data,256);
        for(let j=0;j<256;j++)for(let i=0;i<256;i++){
            const a=(ix+4)*256+i,b=(iz+8)*256+j;
            const q=kind[(255-j)*256+i];
            paint(a,b,greens[q]||greens[0]);
        }
        for(const tree of tile?.trees??[]){
            const x=Math.floor((tree.p[0]-west)/.6),z=Math.floor((tree.p[1]-south)/.6);
            const size=Math.round(7*tree.scale);
            for(let i=-size;i<=size;i++)for(let j=-size;j<=size;j++){
                if(i*i+j*j>size*size || x+i<0 || x+i>=w || z+j<0 || z+j>=h) continue;
                if(pixels[4*((z+j)*w+x+i)]===49)paint(x+i,z+j,greens[5]);
            }
        }
    }
    for(const {outline} of buildings){
        const X=outline.map(p=>(p[0]-west)/.6),Z=outline.map(p=>(p[1]-south)/.6);
        for(let i=Math.floor(Math.min(...X));i<=Math.max(...X);i++)for(let j=Math.floor(Math.min(...Z));j<=Math.max(...Z);j++)
            if(model.contains([west+(i+.5)*.6,south+(j+.5)*.6],outline))paint(i,j,[99,104,97]);
    }
    for(const l of rail.lines)for(let j=0;j<1024;j++){
        const x=Math.floor((l.x(south+(j+.5)*.6)-west)/.6);
        for(let n=-1;n<=1;n++)paint(x+n,j,l.live?[158,126,87]:[113,99,81]);
    }
    put("south.map",pixels,w);
    put("south.bounds",pack.floats(bounds));
}
module.exports={chart};
