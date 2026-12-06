// CC1 native browser WebAuthn ceremony (Chromium 159, CDP virtual authenticator = synthetic, NOT a physical device)
// on a secure loopback origin, verified by the exact product verifier contract (issuer/webauthn-verifier-contract.mjs)
// over the pinned @simplewebauthn/server 13.3.0 installed by lockfile integrity. No real identity, Auth, Tax or Vault data.
// usage: node webauthn-native.mjs <vault-key-service dir with node_modules> <playwright node_modules> <chrome.exe> <out dir>
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';
import fs from 'node:fs';
import path from 'node:path';
const [WORKER, PW, CHROME, OUT] = process.argv.slice(2);
const swa = await import(pathToFileURL(path.join(WORKER, 'node_modules/@simplewebauthn/server/esm/index.js')));
const { createWebAuthnVerifier } = await import(pathToFileURL(path.join(WORKER, 'issuer/webauthn-verifier-contract.mjs')));
const { chromium } = createRequire(path.join(PW, 'x.js'))('playwright');
fs.mkdirSync(OUT, { recursive: true });
const results = []; const log = fs.createWriteStream(path.join(OUT, 'webauthn-native.log'));
const rec = (id, desc, ok, detail) => { results.push({ id, label: 'NATIVE-BROWSER+SYNTHETIC-AUTHENTICATOR', desc, status: ok ? 'PASS' : 'FAIL', detail });
  const line = `${ok ? 'PASS' : 'FAIL'} ${id} ${desc} :: ${JSON.stringify(detail).slice(0, 400)}`; console.log(line); log.write(line + '\n'); };
const ORIGIN = 'http://localhost:8766', RP = 'localhost';
const owner = '00000000-0000-4000-8000-0000000000c1', handle = Buffer.from(owner).toString('base64url');
const verify = createWebAuthnVerifier(swa.verifyAuthenticationResponse);
const browser = await chromium.launch({ executablePath: CHROME, headless: true });
log.write(`chromium ${browser.version()} @simplewebauthn/server ${JSON.parse(fs.readFileSync(path.join(WORKER, 'node_modules/@simplewebauthn/server/package.json'))).version}\n`);
try {
  const ctx = await browser.newContext(); const page = await ctx.newPage();
  await page.route('**/*', r => r.abort());
  await page.route(`${ORIGIN}/`, r => r.fulfill({ status: 200, contentType: 'text/html', body: '<!doctype html><title>cc1 webauthn</title>' }));
  await page.goto(`${ORIGIN}/`);
  const cdp = await ctx.newCDPSession(page);
  await cdp.send('WebAuthn.enable');
  const { authenticatorId } = await cdp.send('WebAuthn.addVirtualAuthenticator', { options: { protocol: 'ctap2', transport: 'internal',
    hasResidentKey: true, hasUserVerification: true, isUserVerified: true, automaticPresenceSimulation: true } });
  const ceremony = (kind, opts) => page.evaluate(async ([kind, o]) => {
    const b = s => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/') + '==='.slice((s.length + 3) % 4)), c => c.charCodeAt(0));
    const u = a => btoa(String.fromCharCode(...new Uint8Array(a))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
    try {
      if (kind === 'create') {
        const c = await navigator.credentials.create({ publicKey: { ...o, challenge: b(o.challenge), user: { ...o.user, id: b(o.user.id) },
          excludeCredentials: [] } });
        return { id: c.id, rawId: u(c.rawId), type: c.type, clientExtensionResults: {}, authenticatorAttachment: c.authenticatorAttachment,
          response: { clientDataJSON: u(c.response.clientDataJSON), attestationObject: u(c.response.attestationObject), transports: c.response.getTransports() } };
      }
      const c = await navigator.credentials.get({ publicKey: { ...o, challenge: b(o.challenge), allowCredentials: (o.allowCredentials || []).map(x => ({ ...x, id: b(x.id) })) } });
      return { id: c.id, rawId: u(c.rawId), type: c.type, clientExtensionResults: {}, response: { clientDataJSON: u(c.response.clientDataJSON),
        authenticatorData: u(c.response.authenticatorData), signature: u(c.response.signature), userHandle: c.response.userHandle ? u(c.response.userHandle) : null } };
    } catch (e) { return { error: `${e.name}: ${e.message}`.slice(0, 160) }; }
  }, [kind, opts]);
  const secure = await page.evaluate(() => ({ secure: isSecureContext, pkc: typeof PublicKeyCredential, uvpa: true }));
  // W1 registration
  const regOpts = await swa.generateRegistrationOptions({ rpName: 'AutoTax CC1 TEST', rpID: RP, userName: 'cc1-synthetic', userID: Buffer.from(owner),
    attestationType: 'none', authenticatorSelection: { residentKey: 'required', userVerification: 'required', authenticatorAttachment: 'platform' }, supportedAlgorithmIDs: [-7] });
  const att = await ceremony('create', regOpts);
  const reg = att.error ? { verified: false, error: att.error } : await swa.verifyRegistrationResponse({ response: att, expectedChallenge: regOpts.challenge,
    expectedOrigin: ORIGIN, expectedRPID: RP, requireUserVerification: true });
  const ri = reg.registrationInfo;
  rec('W1', 'secure loopback + real navigator.credentials.create (ES256, UV) verified by pinned verifyRegistrationResponse; single-device, not backed up',
    secure.secure && reg.verified && ri.credential.id === att.id && ri.credentialDeviceType === 'singleDevice' && ri.credentialBackedUp === false && ri.userVerified === true,
    { secure, fmt: ri?.fmt, deviceType: ri?.credentialDeviceType, backedUp: ri?.credentialBackedUp, error: reg.error });
  const credential = { id: ri.credential.id, owner, active: true, enrollmentTrust: 'independently-approved', deviceType: 'singleDevice', backedUp: false,
    revision: 1, counter: ri.credential.counter, cosePublicKey: ri.credential.publicKey, userHandle: handle, transports: ri.credential.transports };
  const authOpts = async (extra = {}) => swa.generateAuthenticationOptions({ rpID: RP, userVerification: 'required', allowCredentials: [{ id: credential.id }], ...extra });
  // W2 authentication through the product contract
  const o2 = await authOpts(); const a2 = await ceremony('get', o2);
  const v2 = await verify({ response: a2, credential, expectedChallenge: o2.challenge, expectedOrigin: ORIGIN, expectedRPID: RP });
  rec('W2', 'real navigator.credentials.get assertion accepted by the product verifier contract (UV required, owner handle, counter advanced)',
    v2.verified === true && v2.userVerified === true && v2.newCounter > credential.counter && v2.deviceType === 'singleDevice', v2);
  const prevCounter = credential.counter; credential.counter = v2.newCounter;
  // W3 replay of the same signed assertion after the counter moved
  const v3 = await verify({ response: a2, credential, expectedChallenge: o2.challenge, expectedOrigin: ORIGIN, expectedRPID: RP });
  rec('W3', 'replay of the identical assertion after counter update is rejected', v3.verified === false, { v3, prevCounter, stored: credential.counter });
  // W4-W7 negatives on a fresh assertion
  const o4 = await authOpts(); const a4 = await ceremony('get', o4);
  const neg = {
    W4: [{ expectedOrigin: 'https://tracuuhoadon.top' }, 'expected production origin vs loopback-signed clientData (origin binding)'],
    W5: [{ expectedRPID: 'tracuuhoadon.top' }, 'wrong RP ID hash'],
    W6: [{ expectedChallenge: (await authOpts()).challenge }, 'challenge from another ceremony'],
    W7: [{ credential: { ...credential, userHandle: Buffer.from('00000000-0000-4000-8000-0000000000c2').toString('base64url') } }, 'credential enrolled for another owner handle'],
  };
  for (const [id, [over, desc]] of Object.entries(neg)) {
    const v = await verify({ response: a4, credential, expectedChallenge: o4.challenge, expectedOrigin: ORIGIN, expectedRPID: RP, ...over });
    rec(id, `negative: ${desc} -> rejected`, v.verified === false, v);
  }
  const v4ok = await verify({ response: a4, credential, expectedChallenge: o4.challenge, expectedOrigin: ORIGIN, expectedRPID: RP });
  rec('W4p', 'positive control: the same W4-W7 assertion verifies with correct parameters', v4ok.verified === true, v4ok);
  credential.counter = v4ok.newCounter ?? credential.counter;
  // W8 browser-side RP binding: loopback page cannot run a ceremony for the production RP ID
  const a8 = await ceremony('get', await authOpts({ rpID: 'tracuuhoadon.top' }));
  rec('W8', 'browser refuses a get() for rpId tracuuhoadon.top from the loopback origin (SecurityError)', /SecurityError/.test(a8.error || ''), a8);
  // W9 user verification absent -> product contract rejects (requireUserVerification)
  await cdp.send('WebAuthn.setUserVerified', { authenticatorId, isUserVerified: false });
  const o9 = await authOpts({ userVerification: 'discouraged' }); const a9 = await ceremony('get', o9);
  const v9 = a9.error ? { verified: false, browserError: a9.error } : await verify({ response: a9, credential, expectedChallenge: o9.challenge, expectedOrigin: ORIGIN, expectedRPID: RP });
  const uvFlag = a9.response ? Buffer.from(a9.response.authenticatorData, 'base64url')[32] & 4 : null;
  rec('W9', 'assertion without user verification (UV flag 0) is rejected by the product contract', v9.verified === false && (uvFlag === 0 || a9.error), { v9, uvFlag });
  await cdp.send('WebAuthn.setUserVerified', { authenticatorId, isUserVerified: true });
  // W10 insecure context negative control
  const p2 = await ctx.newPage(); await p2.setContent('<p>about:blank</p>');
  const ins = await p2.evaluate(async () => { try { await navigator.credentials.get({ publicKey: { challenge: new Uint8Array(32) } }); return 'resolved'; }
    catch (e) { return `${e.name}`; } });
  const insCtx = await p2.evaluate(() => isSecureContext);
  rec('W10', 'negative control: insecure about:blank cannot run a WebAuthn ceremony', insCtx === false && ins !== 'resolved', { secure: insCtx, result: ins });
  await cdp.send('WebAuthn.removeVirtualAuthenticator', { authenticatorId });
} catch (e) { rec('WX', 'harness completed', false, String(e.stack || e)); }
finally { await browser.close(); }
fs.writeFileSync(path.join(OUT, 'webauthn-native-results.json'), JSON.stringify(results, null, 1));
console.log(`TOTAL ${results.filter(r => r.status === 'PASS').length}/${results.length} PASS`); log.end();
process.exitCode = results.every(r => r.status === 'PASS') ? 0 : 1;
