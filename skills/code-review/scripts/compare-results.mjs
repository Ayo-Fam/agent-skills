import { isDeepStrictEqual, TextDecoder } from 'node:util';
import { createHash } from 'node:crypto';
import { constants } from 'node:fs';
import { open, realpath } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';

const maxBytes = 1024 * 1024;
const plain = value => value !== null && typeof value === 'object' && !Array.isArray(value) && Object.getPrototypeOf(value) === Object.prototype;
const keysAre = (value, keys) => plain(value) && Object.keys(value).sort().join(',') === keys;

function validateValue(value, depth = 0) {
  if (depth > 16) throw new Error('JSON value exceeds maximum depth');
  if (value === null || typeof value === 'boolean' || typeof value === 'string') return;
  if (typeof value === 'number' && Number.isSafeInteger(value) && !Object.is(value, -0)) return;
  if (Array.isArray(value) || plain(value)) {
    for (const child of Object.values(value)) validateValue(child, depth + 1);
    return;
  }
  throw new Error('Values must be JSON data; encode fractions, large integers and signed zero as strings');
}

function validatePacket(packet) {
  if (!keysAre(packet, 'cases,schema_version') || packet.schema_version !== 1 || !Array.isArray(packet.cases) || packet.cases.length < 1 || packet.cases.length > 512) {
    throw new Error('Expected schema_version 1 and 1-512 cases');
  }
  const values = new Map();
  for (const entry of packet.cases) {
    if (!keysAre(entry, 'id,value') || typeof entry.id !== 'string' || !/^[A-Za-z0-9][A-Za-z0-9_.:/-]{0,127}$/.test(entry.id)) throw new Error('Invalid case record');
    if (values.has(entry.id)) throw new Error('Packet contains duplicate case IDs');
    validateValue(entry.value);
    values.set(entry.id, entry.value);
  }
  return values;
}

export function compareReviewResults(expected, observed) {
  const wanted = validatePacket(expected), actual = validatePacket(observed);
  if (wanted.size !== actual.size || [...wanted.keys()].some(id => !actual.has(id))) throw new Error('Expected and observed case IDs must match exactly');
  const comparisons = [...wanted].map(([id, required]) => ({
    id, required, observed: actual.get(id), match: isDeepStrictEqual(required, actual.get(id)),
  }));
  return { status: comparisons.every(row => row.match) ? 'match' : 'mismatch', comparisons };
}

function parsePacket(text) {
  // JSON.parse establishes grammar; this bounded scan rejects information it
  // would otherwise discard (duplicate names and lossy numeric literals).
  const packet = JSON.parse(text);
  const containers = [];
  let previous;
  for (const [token] of text.matchAll(/"(?:[^"\\]|\\.)*"|-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?|[{}\[\]:,]/g)) {
    if (token === '{') containers.push(new Set());
    else if (token === '[') containers.push(null);
    else if (token === '}' || token === ']') containers.pop();
    else if (token.startsWith('"') && (previous === '{' || previous === ',') && containers.at(-1) instanceof Set) {
      const key = JSON.parse(token), keys = containers.at(-1);
      if (keys.has(key)) throw new Error('Duplicate JSON object member');
      keys.add(key);
    } else if (/^-?\d/.test(token)) {
      if (!/^-?(0|[1-9]\d*)$/.test(token) || !Number.isSafeInteger(Number(token)) || Object.is(Number(token), -0)) {
        throw new Error('JSON numbers must be safe integer literals; encode fractions, large integers and signed zero as strings');
      }
    }
    previous = token;
  }
  return packet;
}

async function readPacket(path) {
  const handle = await open(path, constants.O_RDONLY | (constants.O_NONBLOCK ?? 0));
  try {
    const stat = await handle.stat();
    if (!stat.isFile() || stat.size > maxBytes) throw new Error('Input must be a regular file of at most 1 MiB');
    const buffer = Buffer.alloc(maxBytes + 1);
    let length = 0;
    while (length < buffer.length) {
      const { bytesRead } = await handle.read(buffer, length, buffer.length - length, null);
      if (!bytesRead) break;
      length += bytesRead;
    }
    if (length > maxBytes) throw new Error('Input exceeds 1 MiB');
    const bytes = buffer.subarray(0, length);
    const text = new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(bytes);
    return { packet: parsePacket(text), sha256: createHash('sha256').update(bytes).digest('hex'), identity: `${stat.dev}:${stat.ino}` };
  } finally { await handle.close(); }
}

async function main(args) {
  const options = {};
  for (let i = 0; i < args.length; i += 2) {
    const name = args[i];
    if (!['--expected', '--observed'].includes(name) || !args[i + 1] || options[name]) throw new Error('Usage: compare-results.mjs --expected FILE --observed FILE');
    options[name] = args[i + 1];
  }
  if (!options['--expected'] || !options['--observed']) throw new Error('Both expected and observed files are required');
  const [ePath, oPath] = await Promise.all([realpath(options['--expected']), realpath(options['--observed'])]);
  if (ePath === oPath) throw new Error('Expected and observed must be separate files');
  const [expected, observed] = await Promise.all([readPacket(ePath), readPacket(oPath)]);
  if (expected.identity === observed.identity) throw new Error('Expected and observed must be separate files');
  const result = compareReviewResults(expected.packet, observed.packet);
  console.log(JSON.stringify({ ...result, input_sha256: { expected: expected.sha256, observed: observed.sha256 } }, null, 2));
  process.exitCode = result.status === 'match' ? 0 : 1;
}

const invoked = process.argv[1] && await realpath(process.argv[1]).catch(() => null);
if (invoked === await realpath(fileURLToPath(import.meta.url))) {
  try { await main(process.argv.slice(2)); }
  catch (error) { console.error(`review-result-gate: ${error.message}`); process.exitCode = 2; }
}
