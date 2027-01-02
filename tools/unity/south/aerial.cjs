"use strict";

const fs = require("node:fs");
const path = require("node:path");
const zlib = require("node:zlib");

function paeth(a, b, c) {
    const p = a + b - c, x = Math.abs(p - a), y = Math.abs(p - b), z = Math.abs(p - c);
    return x <= y && x <= z ? a : y <= z ? b : c;
}

const { utmAt } = require("./geodata.cjs");

function open(directory) {
    const photos = [393720,394480,395240].map(e => readPhoto(directory,e,5840200,e+760,5840920));
    return (x,z) => {
        const [e,n] = utmAt(x,z);
        if (e<393720 || e>=396000 || n<5840200 || n>=5840920) throw Error("Outside orthophoto: "+[x,z]);
        return photos[Math.floor((e-393720)/760)](e,n);
    };
}
function readPhoto(directory, west, south, east, north) {
    const png = fs.readFileSync(path.join(directory, "dop-"+west+".png"));
    if (!png.subarray(0, 8).equals(Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]))) throw new Error("Missing LGB orthophoto PNG");
    const width = png.readUInt32BE(16), height = png.readUInt32BE(20);
    const channels = png[25] === 2 ? 3 : 4;
    if (png[24] !== 8 || ![2, 6].includes(png[25]) || png[28] !== 0) throw new Error("Unsupported LGB PNG layout");
    const parts = [];
    for (let at = 8; at + 12 <= png.length;) {
        const length = png.readUInt32BE(at);
        if (png.toString("ascii", at + 4, at + 8) === "IDAT") parts.push(png.subarray(at + 8, at + 8 + length));
        at += 12 + length;
    }
    const raw = zlib.inflateSync(Buffer.concat(parts)), stride = width * channels;
    if (raw.length !== (stride + 1) * height) throw new Error("Incomplete orthophoto");
    const image = Buffer.alloc(stride * height);
    for (let row = 0; row < height; row++) {
        const at = row * (stride + 1), type = raw[at], line = row * stride;
        if (type > 4) throw new Error("Bad PNG filter");
        for (let i = 0; i < stride; i++) {
            const a = i >= channels ? image[line + i - channels] : 0;
            const b = row ? image[line + i - stride] : 0;
            const c = row && i >= channels ? image[line + i - stride - channels] : 0;
            const predictor = [0, a, b, (a + b) >> 1, paeth(a, b, c)][type];
            image[line + i] = raw[at + i + 1] + predictor;
        }
    }
    return (x, z) => {
        const i = Math.max(0, Math.min(width - 1, Math.floor((x - west) / (east - west) * width)));
        const j = Math.max(0, Math.min(height - 1, Math.floor((north - z) / (north - south) * height)));
        const from = (j * width + i) * channels;
        return Array.from(image.subarray(from, from + 3));
    };
}

module.exports = { open };
