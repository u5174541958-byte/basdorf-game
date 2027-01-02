"use strict";

const fs = require("node:fs");
const path = require("node:path");
const zlib = require("node:zlib");

function open(directory, includeSouth = false) {
    const entries = new Map();
    for (const name of fs.readdirSync(directory).filter(name => name.endsWith(".bpk") && (includeSouth || name !== "z_south.bpk")).sort()) {
        const file = path.join(directory, name);
        const fd = fs.openSync(file, "r");
        try {
            const header = Buffer.alloc(12);
            fs.readSync(fd, header);
            if (header.toString("ascii", 0, 4) !== "BPK1") throw new Error("Invalid BPK: " + name);
            const table = Buffer.alloc(header.readInt32LE(8) * 60);
            fs.readSync(fd, table);
            for (let p = 0; p < table.length; p += 60) {
                const key = table.toString("ascii", p, p + 24).split("\0")[0];
                entries.set(key, {
                    file, size: table.readUInt32LE(p + 28), at: Number(table.readBigUInt64LE(p + 32)),
                    gzip: table.readUInt32LE(p + 40), a: table.readInt32LE(p + 44)
                });
            }
        } finally {
            fs.closeSync(fd);
        }
    }
    return name => {
        const entry = entries.get(name);
        if (!entry) throw new Error("Missing BPK block " + name);
        const fd = fs.openSync(entry.file, "r");
        const packed = Buffer.alloc(entry.size);
        try {
            if (fs.readSync(fd, packed, 0, packed.length, entry.at) !== packed.length) throw new Error("Truncated block " + name);
        } finally {
            fs.closeSync(fd);
        }
        return { a: entry.a, data: entry.gzip ? zlib.inflateRawSync(packed) : packed };
    };
}

function save(file, entries) {
    const header = Buffer.alloc(12 + entries.length * 60);
    header.write("BPK1", 0);
    header.writeInt32LE(1, 4);
    header.writeInt32LE(entries.length, 8);
    let at = header.length;
    const blocks = entries.map(({ key, data, a = 0 }, i) => {
        if (key.length > 23) throw new Error("BPK key too long: " + key);
        const zip = zlib.deflateRawSync(data, { level: 8 });
        const compressed = zip.length < data.length;
        const output = compressed ? zip : data;
        const p = 12 + i * 60;
        header.write(key, p, 24, "ascii");
        header.writeUInt32LE(data.length, p + 24);
        header.writeUInt32LE(output.length, p + 28);
        header.writeBigUInt64LE(BigInt(at), p + 32);
        header.writeUInt32LE(Number(compressed), p + 40);
        header.writeInt32LE(a, p + 44);
        at += output.length;
        return output;
    });
    fs.writeFileSync(file, Buffer.concat([header, ...blocks], at));
}

function floats(values) {
    const output = Buffer.alloc(values.length * 4);
    values.forEach((v, i) => output.writeFloatLE(v, i * 4));
    return output;
}

function floatPlanes(rows, count) {
    const output = Buffer.alloc(rows.length * count * 4), four = Buffer.alloc(4);
    for (let column = 0; column < count; column++) {
        for (let i = 0; i < rows.length; i++) {
            four.writeFloatLE(rows[i][column]);
            for (let byte = 0; byte < 4; byte++) output[byte * rows.length * count + column * rows.length + i] = four[byte];
        }
    }
    return output;
}

function gridPredict(data, width, height, output, at = 0, channels = 1, channel = 0) {
    for (let y = 0; y < height; y++) {
        for (let x = 0; x < width; x++) {
            const i = y * width + x;
            const t = (a, b) => a < 0 || b < 0 ? 0 : data[(b * width + a) * channels + channel];
            output[at + i] = t(x, y) - t(x - 1, y) - t(x, y - 1) + t(x - 1, y - 1);
        }
    }
    return output;
}

function gridBytes(data, width, height) {
    return gridPredict(data, width, height, Buffer.alloc(width * height));
}

function gridUnpack(data, width) {
    const output = Buffer.alloc(data.length);
    for (let i = 0; i < data.length; i++) {
        const l = Boolean(i % width), u = i >= width;
        output[i] = data[i] + (l ? output[i - 1] : 0) + (u ? output[i - width] : 0) - (l && u ? output[i - width - 1] : 0);
    }
    return output;
}

function levels(size, count, channels, first) {
    const choices = [first];
    for (let n = 1; n < count; n++) {
        const previous = choices[n - 1], width = size >> n, double = width * 2;
        const output = Buffer.alloc(width * width * channels);
        for (let y = 0; y < width; y++) for (let x = 0; x < width; x++) for (let c = 0; c < channels; c++) {
            const at = (y * 2 * double + x * 2) * channels + c;
            output[(y * width + x) * channels + c] = Math.round(
                (previous[at] + previous[at + channels] + previous[at + double * channels] + previous[at + (double + 1) * channels]) * 0.25
            );
        }
        choices.push(output);
    }
    return choices;
}

function texturePlanes(channels, first) {
    const choices = levels(256, 9, channels, first);
    const output = Buffer.alloc(choices.reduce((length, level) => length + level.length, 0));
    let offset = 0;
    for (let l = 0; l < choices.length; l++) {
        const width = 256 >> l;
        for (let c = 0; c < channels; c++) {
            gridPredict(choices[l], width, width, output, offset, channels, c);
            offset += width * width;
        }
    }
    return output;
}

function dxt(size, count, base) {
    const choices = levels(size, count, 3, base);
    const output = Buffer.alloc(choices.reduce((length, level, i) => length + Math.ceil((size >> i) / 4) ** 2 * 8, 0));
    let at = 0;
    for (let mip = 0; mip < count; mip++) {
        const width = size >> mip, image = choices[mip];
        for (let y = 0; y < width; y += 4) for (let x = 0; x < width; x += 4) {
            let r = 0, g = 0, b = 0, n = 0;
            for (let j = y; j < Math.min(y + 4, width); j++) for (let i = x; i < Math.min(x + 4, width); i++) {
                const p = (j * width + i) * 3;
                r += image[p];
                g += image[p + 1];
                b += image[p + 2];
                n++;
            }
            const c = Math.round(r / n * 31 / 255) << 11 | Math.round(g / n * 63 / 255) << 5 | Math.round(b / n * 31 / 255);
            output.writeUInt16LE(c, at);
            output.writeUInt16LE(c, at + 2);
            at += 8;
        }
    }
    return output;
}

function mesh(vertices, byLayer, ground = false) {
    const sorted = [], remap = new Int32Array(vertices.length).fill(-1);
    const count = byLayer.reduce((n, layer) => n + layer.length, 0);
    const indices = Buffer.alloc(count * 4), ranges = Buffer.alloc(byLayer.length * 20 * 4), bounds = Buffer.alloc(byLayer.length * 60 * 4);
    let at = 0, high = 0;
    byLayer.forEach((layer, i) => {
        ranges.writeInt32LE(at, (i * 20 + 18) * 4);
        ranges.writeInt32LE(layer.length, (i * 20 + 19) * 4);
        const low = [0, 0, 0], top = [0, 0, 0];
        for (const key of layer) {
            const vertex = vertices[key];
            if (remap[key] === -1) {
                sorted.push(vertex);
                remap[key] = high;
            }
            const delta = high - remap[key];
            for (let byte = 0; byte < 4; byte++) indices[byte * count + at] = delta >>> (byte * 8);
            at++;
            if (!delta) high++;
            for (let axis = 0; axis < 3; axis++) {
                low[axis] = Math.min(low[axis], vertex[axis]);
                top[axis] = Math.max(top[axis], vertex[axis]);
            }
        }
        [...low, ...top].forEach((value, j) => bounds.writeFloatLE(value, (i * 60 + 54 + j) * 4));
    });
    const length = sorted.length, data = Buffer.alloc(length * (ground ? 10 : 18));
    let offset = 0;
    function word(column, scale) {
        let last = 0;
        for (let i = 0; i < length; i++) {
            const value = Math.round((sorted[i][column] || 0) / scale);
            if (value < -32768 || value > 32767) throw new Error("BPK coordinate out of range: " + value);
            const delta = ((value - last) << 16) >> 16;
            const zigzag = (delta << 1) ^ (delta >> 31);
            data[offset + i] = zigzag;
            data[offset + length + i] = zigzag >> 8;
            last = value;
        }
        offset += length * 2;
    }
    function byte(column) {
        let last = 0;
        for (let i = 0; i < length; i++) {
            // Quantise before taking differences. Rounding each difference accumulates
            // error and can flip a nearly vertical normal from 127 to -128.
            const value = Math.round(sorted[i][column] || 0);
            data[offset + i] = value - last;
            last = value;
        }
        offset += length;
    }
    word(0, ground ? 0.02 : 0.005);
    word(1, ground ? 0.002 : 0.005);
    word(2, ground ? 0.02 : 0.005);
    for (let c = 3; c < 7; c++) byte(c);
    if (!ground) {
        word(7, 1);
        word(8, 1);
        for (let c = 9; c < 13; c++) byte(c);
    }
    return { data, indices, ranges, bounds, length };
}

module.exports = { open, save, floats, floatPlanes, gridBytes, gridUnpack, texturePlanes, dxt, mesh };
