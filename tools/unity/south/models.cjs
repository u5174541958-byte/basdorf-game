"use strict";

const { local, ANGLE } = require("./geodata.cjs");

const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
const lerp = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
const center = points => points.reduce((q, p) => [q[0] + p[0] / points.length, q[1] + p[1] / points.length], [0, 0]);
const area = ring => ring.reduce((s, p, i) => {
    const q = ring[(i + 1) % ring.length];
    return s + p[0] * q[1] - p[1] * q[0];
}, 0) * 0.5;
const cross = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
const project = (p, a, b) => {
    const x = b[0] - a[0], z = b[1] - a[1];
    return lerp(a, b, Math.max(0, Math.min(1, ((p[0] - a[0]) * x + (p[1] - a[1]) * z) / (x * x + z * z || 1))));
};

function contains(p, ring) {
    let inside = false;
    for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
        const a = ring[i], b = ring[j];
        if ((a[1] > p[1]) !== (b[1] > p[1]) &&
            p[0] < a[0] + (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1])) inside = !inside;
    }
    return inside;
}

function segments(points) {
    return points.map((a, i) => [a, points[(i + 1) % points.length]]);
}

function signedDistance(p, ring) {
    const distance = Math.min(...segments(ring).map(([a, b]) => dist(p, project(p, a, b))));
    return contains(p, ring) ? distance : -distance;
}

function normal(ring) {
    let x = 0, y = 0, z = 0;
    for (let i = 0; i < ring.length; i++) {
        const a = ring[i], b = ring[(i + 1) % ring.length];
        x += (a[1] - b[1]) * (a[2] + b[2]);
        y += (a[2] - b[2]) * (a[0] + b[0]);
        z += (a[0] - b[0]) * (a[1] + b[1]);
    }
    const length = Math.hypot(x, y, z) || 1;
    return [x / length, y / length, z / length];
}

function triangles(ring, n) {
    const axis = n.map(Math.abs).indexOf(Math.max(...n.map(Math.abs)));
    const shape = ring.map(p => p.filter((_, i) => i !== axis));
    const direction = Math.sign(area(shape));
    if (!direction) return [];
    const polygon = shape.map((_, i) => i);
    const output = [];
    while (polygon.length > 3) {
        let ear = -1;
        for (let i = 0; i < polygon.length; i++) {
            const a = polygon[(i + polygon.length - 1) % polygon.length], b = polygon[i], c = polygon[(i + 1) % polygon.length];
            const A = shape[a], B = shape[b], C = shape[c];
            const turn = cross(A, B, C) * direction;
            if (Math.abs(turn) < 1e-8) {
                ear = i;
                break;
            }
            if (turn < 0 || polygon.some(j => j !== a && j !== b && j !== c &&
                cross(A, B, shape[j]) * direction > 1e-8 && cross(B, C, shape[j]) * direction > 1e-8 &&
                cross(C, A, shape[j]) * direction > 1e-8)) continue;
            output.push([a, b, c]);
            ear = i;
            break;
        }
        if (ear < 0) return [];
        polygon.splice(ear, 1);
    }
    if (polygon.length === 3 && Math.abs(cross(...polygon.map(i => shape[i]))) > 1e-8) output.push([...polygon]);
    return output;
}

class Geometry {
    constructor(x, z) {
        this.x = x;
        this.z = z;
        this.vertices = [];
        this.opaque = [];
        this.walls = [];
        this.posts = [];
        this.roofs = [];
        this.skippedFaces = 0;
    }

    face(ring, color, material = 190, collidableRoof = false) {
        const n = normal(ring);
        const indices = triangles(ring, n);
        if (!indices.length) {
            this.skippedFaces++;
            return;
        }
        const offset = this.vertices.length;
        for (const [x, y, z] of ring) {
            this.vertices.push([x - this.x, y, z - this.z, ...n.map(a => Math.round(a * 127)), material, 0, 0, ...color, 255]);
        }
        for (const triangle of indices) {
            for (const i of triangle) this.opaque.push(offset + i);
            if (collidableRoof && n[1] > 0.1) {
                const [a, b, c] = triangle.map(i => ring[i]);
                this.roofs.push([a[0] - this.x, a[1], a[2] - this.z, b[0] - this.x, b[2] - this.z,
                    c[0] - this.x, c[2] - this.z, -n[0] / n[1], -n[2] / n[1]]);
            }
        }
    }

    box(ring, bottom, top, color, material = 190) {
        const r = area(ring) > 0 ? [...ring].reverse() : ring;
        const low = r.map(([x, z], i) => [x, typeof bottom === "function" ? bottom(x, z, i) : bottom, z]);
        const high = r.map(([x, z], i) => [x, typeof top === "function" ? top(x, z, i) : top, z]);
        this.face(high, color, material);
        this.face([...low].reverse(), color, material);
        for (let i = 0; i < r.length; i++) {
            const j = (i + 1) % r.length;
            this.face([low[i], low[j], high[j], high[i]], color, material);
        }
    }

    wall(a, b, low, topA, topB = topA) {
        this.walls.push([a[0] - this.x, a[1] - this.z, b[0] - this.x, b[1] - this.z, low, topA, topB, 0]);
    }

    post(p, radius, bottom, top) {
        this.posts.push([p[0] - this.x, p[1] - this.z, radius, bottom, top]);
    }
}

function rectangle(p, width, length, angle = 0) {
    const c = Math.cos(angle), s = Math.sin(angle);
    return [[-width, -length], [-width, length], [width, length], [width, -length]]
        .map(([x, z]) => [p[0] + c * x - s * z, p[1] + s * x + c * z]);
}

function strip(a, b, width) {
    const d = dist(a, b);
    if (d < 0.001) throw new Error("Zero-length strip");
    const dx = (b[1] - a[1]) * width / d, dz = (a[0] - b[0]) * width / d;
    return [[a[0] + dx, a[1] + dz], [a[0] - dx, a[1] - dz], [b[0] - dx, b[1] - dz], [b[0] + dx, b[1] + dz]];
}

function buildingShape(geometry, building, ortho, wiesen) {
    const seed = [...building.id].reduce((n, c) => (n * 31 + c.charCodeAt(0)) >>> 0, 0);
    const station = building.id === "DEBBAL600000clWx";
    const walls = [[185, 172, 153], [204, 198, 180], [188, 169, 147], [173, 165, 153]];
    const roofs = [[105, 71, 61], [109, 101, 94], [91, 83, 80], [133, 86, 70]];
    // Sample the interior of the surveyed footprint, suppress dark shadows and green crowns.
    const fp = building.faces.find(f=>f.kind==="GroundSurface").outer.map(p=>[p[0],p[2]]);
    const mid = center(fp), samples=[];
    for(const q of fp)for(const d of [.20,.45,.68]){
        const p=lerp(mid,q,d);
        if(!contains(p,fp))continue;
        const c=ortho(...p);
        if(Math.max(...c)>45 && c[1]<=Math.max(c[0],c[2])*1.1)samples.push(c);
    }
    const cover=samples.length<3?roofs[seed%roofs.length]:[0,1,2].map(i=>{
        const values=samples.map(c=>c[i]).sort((a,b)=>a-b);
        return Math.round(values[Math.floor(values.length*.55)]*.85+15);
    });
    for (const face of building.faces) {
        if (face.kind === "GroundSurface" || face.holes.length) continue;
        const roof = face.kind === "RoofSurface";
        const color = station ? roof ? [187, 185, 174] : [193, 184, 164] : roof ? cover : wiesen ? [213,209,199] : walls[seed % walls.length];
        geometry.face(face.outer, color, station || wiesen || roof ? 190 : 0, roof);
        if (roof) continue;
        const n = normal(face.outer);
        if (Math.abs(n[1]) > 0.1) continue;
        const y0 = Math.min(...face.outer.map(p => p[1])), y1 = Math.max(...face.outer.map(p => p[1]));
        const edges = face.outer.map((p, i) => [p, face.outer[(i + 1) % face.outer.length]])
            .filter(([a, b]) => Math.max(a[1], b[1]) < y0 + 0.08 && dist([a[0], a[2]], [b[0], b[2]]) > 0.1);
        for (const [a, b] of edges) geometry.wall([a[0], a[2]], [b[0], b[2]], y0 - 0.2, y1);
    }
}

// When a garage blocks a straight path, find a walk entirely inside this parcel.
// No crossing a neighbour's land. A half-metre lattice is used only for the blocked cases.
function around(house,ring,gates,clear){
    const x0=Math.min(...ring.map(p=>p[0])),z0=Math.min(...ring.map(p=>p[1]));
    const cells=new Map(), queue=[];
    function point(i,j){return [x0+i*.5,z0+j*.5];}
    function enter(i,j,parent,gate){
        const id=i+","+j;
        if(cells.has(id))return;
        const p=point(i,j);
        cells.set(id,null);
        if(!contains(p,ring)||!clear(p))return;
        const item={i,j,p,parent,gate};
        cells.set(id,item);
        queue.push(item);
    }
    for(const gate of gates)for(let di=-1;di<=1;di++)for(let dj=-1;dj<=1;dj++)
        enter(Math.round(2*(gate.near[0]-x0))+di,Math.round(2*(gate.near[1]-z0))+dj,null,gate);
    function visible(a,b){
        const steps=Math.ceil(dist(a,b)/.16);
        for(let i=1;i<steps;i++){
            const p=lerp(a,b,i/steps);
            if(!clear(p)||!contains(p,ring))return false;
        }
        return true;
    }
    for(let k=0;k<queue.length;k++){
        let cell=queue[k];
        const {p,i,j,gate}=cell;
        for(const [a,b] of segments(house)){
            const end=project(p,a,b);
            if(dist(p,end)>.8 || !visible(p,end))continue;
            const walk=[end];
            while(cell){
                if(!visible(cell.p,walk.at(-1)))return null;
                if(!visible(cell.parent?.p??gate.near,walk.at(-1)))walk.push(cell.p);
                cell=cell.parent;
            }
            if(visible(gate.near,walk.at(-1)))return {...gate,walk:walk.reverse()};
        }
        for(const [u,v] of [[-1,0],[1,0],[0,-1],[0,1]])enter(i+u,j+v,cell,gate);
    }
    return null;
}

function yard(geometry, ring, gate, house, ground, addPath, used, owns, occupied, blocked, chosen) {
    const outward = area(ring) > 0 ? 1 : -1;
    const [x,z]=center(house), birken=x>120&&x<195&&z< -630&&z> -840;
    const wood = birken ? x<140-(z+648)*.155 ? [101,69,55] : [75,79,73] : [124,112,94];
    const metal = [79, 84, 78];
    const gateHalf = 0.66;
    for (const [a, b] of segments(ring)) {
        const length = dist(a, b);
        if (length < 0.18) continue;
        const key = [a, b].map(p => p.map(n => Math.round(n * 10)).join(",")).sort().join("/");
        if (used.has(key)) continue;
        used.add(key);
        const gaps=[...new Set(chosen.filter(g=>g.a===a).map(g=>dist(a,g.near)))].sort((a,b)=>a-b);
        const portions=[];
        let cursor=0;
        for(const offset of gaps){
            if(offset-gateHalf>cursor)portions.push([cursor,offset-gateHalf]);
            cursor=offset+gateHalf;
        }
        if(length>cursor)portions.push([cursor,length]);
        const dx = (b[1] - a[1]) / length * 0.10 * outward;
        const dz = (a[0] - b[0]) / length * 0.10 * outward;
        const point = t => {
            const p = lerp(a, b, t / length);
            return [p[0] - dx, p[1] - dz];
        };
        for (const [start, end] of portions) {
            const steps = Math.max(1, Math.ceil((end - start) / 2.4));
            for (let i = 0; i < steps; i++) {
                const from = point(start + (end - start) * i / steps);
                const to = point(start + (end - start) * (i + 1) / steps);
                if (dist(from, to) < 0.15 || !owns(from) || !owns(to)) continue;
                if ([0, 0.25, 0.5, 0.75, 1].some(t => blocked(lerp(from, to, t)))) continue;
                const y = ([x, z]) => ground(x, z);
                const ya = y(from), yb = y(to);
                for (const h of [0.29, 0.88]) {
                    geometry.box(strip(from, to, 0.022), (x, z) => y(project([x, z], from, to)) + h,
                        (x, z) => y(project([x, z], from, to)) + h + 0.055, wood);
                }
                const posts = Math.max(2, Math.ceil(dist(from,to)/(birken ? .15 : .29)));
                for (let j = 0; j < posts; j++) {
                    const p = lerp(from, to, j / posts), height = y(p), wide = j === 0;
                    geometry.box(rectangle(p, wide ? 0.051 : 0.024, wide ? 0.051 : 0.024), height + (wide ? 0 : 0.18), height + (wide ? 1.10 : 1.01),
                        wide ? metal : wood);
                }
                geometry.wall(from, to, Math.min(ya, yb) - 0.015, ya + 1.04, yb + 1.04);
            }
        }
    }
    if(gate.walk){
        let start=gate.near;
        for(const end of gate.walk){
            if(dist(start,end)>.01)addPath(start,end);
            start=end;
        }
        return true;
    }
    const doorstep = segments(house).map(([a, b]) => project(gate.near, a, b)).sort((a, b) => dist(a, gate.near) - dist(b, gate.near))[0];
    const d = dist(gate.near, doorstep);
    if (d < 0.45 || d > 65) return false;
    for (let j = 1; j < 20; j++) {
        const p = lerp(gate.near, doorstep, j / 20);
        if (!contains(p, ring) || occupied(p)) return false;
    }
    addPath(gate.near, doorstep);
    const b = lerp(gate.near, doorstep, 0.19);
    const bin = [b[0] + (doorstep[1] - gate.near[1]) / d, b[1] - (doorstep[0] - gate.near[0]) / d];
    if (contains(bin, ring) && owns(bin) && !blocked(bin) && rectangle(bin,.36,.36).every(p=>contains(p,ring)&&!blocked(p))) {
        const y = ground(...bin);
        geometry.box(rectangle(bin, 0.26, 0.28), y + 0.05, y + 1.02, [75, 85, 72]);
        geometry.box(rectangle(bin, 0.28, 0.30), y + 1.02, y + 1.09, [48, 62, 52]);
        geometry.post(bin, 0.28, y, y + 1.04);
    }
    return true;
}

const site = {
    canopy: [[394600.1, 5840563.3], [394619.0, 5840565.0], [394620.7, 5840550.0], [394601.7, 5840547.7]].map(p => local(...p)),
    court: [[394585, 5840575.5], [394614, 5840580], [394628, 5840584], [394628, 5840544], [394633, 5840538],
        [394616, 5840536], [394584, 5840543], [394569, 5840565]].map(p => local(...p)),
    island: [[394621.2, 5840569.7], [394624.8, 5840571.1], [394627.2, 5840568], [394628.3, 5840551],
        [394626.2, 5840546.4], [394622.7, 5840547.6]].map(p => local(...p)),
    sign: local(394623.7, 5840562.6),
    stop: local(394615.9, 5840555.0),
    pumps: [[394604.6, 5840551.3], [394615.4, 5840552.4], [394603.8, 5840559.5], [394614.4, 5840560.5]].map(p => local(...p))
};

const lettering = {
    E: ["1111", "1000", "1110", "1000", "1111"],
    S: ["1111", "1000", "1111", "0001", "1111"],
    O: ["0110", "1001", "1001", "1001", "0110"]
};

function letters(geometry, a, b, y, scale, color) {
    const meters = dist(a, b);
    const slots = 21;
    const width = slots * scale;
    const delta = Math.min(0.45, (meters - width) / 2);
    const at = n => lerp(b, a, (delta + n * scale) / meters);
    for (const [l, c] of [..."ESSO"].entries()) {
        for (const [row, strokes] of lettering[c].entries()) for (let j = 0; j < strokes.length; j++) {
            if (strokes[j] !== "1") continue;
            const p = at(l * 5 + j), q = at(l * 5 + j + 1);
            const top = y + (5 - row) * scale, bottom = top - scale;
            const face = [[q[0], bottom, q[1]], [p[0], bottom, p[1]], [p[0], top, p[1]], [q[0], top, q[1]]];
            geometry.face(face, color);
        }
    }
}

function badge(geometry, centerPoint, angle, side, height, blue, cream, red) {
    function oval(offset, horizontal, vertical, color) {
        const x = centerPoint[0] + side * offset * Math.cos(angle);
        const z = centerPoint[1] + side * offset * Math.sin(angle);
        const ring = Array.from({ length: 28 }, (_, i) => {
            const t = i * Math.PI * 2 / 28;
            const u = side * Math.cos(t) * horizontal;
            return [x + Math.sin(angle) * u, height + Math.sin(t) * vertical, z - Math.cos(angle) * u];
        });
        geometry.face(ring, color);
    }
    oval(0.295, 0.73, 0.43, blue);
    oval(0.299, 0.63, 0.34, cream);
    const q = rectangle(centerPoint, 0.305, 0.72, angle);
    const [a, b] = side < 0 ? [q[0], q[1]] : [q[2], q[3]];
    letters(geometry, a, b, height - 0.128, 0.050, red);
}

function station(geometry, ground) {
    const red = [193, 26, 38], cream = [222, 220, 210], blue = [36, 67, 117];
    const base = ground(...center(site.canopy)), bottom = base + 4.45, top = base + 5.17;
    geometry.box(site.canopy, bottom, top, cream);
    for (const [a, b] of segments(site.canopy)) {
        const length = dist(a, b), direction = area(site.canopy) < 0 ? 1 : -1;
        const dx = -(b[1] - a[1]) / length * direction, dz = (b[0] - a[0]) / length * direction;
        const p = [a[0] + dx * 0.018, a[1] + dz * 0.018], q = [b[0] + dx * 0.018, b[1] + dz * 0.018];
        const collar = [[p[0], bottom + 0.08, p[1]], [q[0], bottom + 0.08, q[1]], [q[0], top - 0.07, q[1]], [p[0], top - 0.07, p[1]]];
        if (direction !== 1) collar.reverse();
        geometry.face(collar, red);
        const s = [p[0] + dx * 0.004, p[1] + dz * 0.004], t = [q[0] + dx * 0.004, q[1] + dz * 0.004];
        letters(geometry, ...(direction === 1 ? [s, t] : [t, s]), bottom + 0.18, 0.072, cream);
    }
    const angle = 0.103 + ANGLE;
    const [nw, ne, se, sw] = site.canopy;
    for (const n of [0.19, 0.39, 0.59, 0.79]) {
        const west = lerp(nw, sw, n), east = lerp(ne, se, n);
        geometry.box(strip(lerp(west, east, 0.035), lerp(west, east, 0.965), 0.037), bottom - 0.048, bottom, [168, 169, 169]);
        for (const u of [0.17, 0.43, 0.74]) {
            const fixture = lerp(west, east, u);
            geometry.box(rectangle(fixture, 0.28, 0.10, angle), bottom - 0.089, bottom - 0.048, [239, 230, 205]);
        }
    }
    for (const p of site.pumps) {
        const y = ground(...p);
        geometry.box(rectangle(p, 0.77, 1.40, angle), y - 0.08, y + 0.12, [99, 99, 91]);
        const column = [p[0] - 0.48, p[1] + 0.46];
        geometry.box(rectangle(column, 0.27, 0.27, angle), y, bottom, cream);
        geometry.post(column, 0.34, y, bottom);
        const pump = [p[0] + 0.24, p[1] - 0.37];
        geometry.box(rectangle(pump, 0.43, 0.27, angle), y + 0.11, y + 1.62, blue);
        geometry.box(rectangle(pump, 0.46, 0.29, angle), y + 1.29, y + 1.50, [37, 39, 43]);
        geometry.box(rectangle(pump, 0.47, 0.30, angle), y + 1.52, y + 1.68, cream);
        geometry.post(pump, 0.48, y, y + 1.67);
        const arch = [p[0] + 0.63, p[1] - 0.75];
        geometry.box(rectangle(arch, 0.083, 0.128, angle), y + 0.15, y + 2.12, red);
        geometry.box(rectangle([arch[0] - 0.38, arch[1] + 0.10], 0.43, 0.126, angle), y + 1.98, y + 2.16, red);
    }
    const sign = site.sign, y = ground(...sign);
    const board = rectangle(sign, 0.28, 0.86, angle);
    geometry.box(rectangle([sign[0], sign[1] - 0.58], 0.14, 0.13, angle), y, y + 6.05, cream);
    geometry.box(board, y + 1.45, y + 6.05, cream);
    for (let i = 0; i < 7; i++) {
        geometry.box(rectangle(sign, 0.291, 0.78, angle), y + 1.85 + i * 0.425, y + 2.22 + i * 0.425, blue);
    }
    geometry.box(rectangle(sign, 0.291, 0.78, angle), y + 1.58, y + 1.84, red);
    badge(geometry, sign, angle, -1, y + 5.39, blue, cream, red);
    badge(geometry, sign, angle, 1, y + 5.39, blue, cream, red);
    geometry.post(sign, 0.26, y, y + 5.8);

    // Glass and fascia in front of the surveyed shop walls.
    const a = [227.94,-938.99], b = [225.78,-924.04];
    const floor = ground(...a);
    for (let i = 0; i < 7; i++) {
        const p = lerp(a, b, (i + 0.08) / 7), q = lerp(a, b, (i + 0.95) / 7);
        geometry.box(strip(p, q, 0.052), floor + (i === 3 ? 0.04 : 0.44), floor + 2.48, [62, 77, 80]);
    }
    geometry.box(strip(a, b, 0.10), floor + 2.49, floor + 3.13, [223, 153, 43]);
    for(let i=0;i<8;i++){
        const p=lerp(a,b,i/7);
        geometry.box(rectangle(p,.085,.064,angle),floor,floor+2.52,[63,65,66]);
    }
}

module.exports = { around, normal, lerp, Geometry, buildingShape, yard, station, site, center, dist, contains, signedDistance, project, segments, strip, area };
