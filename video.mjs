import series from './series.json' with { type: 'json' };
import { videoHeader, clips } from './templates.mjs';

const FRAMES_PER_SEGMENT = 90;
const TIMESCALE = 90000;
const FRAME_TICKS = TIMESCALE / 30;
export const VIDEO_SECONDS = 15;

const encode = new TextEncoder();
const decode = new TextDecoder();
const children = new Set(['moov', 'trak', 'mdia', 'minf', 'stbl']);

function bytes(base64) {
  if (typeof Uint8Array.fromBase64 === 'function') return Uint8Array.fromBase64(base64);
  const decoded = atob(base64);
  const data = new Uint8Array(decoded.length);
  for (let i = 0; i < data.length; i++) data[i] = decoded.charCodeAt(i);
  return data;
}

function join(parts) {
  const result = new Uint8Array(parts.reduce((sum, part) => sum + part.byteLength, 0));
  let offset = 0;
  for (const part of parts) {
    result.set(part, offset);
    offset += part.byteLength;
  }
  return result;
}

function uints(...numbers) {
  const output = new Uint8Array(numbers.length * 4);
  const data = new DataView(output.buffer);
  numbers.forEach((number, i) => data.setUint32(i * 4, number));
  return output;
}

function box(name, data) {
  return join([uints(data.byteLength + 8), encode.encode(name), data]);
}

function headerBoxes(data, sizes, frameCount, chunkOffset) {
  const output = [];
  for (let offset = 0; offset < data.byteLength;) {
    const size = new DataView(data.buffer, data.byteOffset + offset, 4).getUint32(0);
    if (size < 8 || offset + size > data.length) throw new Error('Invalid MP4 template');
    const name = decode.decode(data.subarray(offset + 4, offset + 8));
    const payload = data.subarray(offset + 8, offset + size);
    if (children.has(name)) {
      output.push(box(name, headerBoxes(payload, sizes, frameCount, chunkOffset)));
    } else if (name === 'stco') {
      output.push(box(name, uints(0, 1, chunkOffset)));
    } else if (name === 'stsc') {
      output.push(box(name, uints(0, 1, 1, frameCount, 1)));
    } else if (name === 'stsz') {
      output.push(box(name, uints(0, 0, frameCount, ...sizes)));
    } else if (name === 'stss') {
      const keyFrames = Array.from({ length: frameCount / FRAMES_PER_SEGMENT }, (_, i) => i * FRAMES_PER_SEGMENT + 1);
      output.push(box(name, uints(0, keyFrames.length, ...keyFrames)));
    } else if (name === 'stts') {
      output.push(box(name, uints(0, 1, frameCount, FRAME_TICKS)));
    } else if (name === 'mdhd' || name === 'mvhd' || name === 'tkhd') {
      if (payload[0] !== 0) throw new Error('Unexpected MP4 timing layout');
      const updated = payload.slice();
      const view = new DataView(updated.buffer);
      const timescale = name === 'tkhd' ? 1000 : view.getUint32(12);
      view.setUint32(name === 'tkhd' ? 20 : 16, timescale * VIDEO_SECONDS);
      output.push(box(name, updated));
    } else {
      output.push(data.subarray(offset, offset + size));
    }
    offset += size;
  }
  return join(output);
}

function segments(day, slot) {
  const ordinal = Math.floor(Date.parse(day + 'T00:00:00Z') / 86400000);
  const cycle = ((ordinal + slot * 31) % 432 + 432) % 432;
  const family = (slot + ordinal) % 3;
  const layout = cycle % 4;
  let choices = Math.floor(cycle / 4);
  const phases = [choices % 4];
  choices = Math.floor(choices / 4);
  for (let i = 0; i < 3; i++) {
    const choice = choices % 3;
    const previous = phases.at(-1);
    phases.push(choice >= previous ? choice + 1 : choice);
    choices = Math.floor(choices / 3);
  }
  return [...phases, 4].map(phase => clips[family + '-' + layout + '-' + phase]);
}

export function episodeNumber(day, slot) {
  return (Math.floor(Date.parse(day + 'T00:00:00Z') / 86400000) + 6 * slot) % 17;
}

export function makeVideo(day, slot, topic = 'clavalo') {
  const prefix = topic + '-' + episodeNumber(day, slot) + '-';
  const selected = topic === 'clavalo' ? segments(day, slot) :
    [0, 0, 4, 4, 4].map(phase => series[prefix + phase]);
  const sizes = selected.flatMap(([, entries]) => entries);
  const data = selected.map(([base64]) => bytes(base64));
  const template = bytes(videoHeader);
  const sampleHeader = headerBoxes(template, sizes, sizes.length, 0);
  const header = headerBoxes(template, sizes, sizes.length, sampleHeader.length + 8);
  const mediaLength = data.reduce((sum, segment) => sum + segment.length, 0);
  return join([header, uints(mediaLength + 8), encode.encode('mdat'), ...data]);
}
