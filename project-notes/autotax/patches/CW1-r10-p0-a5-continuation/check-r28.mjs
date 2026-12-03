import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { mkdtempSync, readFileSync, writeFileSync, mkdirSync, copyFileSync, unlinkSync, rmSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { tmpdir } from 'node:os';

const [pristineDir, baseDir, candidateBuild] = process.argv.slice(2).map(path => resolve(path));
const build = readFileSync(join(baseDir, 'cloudflare/pages/build.mjs'), 'utf8');
const proposed = readFileSync(candidateBuild, 'utf8');
const old = 'cfa8a3fee7defeccdec8d06e5e6d4fd37df6c591';
const target = '2d9e437b1f0af3e8a68634f758466e19f1390c65';
const expectedAuthSha256 = '08eb9349815098bfd970dc5dc2227c5449455a13d7426716c2f66b64e95ce74a';
const extract = text => {
  const exact = text.match(/^const r28Assets=.*?\nconst signinR28Html=/ms);
  assert.ok(exact, 'expected R28 assertion block');
  return exact[0].slice(0, -'const signinR28Html='.length);
};
const verify = (source, output) => new Function('OUTPUT', 'assert', 'join', 'readFileSync', 'createHash', extract(source))(
  output, assert, join, readFileSync, createHash
);
const assets = JSON.parse(extract(build).match(/^const r28Assets=(.*);$/m)[1]);
assert.equal(assets.length, 6);
assert.equal(build.split(old).length, 2);
assert.equal(proposed, build.replace(old, target));
const authPath = join(baseDir, 'docs/signin/r28/signin-auth-v1.js');
const auth = readFileSync(authPath);
assert.equal(createHash('sha256').update(auth).digest('hex'), expectedAuthSha256);
assert.equal(createHash('sha1').update(`blob ${auth.length}\0`).update(auth).digest('hex'), target);
console.log(`Web562 R28 byte provenance PASS: ${target} SHA256 ${expectedAuthSha256}`);

const output = mkdtempSync(join(tmpdir(), 'cw1-r28-assertions-'));
const pathFor = name => join(output, 'signin/r28', name);
const stage = dir => {
  for (const [name] of assets) copyFileSync(join(dir, 'docs/signin/r28', name), pathFor(name));
};
const failedAsset = name => error => error.code === 'ERR_ASSERTION' && error.message.startsWith(`Original R28 Preview changed: ${name}`);
try {
  mkdirSync(join(output, 'signin/r28'), {recursive: true});
  stage(pristineDir);
  verify(build, output);
  console.log('original pin on pristine PASS 6/6');
  stage(baseDir);
  assert.throws(() => verify(build, output), failedAsset('signin-auth-v1.js'));
  console.log('original pin on recovered Web562 FAIL 5/6 with expected Auth mismatch');
  verify(proposed, output);
  console.log('proposed pin on recovered Web562 PASS 6/6');
  for (const [name] of assets) {
    const path = pathFor(name);
    const bytes = readFileSync(path);
    const changed = Buffer.from(bytes);
    changed[changed.length-1] ^= 1;
    writeFileSync(path, changed);
    assert.throws(() => verify(proposed, output), failedAsset(name));
    writeFileSync(path, bytes);
    console.log(`single-byte negative PASS ${name}`);
  }
  stage(pristineDir);
  assert.throws(() => verify(proposed, output), failedAsset('signin-auth-v1.js'));
  console.log('historical Auth substitution negative PASS');
  stage(baseDir);
  unlinkSync(pathFor('signin-auth-v1.js'));
  assert.throws(() => verify(proposed, output), {code: 'ENOENT'});
  console.log('missing Auth file negative PASS; negative controls 8/8');
} finally {
  rmSync(output, {recursive: true, force: true});
}
