"use strict";

const fs = require("node:fs");
const path = require("node:path");
const { execFileSync } = require("node:child_process");
const zlib = require("node:zlib");

const ORIGIN = [394395.4716896508, 5841491.284925146];
const DATUM = 62;
const ANGLE = 1.243 * Math.PI / 180, C = Math.cos(ANGLE), S = Math.sin(ANGLE);
const km = [393, 394, 395];

function extract(directory, archive, member) {
    return execFileSync("tar", ["-xOf", path.join(directory, archive), member], { maxBuffer: 80 * 1024 * 1024 });
}

function utm(lat, lon) {
    const a = 6378137, e = 0.00669438002290, k = 0.9996;
    const f = lat * Math.PI / 180;
    const s = Math.sin(f), cos = Math.cos(f), tan = Math.tan(f);
    const n = a / Math.sqrt(1 - e * s * s);
    const t = tan * tan, c = e / (1 - e) * cos * cos;
    const d = (lon - 15) * Math.PI / 180 * cos;
    const meridian = a * (
        (1 - e / 4 - 3 * e ** 2 / 64 - 5 * e ** 3 / 256) * f
        - (3 * e / 8 + 3 * e ** 2 / 32 + 45 * e ** 3 / 1024) * Math.sin(2 * f)
        + (15 * e ** 2 / 256 + 45 * e ** 3 / 1024) * Math.sin(4 * f)
        - 35 * e ** 3 / 3072 * Math.sin(6 * f)
    );
    return [
        500000 + k * n * (d + (1 - t + c) * d ** 3 / 6 + (5 - 18 * t + t * t + 72 * c - 58 * e / (1 - e)) * d ** 5 / 120),
        k * (meridian + n * tan * (d * d / 2 + (5 - t + 9 * c + 4 * c * c) * d ** 4 / 24
            + (61 - 58 * t + t * t + 600 * c - 330 * e / (1 - e)) * d ** 6 / 720))
    ];
}

function local(east, north) {
    const x = east - ORIGIN[0], z = north - ORIGIN[1];
    return [C * x - S * z, S * x + C * z];
}

// DGM, DOP, LoD2, ALKIS and OSM must use the same true-north grid as the old tiles.
function utmAt(x, z) {
    return [ORIGIN[0] + C * x + S * z, ORIGIN[1] - S * x + C * z];
}

function fromLatLon(lat, lon) {
    return local(...utm(lat, lon));
}

function lzw(bytes, length) {
    const output = Buffer.alloc(length);
    let at = 0, bit = 0, size = 9, next = 258, previous = null;
    const table = Array.from({ length: 256 }, (_, i) => Buffer.from([i]));
    while (bit + size <= bytes.length * 8) {
        let code = 0;
        for (let i = 0; i < size; i++, bit++) code = code * 2 + ((bytes[bit >> 3] >> (7 - (bit & 7))) & 1);
        if (code === 256) {
            size = 9;
            next = 258;
            previous = null;
            continue;
        }
        if (code === 257) break;
        const word = code < next ? table[code] : code === next && previous ? Buffer.concat([previous, previous.subarray(0, 1)]) : null;
        if (!word || at + word.length > length) throw new Error("Invalid LGB TIFF LZW strip");
        word.copy(output, at);
        at += word.length;
        if (previous && next < 4096) {
            table[next++] = Buffer.concat([previous, word.subarray(0, 1)]);
            if (next === (1 << size) - 1 && size < 12) size++;
        }
        previous = word;
    }
    if (at !== length) throw new Error("Incomplete LGB TIFF strip");
    return output;
}

function readTile(directory, east, sourceName) {
    const name = sourceName+"_33" + east + "-5840";
    const source = extract(directory, name + ".zip", name + ".tif");
    if (source.toString("ascii", 0, 2) !== "II" || source.readUInt16LE(2) !== 42) throw new Error("Expected little-endian LGB GeoTIFF");
    const directoryOffset = source.readUInt32LE(4);
    const tags = new Map();
    for (let i = 0; i < source.readUInt16LE(directoryOffset); i++) {
        const at = directoryOffset + 2 + i * 12;
        const size = { 3: 2, 4: 4, 12: 8 }[source.readUInt16LE(at + 2)];
        const count = source.readUInt32LE(at + 4);
        if (!size) continue;
        const offset = count * size > 4 ? source.readUInt32LE(at + 8) : at + 8;
        const method = { 2: "readUInt16LE", 4: "readUInt32LE", 8: "readDoubleLE" }[size];
        tags.set(source.readUInt16LE(at), Array.from({ length: count }, (_, n) => source[method](offset + n * size)));
    }
    const value = tag => tags.get(tag)[0];
    const width = value(256), height = value(257), rows = value(278), compression = value(259);
    if (value(258) !== 32 || value(339) !== 3 || ![5, 8, 32946].includes(compression)) throw new Error("Unexpected LGB elevation storage");
    const grid = new Float32Array(width * height);
    const offsets = tags.get(273), sizes = tags.get(279), predictor = value(317);
    for (let strip = 0; strip < offsets.length; strip++) {
        const count = Math.min(rows, height - strip * rows);
        const packed = source.subarray(offsets[strip], offsets[strip] + sizes[strip]);
        const data = compression === 5 ? lzw(packed, width * count * 4) : zlib.inflateSync(packed);
        for (let row = 0; row < count; row++) {
            const start = row * width * 4;
            if (predictor === 2) {
                for (let col = 1; col < width; col++) {
                    const at = start + col * 4;
                    data.writeUInt32LE((data.readUInt32LE(at) + data.readUInt32LE(at - 4)) >>> 0, at);
                }
            } else if (predictor !== 1) throw new Error("Unsupported TIFF predictor " + predictor);
            for (let col = 0; col < width; col++) grid[(strip * rows + row) * width + col] = data.readFloatLE(start + col * 4);
        }
    }
    const scale = tags.get(33550), tie = tags.get(33922);
    return { width, height, grid, scale, tie };
}

function readHeights(directory, sourceName="dgm") {
    const tiles = km.map(e => readTile(directory, e, sourceName));
    const { width, height, scale, tie } = tiles[0];
    for (const [i,t] of tiles.entries()) {
        if (width !== t.width || height !== t.height || t.tie[3] !== tie[3] + i*width*scale[0] ||
            t.tie[4] !== tie[4] || t.scale[0] !== scale[0] || t.scale[1] !== scale[1]) throw Error("Inconsistent DGM grid");
    }
    const value = (i,j) => tiles[Math.floor(i/width)].grid[j*width+i%width];
    return (x,z) => {
        const [e,n] = utmAt(x,z);
        const u=(e-tie[3])/scale[0]-0.5, v=(tie[4]-n)/scale[1]-0.5, i=Math.floor(u), j=Math.floor(v);
        if (i<0 || j<0 || i+1>=width*tiles.length || j+1>=height) throw Error("Missing DGM at "+[x,z]);
        const du=u-i, dv=v-j, a=value(i,j), b=value(i+1,j), c=value(i,j+1), d=value(i+1,j+1);
        if (![a,b,c,d].every(y=>y>45 && y<145)) {
            if(sourceName==="bdom")return NaN;
            throw Error("Invalid DGM at "+[x,z]);
        }
        return (a+(b-a)*du)*(1-dv)+(c+(d-c)*du)*dv-DATUM;
    };
}

function rings(xml, dimension) {
    return Array.from(xml.matchAll(/<gml:posList\b[^>]*>([^<]+)<\/gml:posList>/g), match => {
        const values = match[1].trim().split(/\s+/).map(Number);
        const points = [];
        for (let i = 0; i < values.length - dimension; i += dimension) {
            const [x, z] = local(values[i], values[i + 1]);
            points.push(dimension === 2 ? [x, z] : [x, values[i + 2] - DATUM, z]);
        }
        return points;
    }).filter(ring => ring.length >= 3);
}

function readBuildings(directory) {
    const xml = km.map(e => extract(directory, "lod2-33"+e+"-5840.zip", "lod2_33"+e+"-5840_geb.gml").toString("utf8")).join("\n");
    return Array.from(xml.matchAll(/<bldg:Building\b[^>]*gml:id="([^"]+)"[^>]*>([\s\S]*?)<\/bldg:Building>/g), match => {
        const id = match[1], body = match[2], faces = [];
        for (const surface of body.matchAll(/<bldg:(RoofSurface|WallSurface|GroundSurface)\b[^>]*>([\s\S]*?)<\/bldg:\1>/g)) {
            for (const polygon of surface[2].matchAll(/<gml:Polygon\b[^>]*>([\s\S]*?)<\/gml:Polygon>/g)) {
                const [outer, ...holes] = rings(polygon[1], 3);
                // East, north, elevation -> x, y, z swaps two axes and reverses winding.
                if (outer) faces.push({kind:surface[1],outer:outer.reverse(),holes:holes.map(h=>h.reverse())});
            }
        }
        const use = body.match(/<bldg:function>([^<]+)/)?.[1];
        const storeys = Number(body.match(/<bldg:storeysAboveGround>([^<]+)/)?.[1] ?? 0);
        const height = Number(body.match(/<bldg:measuredHeight\b[^>]*>([^<]+)/)?.[1] ?? 0);
        return { id, use, height, storeys, faces };
    }).filter(building => building.faces.some(face => face.kind === "GroundSurface"));
}

function readParcels(directory) {
    const xml = fs.readFileSync(path.join(directory, "parcels.gml"), "utf8");
    return Array.from(xml.matchAll(/<CadastralParcel\b[^>]*gml:id="([^"]+)"[^>]*>([\s\S]*?)<\/CadastralParcel>/g), match => {
        const outer = Array.from(match[2].matchAll(/<gml:exterior>([\s\S]*?)<\/gml:exterior>/g)).flatMap(exterior => rings(exterior[1], 2));
        const holes = Array.from(match[2].matchAll(/<gml:interior>([\s\S]*?)<\/gml:interior>/g)).flatMap(interior => rings(interior[1], 2));
        return { id: match[1], outer, holes };
    }).filter(parcel => parcel.outer.length);
}

function readOsm(directory) {
    const elements = JSON.parse(fs.readFileSync(path.join(directory, "osm.json"), "utf8")).elements;
    const nodes = new Map(elements.filter(n => n.type === "node").map(n => [n.id, fromLatLon(n.lat, n.lon)]));
    return elements.filter(e => e.type === "way" && e.tags && e.nodes.every(n => nodes.has(n)))
        .map(w => ({ id: w.id, tags: w.tags, points: w.nodes.map(n => nodes.get(n)) }));
}

module.exports = { local, utmAt, ANGLE, fromLatLon, readHeights, readBuildings, readParcels, readOsm };
