// news-image-20261128 entry (Node 22, standard library only): the day's news page was
// composed offline during the build session (Pillow-rendered cards, scenes, map and audit
// strips, from reporting verified against multiple outlets), and is committed as entry.png.
// The program hands it in: it copies the bytes beside this file to /output/entry.png.
// No network, no clock, no randomness: two runs write the same bytes.
import { copyFileSync, mkdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const out = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
mkdirSync(out, { recursive: true });
copyFileSync(join(dirname(fileURLToPath(import.meta.url)), 'entry.png'), join(out, 'entry.png'));
