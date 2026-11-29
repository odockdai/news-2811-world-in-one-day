// news-image-20261128 entry (Node 22, standard library only).
//
// The day's news page was composed during the build session: build/render.py
// lays out a broadsheet grid over build/data.json (every story verified against
// multiple outlets for its 28 November date), build/scenes28.py draws the story
// scenes and build/dotted_map.py the pin map. The finished page is committed as
// entry.png, and this program hands it in: it copies those bytes to
// /output/entry.png. No network, no clock, no randomness, so the sandbox's two
// runs write identical bytes.
import { copyFileSync, mkdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const out = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
mkdirSync(out, { recursive: true });
copyFileSync(join(dirname(fileURLToPath(import.meta.url)), 'entry.png'), join(out, 'entry.png'));
