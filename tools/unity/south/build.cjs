"use strict";

const fs = require("node:fs");
const path = require("node:path");
const geo = require("./geodata.cjs");
const pack = require("./packs.cjs");
const model = require("./models.cjs");
const aerial = require("./aerial.cjs");

const TILE = 153.6, STEP = 1.2, GRID = 129, SURFACE = 256;
const X0 = -4, X1 = 9, Z0 = -8, Z1 = -5;
const WEST = X0 * TILE, EAST = (X1 + 1) * TILE, NORTH = -614.4, SOUTH = Z0 * TILE;
// The car requires 2.8 m of clearance on both sides of each world rectangle.
const limits = [-605, -1216, 1500, -490];
const network = require("./network.cjs");
const [cache, existing, output] = process.argv.slice(2);
if (!cache || !existing || !output) throw new Error("Usage: node build.cjs <geodata cache> <existing pack folder> <output.bpk>");

const lookup = pack.open(existing);
const absolute = geo.readHeights(cache);
const ortho = aerial.open(cache);
const osm = geo.readOsm(cache);
const rail = require("./railway.cjs").railway(osm,lookup,absolute,NORTH,SOUTH);
const dictionary = new Map(), tiles = [];
const seams = new Map();
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const distance2 = (p, a, b) => {
    const x = b[0] - a[0], z = b[1] - a[1];
    const u = clamp(((p[0] - a[0]) * x + (p[1] - a[1]) * z) / (x * x + z * z || 1), 0, 1);
    return Math.hypot(p[0] - a[0] - x * u, p[1] - a[1] - z * u);
};
const valid = ([x, z]) => x >= WEST + 0.02 && x < EAST - 0.02 && z >= SOUTH + 0.02 && z < NORTH - 0.02;
const tileKey = (ix, iz) => ix + "_" + iz;
const at = ([x, z]) => dictionary.get(tileKey(Math.floor(x / TILE), Math.floor(z / TILE)));

for (let ix = X0; ix <= X1; ix++) {
    const key = tileKey(ix, -4) + ".";
    const hh = lookup(key + "hh"), hf = lookup(key + "hf").data, hk = lookup(key + "hk").data;
    const edge = [];
    for (let i = 0; i < GRID; i++) {
        const offset = (GRID - 1) * GRID + i;
        edge.push({
            mm: hh.a + hh.data[offset] + (hh.data[offset + GRID * GRID] << 8),
            cut: hf.readInt8(offset),
            kerb: hk[offset]
        });
    }
    const kind = pack.gridUnpack(lookup(key + "kd").data, SURFACE).subarray(SURFACE * (SURFACE - 1));
    // The backs of three parcels continue into the existing row. Read its
    // elevations without altering or regenerating any part_* geometry.
    const y = Int32Array.from(hf, (_, i) => hh.a + hh.data[i] + (hh.data[i + GRID * GRID] << 8));
    seams.set(ix, { edge, kind, north: { ix, iz: -4, y, f: hf, k: hk } });
    for (let iz = Z0; iz <= Z1; iz++) {
        const x = (ix + 0.5) * TILE, z = (iz + 0.5) * TILE;
        const id = tileKey(ix, iz), tile = { ix, iz, x, z, id, mesh: new model.Geometry(x, z) };
        tiles.push(tile);
        dictionary.set(id, tile);
    }
}

function seamAt(x) {
    const ix = clamp(Math.floor(x / TILE + 1e-10), X0, X1), u = clamp((x - ix * TILE) / STEP, 0, GRID - 1);
    const i = Math.floor(u);
    const [a, b] = [seams.get(ix).edge[i], seams.get(ix).edge[Math.min(i + 1, GRID - 1)]];
    const y = edge => (edge.mm - (edge.cut < 0 ? edge.kerb : 0)) * 0.001;
    return y(a) + (y(b) - y(a)) * (u - i);
}

function sampleHeight(x, z) {
    const u = clamp((NORTH - z) / 22, 0, 1), blend = u * u * (3 - u * 2);
    return rail.grade(x,z,seamAt(x) * (1 - blend) + absolute(x, z) * blend);
}

function buildHeights(tile) {
    const y = new Int32Array(GRID * GRID), f = Buffer.alloc(y.length), k = Buffer.alloc(y.length);
    for (let j = 0; j < GRID; j++) for (let i = 0; i < GRID; i++) {
        const n = j * GRID + i, x = (tile.ix * 128 + i) * STEP, z = ((tile.iz + 1) * 128 - j) * STEP;
        if (tile.iz === Z1 && j === 0) {
            const h = seams.get(tile.ix).edge[i];
            y[n] = h.mm;
            f.writeInt8(h.cut, n);
            k[n] = h.kerb;
        } else y[n] = Math.round(sampleHeight(x, z) * 1000);
    }
    Object.assign(tile, { y, f, k });
}
for (const tile of tiles) buildHeights(tile);

function ground(x, z) {
    const tile = at([clamp(x, WEST + 1e-7, EAST - 1e-7), clamp(z, SOUTH + 1e-7, NORTH - 1e-7)]);
    return terrainHeight(tile,x,z);
}
function terrainHeight(tile,x,z) {
    const u = clamp((x - tile.ix * TILE) / STEP, 0, 128), v = clamp(((tile.iz + 1) * TILE - z) / STEP, 0, 128);
    const i = Math.min(127, Math.floor(u)), j = Math.min(127, Math.floor(v));
    const s = u - i, t = v - j, first = j * GRID + i;
    const [a, b, c, d] = [first, first + 1, first + GRID, first + GRID + 1];
    function interpolate(values, signed = false) {
        const get = k => signed ? values.readInt8(k) : values[k];
        const A = get(a), B = get(b), C = get(c), D = get(d);
        return (i + j) % 2 === 0 ?
            s > t ? A + (B - A) * s + (D - B) * t : A + (D - C) * s + (C - A) * t :
            s + t < 1 ? A + (B - A) * s + (C - A) * t : D + (C - D) * (1 - s) + (B - D) * (1 - t);
    }
    return (interpolate(tile.y) - (interpolate(tile.f, true) < 0 ? interpolate(tile.k) : 0)) * 0.001;
}

const allRoads = network.segments(osm);
const roads = allRoads.filter(r=>Math.min(r.a[1],r.b[1])<NORTH+100);
const streetsDetail=require("./streets.cjs");
streetsDetail.driveways(roads);
const paved = [...roads];
rail.draw(at,paved);
const wiesen = require("./wiesenpark.cjs");
wiesen.paths(paved);
const homes = [];
const buildings = [];
for (const building of geo.readBuildings(cache)) {
    const surface = building.faces.filter(f => f.kind === "GroundSurface").sort((a, b) => b.outer.length - a.outer.length)[0];
    const outline = surface.outer.map(p => [p[0], p[2]]);
    const place = model.center(outline);
    const tile = at(place);
    if (!tile || !outline.every(valid)) continue;
    model.buildingShape(tile.mesh, building, ortho, wiesen.isBlock(building));
    if(wiesen.isBlock(building)) wiesen.facade(tile.mesh,building);
    else streetsDetail.windows(tile.mesh,building);
    buildings.push({ outline, place, building });
    const floor = Math.min(...surface.outer.map(p => p[1]));
    const walls = building.faces.filter(f => f.kind === "WallSurface").flatMap(f => f.outer);
    const heights = walls.map(p => p[1] - floor).filter(h => h > 1.8).sort((a, b) => a - b);
    const eave = heights[Math.floor(heights.length / 2)];
    const footprint = Math.abs(model.area(outline));
    if (building.use?.startsWith("31001_10") && footprint >= 40 &&
        (building.storeys === 1 || building.storeys === 0 && eave <= 4.4 && building.height <= 7.2)) {
        homes.push({ outline, place, building });
    }
}

for (const tile of tiles) tile.shell = tile.mesh.opaque.slice();
const stationTile = at(model.site.sign);
const stationStart = stationTile.mesh.opaque.length;
model.station(stationTile.mesh, ground);
stationTile.shell = stationTile.shell.concat(stationTile.mesh.opaque.slice(stationStart));

const parcels = geo.readParcels(cache);
// Keep entrances on the mapped street side. Only the lot perimeter needs
// this overlap, which stays within the loading radius of the home tile.
const yardBounds = ([x,z]) => x >= WEST+.02 && x < EAST-.02 && z >= SOUTH+.02 && z < NORTH+10;
const yardGround = (x,z) => z < NORTH ? ground(x,z) :
    terrainHeight(seams.get(Math.floor(x/TILE)).north,x,z);
const used = new Set(), yardSummary = [], parcelHomes = new Map();
for (const home of homes) {
    const candidate = parcels.flatMap(p => p.outer.map(ring => ({ p, ring }))).filter(({ p, ring }) =>
        model.contains(home.place, ring) && !p.holes.some(hole => model.contains(home.place, hole)) &&
        home.outline.every(point => model.signedDistance(point,ring)>=-2.5) &&
        home.outline.every(point => model.contains(model.lerp(home.place,point,.63),ring)))
        .sort((a, b) => Math.abs(model.area(a.ring)) - Math.abs(model.area(b.ring)))[0];
    if (!candidate) {
        yardSummary.push({ id: home.building.id, reason: "No cadastral parcel fits footprint" });
        continue;
    }
    const group = parcelHomes.get(candidate.p.id) ?? [];
    group.push({ home, ring: candidate.ring });
    parcelHomes.set(candidate.p.id, group);
}
for (const [parcel, group] of parcelHomes) {
    const { ring } = group[0];
    if (Math.abs(model.area(ring)) > 4200 || ring.some(p => model.dist(p, group[0].home.place) > 125)) {
        for (const { home } of group) yardSummary.push({ id: home.building.id, parcel, reason: "Parcel exceeds modeled area or joins a larger plot" });
        continue;
    }
    // The survey splits the attached Eichenstraße house into three solids.
    // The two low rear sections share walls with the street-facing section.
    // Do not lay two fictitious paths through its interior.
    if(parcel==="CadastralParcel_12160200700360______"){
        const frontage=buildings.find(b=>b.building.id==="DEBBAL600000cmxW");
        if(frontage && model.contains(frontage.place,ring)){
            for(const member of group){
                const {home}=member;
                const shared=home.outline.filter(p=>Math.abs(model.signedDistance(p,frontage.outline))<.035);
                if(shared.length>=2 && model.dist(shared[0],shared[1])>2){
                    member.home={...home,shared:frontage.building.id,outline:frontage.outline};
                }
            }
        }
    }
    const eligible = roads.filter(r => distance2(group[0].home.place, r.a, r.b) < 80);
    function nearestRoad(p) {
        return eligible.reduce((d, r) => Math.min(d, distance2(p, r.a, r.b) - r.width * 0.5), 110);
    }
    const occupied = p => buildings.some(h => model.dist(h.place, p) < 39 && model.contains(p, h.outline));
    const gates = [];
    function access(p) {
        const links=eligible.map(r=>({r,q:model.project(p,r.a,r.b)}))
            .map(({r,q})=>({q,d:model.dist(p,q)-r.width*.5})).sort((a,b)=>a.d-b.d);
        for(const link of links){
            if(link.d>19)break;
            if(link.d<=0)return link;
            const steps=Math.ceil(link.d/.4);
            let clear=true;
            for(let j=1;j<=steps;j++){
                const v=model.lerp(p,link.q,j/steps);
                if(model.contains(v,ring)||occupied(v)){clear=false;break;}
            }
            if(clear)return link;
        }
        return null;
    }
    for (const [a, b] of model.segments(ring)) {
        const length = model.dist(a, b);
        if (length < 2.2) continue;
        for (const t of [.08,.16,.28,.39,.5,.61,.72,.84,.92]) {
            if (length * Math.min(t, 1 - t) < 0.76) continue;
            const near = [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t], distance = nearestRoad(near);
            if(distance>-1.9 && distance<19 && valid(near) && !occupied(near)) {
                const link=access(near);
                if(link)gates.push({a,near,distance:link.d,road:link.q});
            }
        }
    }
    function reaches(gate, home) {
        const end = model.segments(home.outline).map(([a, b]) => model.project(gate.near, a, b))
            .sort((a, b) => model.dist(a, gate.near) - model.dist(b, gate.near))[0];
        const length = model.dist(gate.near, end);
        if (length < 0.45 || length > 65) return false;
        for (let i = 1; i < 20; i++) {
            const t = i / 20;
            const p = [gate.near[0] + (end[0] - gate.near[0]) * t, gate.near[1] + (end[1] - gate.near[1]) * t];
            if (!valid(p) || !model.contains(p, ring) || occupied(p)) return false;
        }
        return true;
    }
    for (const gate of gates) gate.homes = group.filter(({ home }) => reaches(gate, home)).length;
    gates.sort((a, b) => b.homes - a.homes || a.distance - b.distance);
    if (!gates.length) {
        for (const { home } of group) yardSummary.push({ id: home.building.id, parcel, reason: "No verified street-facing parcel edge" });
        continue;
    }
    const chosen=group.map(({home})=>gates.find(g=>reaches(g,home)) ??
        model.around(home.outline,ring,gates,p=>valid(p)&&!occupied(p)) ?? gates[0]);
    for (const { home } of group) {
        const tile = at(home.place);
        if(home.shared && yardSummary.some(y=>y.shared===home.shared && y.path)){
            yardSummary.push({id:home.building.id,parcel,fence:ring.every(yardBounds)?true:"visible part",shared:home.shared,path:true});
            continue;
        }
        const path = (a, b) => paved.push({ a, b, length: model.dist(a, b), kind: 3, width: 0.95 });
        const gate=chosen[group.findIndex(member=>member.home===home)];
        const blocked=p=>occupied(p)||eligible.some(r=>distance2(p,r.a,r.b)<r.width*.5+.15);
        const first = tile.mesh.walls.length;
        const ok = model.yard(tile.mesh, ring, gate, home.outline, yardGround, path, used, yardBounds, occupied,blocked,chosen);
        const across = tile.mesh.walls.slice(first).filter(w => tile.z + Math.max(w[1], w[3]) > NORTH).length;
        if(ok && gate.distance>0)path(gate.road,gate.near);
        yardSummary.push({ id: home.building.id, parcel, fence: ring.every(yardBounds) ? true : "visible part", path: ok, shared: home.shared, detour: gate.walk, boundaryPanels: across || undefined });
    }
}

const forest = osm.filter(w => w.tags.natural === "wood" || w.tags.landuse === "forest")
    .map(w=>w.points).filter(r=>r.some(p=>p[1]<NORTH) && r.some(p=>p[1]>SOUTH));
const wooded = (p) => forest.some(ring => model.contains(p, ring));
const modelRows = lookup("models.t").data.toString("utf8").split("\n").map(line => line.split(";"));
const trees = [];
for(const tile of tiles) {
    const near=(a,b)=>distance2([tile.x,tile.z],a,b)<120;
    tile.roads=paved.filter(r=>near(r.a,r.b));
    tile.houses=buildings.filter(h=>model.dist(h.place,[tile.x,tile.z])<150);
}
const buckets=new Map();
function tree(p, name, scale, angle) {
    const nearby=at(p);
    const i=Math.floor(p[0]/4),j=Math.floor(p[1]/4);
    if(p[0]>-205 && p[0]<-140 && rail.lines.some(l=>Math.abs(p[0]-l.x(p[1]))<4.2))return;
    for(let x=i-1;x<=i+1;x++)for(let z=j-1;z<=j+1;z++)if(buckets.get(x+"_"+z)?.some(q=>model.dist(p,q)<3.8))return;
    if (!valid(p) || nearby.roads.some(r => distance2(p, r.a, r.b) < r.width * 0.5 + 2.4) ||
        nearby.houses.some(b => model.dist(b.place, p) < 40 && model.signedDistance(p, b.outline) > -2.4)) return;
    if(!buckets.has(i+"_"+j))buckets.set(i+"_"+j,[]);
    buckets.get(i+"_"+j).push(p);
    const id = modelRows.findIndex(m => m[0] === name);
    if (id < 0 || modelRows[id][7] !== "1") throw new Error("Missing existing tree model " + name);
    const tile = at(p), y = ground(...p);
    (tile.trees ??= []).push({ p, y, id, scale, angle });
    trees.push({ p, id });
    tile.mesh.post(p, 0.26 * scale, y - 0.16, y + Number(modelRows[id][4]) * scale);
    return true;
}
// Individual crowns along the station, located on LGB DOP20 at the visible trunk base where possible.
for (const [e, n, scale] of [[394617.6,5840589.5,0.82],[394611.4,5840588.0,0.74],
    [394629.3,5840569.6,0.59],[394632.9,5840535.3,0.85],[394611.3,5840542.0,1.04],
    [394596.4,5840541.2,0.95],[394638.6,5840567.3,0.74],[394636.8,5840602.2,0.97]]) {
    tree(geo.local(e,n), "linden1", scale, e % 6);
}
require("./trees.cjs").crowns(cache, absolute, ortho, [WEST,SOUTH,EAST,NORTH], tree);

function treeBlocks(tile) {
    const trees = (tile.trees ?? []).sort((a,b) => a.id - b.id);
    const data=[], groups=[], bounds=[];
    for (let start=0; start<trees.length;) {
        const id=trees[start].id, first=data.length, f=modelRows[id];
        let end=start, x0=Infinity, y0=Infinity, z0=Infinity, x1=-Infinity, y1=-Infinity, z1=-Infinity;
        while (end<trees.length && trees[end].id===id) {
            const {p, y, scale, angle}=trees[end++], x=p[0]-tile.x, z=p[1]-tile.z;
            const radius=Number(f[3])*scale, h=Number(f[4])*scale;
            data.push([x,y,z,angle,scale,scale,scale,0.93,0.96,0.89]);
            x0=Math.min(x0,x-radius);x1=Math.max(x1,x+radius);
            y0=Math.min(y0,y-0.2);y1=Math.max(y1,y+h);
            z0=Math.min(z0,z-radius);z1=Math.max(z1,z+radius);
        }
        groups.push(0,id,first,end-start);
        bounds.push(x0,y0,z0,x1,y1,z1);
        start=end;
    }
    const groupBytes=Buffer.alloc(groups.length*4);
    groups.forEach((v,i)=>groupBytes.writeInt32LE(v,i*4));
    put(tile.id+".td",pack.floatPlanes(data,10));
    put(tile.id+".tg",groupBytes);
    put(tile.id+".tb",pack.floats(bounds));
}

function groundMesh(tile, skip) {
    const vertices = [], indices = [], n = 128 / skip + 1;
    for (let j = 0; j < GRID; j += skip) for (let i = 0; i < GRID; i += skip) {
        const x = (tile.ix * 128 + i) * STEP, z = ((tile.iz + 1) * 128 - j) * STEP;
        const sample = j * GRID + i;
        const y = (tile.y[sample] - (tile.f.readInt8(sample) < 0 ? tile.k[sample] : 0)) * 0.001;
        const dx = (ground(x + 0.6, z) - ground(x - 0.6, z)) / 1.2;
        const dz = (ground(x, z + 0.6) - ground(x, z - 0.6)) / 1.2;
        const length = Math.hypot(dx, 1, dz);
        vertices.push([x - tile.x, y, z - tile.z, -127 * dx / length, 127 / length, -127 * dz / length, 0]);
        if (i === 128 || j === 128) continue;
        const a = (j / skip) * n + i / skip, b = a + 1, c = a + n, d = c + 1;
        indices.push(...((i / skip + j / skip) % 2 === 0 ? [a, b, d, a, d, c] : [a, b, c, b, d, c]));
    }
    return pack.mesh(vertices, [indices, [], [], []], true);
}

function wallTexture(size, color) {
    const data = Buffer.alloc(size * size * 3);
    for (let i = 0; i < size * size; i++) for (let c = 0; c < 3; c++) data[i * 3 + c] = color[c];
    return data;
}

function surfaceData(tile) {
    const pixels = SURFACE ** 2, from = tile.ix * TILE, top = (tile.iz + 1) * TILE;
    const mask = Buffer.alloc(pixels * 4), light = Buffer.alloc(pixels * 2), kind = Buffer.alloc(pixels), colors = Buffer.alloc(pixels * 3);
    const local = paved.filter(r => Math.max(r.a[0], r.b[0]) + 13 > from && Math.min(r.a[0], r.b[0]) - 13 < from + TILE &&
        Math.max(r.a[1], r.b[1]) + 13 > top - TILE && Math.min(r.a[1], r.b[1]) - 13 < top);
    const strips = Array.from({length:256},(_,j)=>{
        const z=top-(j+.5)*.6;
        return local.filter(r=> Math.min(r.a[1],r.b[1])-10<z && Math.max(r.a[1],r.b[1])+10>z);
    });
    const palette = [[103, 119, 68], [113, 109, 105], [119, 113, 106], [144, 136, 121], [136, 128, 101]];
    for (let j = 0; j < SURFACE; j++) for (let i = 0; i < SURFACE; i++) {
        const p = [from + (i + 0.5) * 0.6, top - (j + 0.5) * 0.6], offset = j * SURFACE + i;
        const distances = [0, -2.55, -2.55, -2.55, -2.55];
        for (const road of strips[j]) {
            if(p[0]<Math.min(road.a[0],road.b[0])-10||p[0]>Math.max(road.a[0],road.b[0])+10)continue;
            const distance = road.width * 0.5 - distance2(p, road.a, road.b);
            distances[road.kind] = Math.max(distances[road.kind], distance);
        }
        if (p[0] > 185 && p[0] < 264 && p[1] > -962 && p[1] < -901) {
            const distance = Math.min(model.signedDistance(p, model.site.court), -model.signedDistance(p, model.site.island));
            distances[3] = Math.max(distances[3], distance);
        }
        if (tile.iz === Z1 && j < 4) {
            const past = seams.get(tile.ix).kind[i];
            if (past > 0 && past <= 4) distances[past] = Math.max(distances[past], 0.9 - j * 0.40);
        }
        const pavement = [1, 2, 3, 4].find(c => distances[c] > 0) ?? 0;
        const wood = !pavement && wooded(p);
        kind[offset] = wood ? 5 : pavement;
        [1, 3, 4, 2].forEach((c, channel) => mask[offset * 4 + channel] = Math.round(clamp(0.5 + distances[c] / 5, 0, 1) * 255));
        light[offset * 2] = wood ? 196 : 90;
        light[offset * 2 + 1] = 242;
        const photo = ortho(...p);
        for (let c = 0; c < 3; c++) {
            const grain = Math.sin(p[0] * 0.32 + p[1] * 0.44) * 2 + Math.sin(p[1] * 0.16 - p[0] * 0.13) * 3;
            colors[offset * 3 + c] = clamp(Math.round(palette[pavement][c] * (pavement ? 0.82 : 0.42) + photo[c] * (pavement ? 0.18 : 0.58) + grain), 0, 255);
        }
    }
    const base = Buffer.alloc(512 * 512 * 3);
    for (let j = 0; j < 512; j++) for (let i = 0; i < 512; i++) {
        const p = ((j >> 1) * 256 + (i >> 1)) * 3, q = (j * 512 + i) * 3;
        base[q] = colors[p];
        base[q + 1] = colors[p + 1];
        base[q + 2] = colors[p + 2];
    }
    return { kind, mask, light, base, colors };
}

function markings() {
    for (const road of roads.filter(road => road.main)) {
        const { a, b, length } = road;
        for (let start = 2; start < length - 4; start += 10) {
            const end = start + 3.0;
            const from = [a[0] + (b[0] - a[0]) * start / length, a[1] + (b[1] - a[1]) * start / length];
            const to = [a[0] + (b[0] - a[0]) * end / length, a[1] + (b[1] - a[1]) * end / length];
            const tile = at(from);
            if (!tile || tile !== at(to)) continue;
            if (roads.some(r => !r.main && r.drive && distance2(from, r.a, r.b) < 4)) continue;
            const paint = model.strip(from, to, 0.055).map(([x, z]) => [x, ground(x, z) + 0.018, z]);
            tile.mesh.face(paint, [200, 202, 195]);
        }
    }
}
markings();
streetsDetail.edges(roads,at,ground,distance2);

const blocks = [];
const put = (key, data, a = 0) => blocks.push({ key, data, a });
const town=Buffer.from(lookup("limits").data);
town.writeFloatLE(1525,12); // Stiegenweg joins Prenzlauer Straße at z=1512.43.
put("limits", Buffer.concat([town,pack.floats(limits)]));
put("south.esso", pack.floats([...model.site.stop, ...model.site.pumps.flat()]));
const repairs=network.repair(allRoads,lookup,put);
const streets=network.labels(roads,lookup,limits,put);
network.navigation(allRoads,lookup,limits,put);
const trains=rail.trains(put);
console.log("Network",repairs.tiles,"existing tiles repaired",streets.length,"street names",trains);

for (const tile of tiles) {
    const prefix = tile.id + ".";
    put(prefix + "in", pack.floats([tile.x, 0, tile.z, 0]));
    const shell = pack.mesh(tile.mesh.vertices, [tile.mesh.opaque, [], [], [], [], [], []]);
    const farTown = pack.mesh(tile.mesh.vertices, [tile.shell, []]);
    const nearGround = groundMesh(tile, 1);
    const farGround = groundMesh(tile, 8);
    const meshes = [
        [shell, "nv", "ni", "nt", "nb"],
        [farTown, "av", "ai", "at", "ab"],
        [nearGround, "gv", "gi", "gt", "gb"],
        [farGround, "ev", "ei"],
        [pack.mesh([], [[], [], []]), "fv", "fi", "ft", "fb"]
    ];
    for (const [mesh, v, i, t, b] of meshes) {
        put(prefix + v, mesh.data, mesh.length);
        put(prefix + i, mesh.indices, mesh.indices.length / 4);
        if (t) put(prefix + t, mesh.ranges);
        if (b) put(prefix + b, mesh.bounds);
    }
    treeBlocks(tile);
    for (const key of ["od", "og", "ob", "po"]) put(prefix + key, Buffer.alloc(0));
    put(prefix + "sg", pack.floatPlanes(tile.mesh.walls, 8));
    put(prefix + "ci", pack.floatPlanes(tile.mesh.posts, 5));
    put(prefix + "tr", pack.floatPlanes(tile.mesh.roofs, 9));
    const bottom = Math.min(...tile.y), length = tile.y.length, heights = Buffer.alloc(length * 2);
    tile.y.forEach((value, i) => {
        const delta = value - bottom;
        if (delta > 65535) throw new Error("Tile height range exceeds BPK limit");
        heights[i] = delta;
        heights[length + i] = delta >> 8;
    });
    put(prefix + "hh", heights, bottom);
    put(prefix + "hf", tile.f);
    put(prefix + "hk", tile.k);
    const surface = surfaceData(tile);
    put(prefix + "kd", pack.gridBytes(surface.kind, 256, 256));
    put(prefix + "eg", pack.gridBytes(Buffer.alloc(256 ** 2), 256, 256));
    put(prefix + "pb", pack.dxt(512, 8, surface.base));
    put(prefix + "pr", pack.dxt(256, 7, wallTexture(256, [116, 105, 92])));
    put(prefix + "pm", pack.texturePlanes(4, surface.mask));
    put(prefix + "pa", pack.texturePlanes(2, surface.light));
}
require("./cartography.cjs").chart(tiles,blocks,lookup,buildings,rail,[WEST,SOUTH,EAST,NORTH+TILE],put);
const routeStart = [177.7, -403], stop = model.site.stop;
console.log("Esso stop", stop.map(n => n.toFixed(2)).join(", "), "terrain height", ground(...stop).toFixed(2));
console.log("Locations:", JSON.stringify({ routeStart, stop, pumps: model.site.pumps }));
console.log("Buildings:", buildings.length, "single-storey candidates:", homes.length, "paths:", yardSummary.filter(y => y.path).length,
    "unresolved", yardSummary.filter(y => !y.path).length);
pack.save(output, blocks);
fs.writeFileSync(path.join(cache, "south-audit.json"), JSON.stringify({
    boxes: limits, repairs, trains, streets, wiesenpark: buildings.filter(b=>wiesen.isBlock(b.building)).length, buildings: buildings.length, trees: trees.length, skippedFaces: tiles.reduce((n, t) => n + t.mesh.skippedFaces, 0),
    yards: yardSummary, routeStart, stop, roadSurfaces: roads.length
}, null, 2) + "\n");
