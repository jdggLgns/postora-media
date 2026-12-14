import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { mkdir, writeFile, cp } from 'node:fs/promises';
import { makeVideo } from './video.mjs';
import { channelSlot, clipPath, TOPICS } from './lineup.mjs';

const madrid = new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Madrid', year: 'numeric', month: '2-digit', day: '2-digit' });
const today = madrid.format(new Date());
const output = new URL('./public/', import.meta.url);
await mkdir(output, { recursive: true });
await cp(new URL('./index.html', import.meta.url), new URL('index.html', output));
for (let offset = -1; offset <= 3; offset++) {
  const day = new Date(Date.parse(today + 'T12:00Z') + offset * 86400000).toISOString().slice(0, 10);
  await mkdir(new URL('retos/' + day + '/', output), { recursive: true });
  for (const topic of Object.keys(TOPICS).filter(k => k !== 'clavalo')) {
    for (let slot = 0; slot < 3; slot++) {
      await writeFile(new URL(clipPath(day, topic, slot), output), makeVideo(day, slot, topic));
    }
  }
  for (let lane = 1; lane <= 5; lane++) {
    for (let slot = 0; slot < 3; slot++) {
      const file = new URL(clipPath(day, lane, slot), output);
      await writeFile(file, makeVideo(day, channelSlot(lane, slot)));
    }
  }
}

// Mismo día de Madrid para el calendario, la galería y las ediciones con voz.
execFileSync('python3', [fileURLToPath(new URL('./edition.py', import.meta.url)), today], { stdio: 'inherit' });
