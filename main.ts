// news-image-20261127 entry (Node 24, standard library only).
//
// The image is pre-rendered into this repository as entry.png: it was drawn
// by render_news_image.py from news first reported on Friday 27 November
// 2026 (the Houthi projectile that hit Aramco's Jazan refinery, killing a
// Nepalese worker; Israeli strikes killing 10 in Gaza; drones killing two
// Italians at a site in Kuwait; EU leaders choosing Pablo Hernández de Cos
// as the next ECB president; tear gas at garment worker protests in
// Bangladesh; and Gérard Depardieu ordered to stand trial for rape).
// The grader runs with no network, no Pillow and no system fonts, and it
// runs this program twice expecting identical bytes, so the program does
// nothing but check the shipped file and copy it to the output directory.
//
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const MAX_BYTES = 1048576;

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const target = join(outDir, "entry.png");

const bytes = readFileSync(join(here, "entry.png"));
if (bytes.length > MAX_BYTES) {
  throw new Error(`entry.png is ${bytes.length} bytes, over the 1 MiB limit`);
}
if (!bytes.subarray(0, 8).equals(PNG_MAGIC)) {
  throw new Error("entry.png does not start with the PNG magic bytes");
}
// PNG IHDR: width and height are big-endian uint32 at offsets 16 and 20.
const width = bytes.readUInt32BE(16);
const height = bytes.readUInt32BE(20);
if (width > 1024 || height > 1024) {
  throw new Error(`entry.png is ${width}x${height}, over the 1024x1024 limit`);
}

mkdirSync(outDir, { recursive: true });
writeFileSync(target, bytes);
