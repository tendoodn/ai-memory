// CC1 integration: CW1's exact createTrustedGrantIssuer (Web cd2870ca) over the cc1/05 SQL ceremony store.
// REAL: issuer orchestration, ES256 grant signing, SQL store (PG17), broker 'check' for live Auth/epoch.
// ADAPTED: verifyAssertion is a stub that only accepts an assertion over the exact issued challenge and
// reports the authenticator counter (WebAuthn signature checks stay in @simplewebauthn, CW1-owned).
// The store adapter mirrors device-route.mjs (args array, Base64url COSE -> bytes).
import {execFileSync} from 'node:child_process';
import {createHash, randomBytes, webcrypto} from 'node:crypto';
import {pathToFileURL} from 'node:url';

const {createTrustedGrantIssuer} = await import(pathToFileURL(process.env.CC1_ISSUER).href);
const A = process.env.CC1_A, SA = process.env.CC1_SA, B = process.env.CC1_B, SB = process.env.CC1_SB;
const lit = v => "'" + String(v).replaceAll("'", "''") + "'";
function psql(sql) {
  try {
    return execFileSync('psql', ['-XqAt', '-v', 'ON_ERROR_STOP=1', '-c', sql], {encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe']})
      .replace(/\r\n/g, '\n').trim();
  } catch (e) { throw Object.assign(Error(String(e.stderr).replace(/\r\n/g, '\n')), {sql}); }
}
const results = [];
const check = (id, desc, ok) => { results.push(ok); console.log(`IT ${id} ${ok ? 'PASS' : 'FAIL'} ${desc}`); };
// device-route.mjs turns every rejection (issuer deny or DB/auth failure) into HTTP 403 MST_DEVICE_VERIFICATION_REQUIRED.
const denied = async p => { try { await p; return false; } catch { return true; } };

const ops = ['pendingBinding', 'trustedCredentials', 'credential', 'issue', 'read', 'consumeAuthorized', 'burn'];
const store = Object.fromEntries(ops.map(op => [op, async (...args) => {
  const v = JSON.parse(psql(`set role autotax_vault_ceremony; select public.autotax_vault_ceremony_v1(${lit(op)}, ${lit(JSON.stringify(args))}::jsonb);`));
  if (op !== 'credential' || !v) return v;
  return {...v, cosePublicKey: Uint8Array.from(Buffer.from(v.cosePublicKey, 'base64url'))};
}]));

async function authenticate(auth, b) {
  // device-route.mjs: live Auth user/JWT checks, then broker 'check' (session AAL2 + current epoch) in the DB.
  if (auth?.owner !== b.owner || auth?.session !== b.session) return null;
  try { psql(`set role autotax_vault_broker; select public.autotax_vault_broker_v1('check',${lit(b.owner)},${lit(b.session)},${b.epoch},'{}'::jsonb);`); }
  catch { throw Error('MST_DEVICE_SESSION_REQUIRED'); }
  return {active: true, aal: 'aal2', owner: b.owner, session: b.session, epoch: b.epoch, forcedPasswordChange: false};
}
async function verifyAssertion({response, credential, expectedChallenge, expectedOrigin, expectedRPID, requireUserVerification}) {
  const ok = response.signedChallenge === expectedChallenge && expectedOrigin === origin && expectedRPID === rpId &&
    requireUserVerification === true && response.id === credential.id && credential.cosePublicKey instanceof Uint8Array;
  return ok ? {verified: true, userVerified: true, credentialId: credential.id, deviceType: 'singleDevice', backedUp: false,
    newCounter: response.counter} : {verified: false};
}

const origin = 'https://tracuuhoadon.top', rpId = 'tracuuhoadon.top', issuer = 'cc1-fixture-device-issuer';
const keys = await webcrypto.subtle.generateKey({name: 'ECDSA', namedCurve: 'P-256'}, false, ['sign', 'verify']);
const route = createTrustedGrantIssuer({issuer, origin, rpId, signingKey: keys.privateKey, authenticate, store, verifyAssertion});

function brokerChallenge(owner, session, purpose = 'enroll', epoch = 1) {
  const raw = randomBytes(294), id = webcrypto.randomUUID();
  const data = JSON.stringify({id, purpose, public_key: raw.toString('base64'), nonce_hash: createHash('sha256').update(randomBytes(8)).digest('hex')});
  psql(`set role autotax_vault_broker; select public.autotax_vault_broker_v1('issue',${lit(owner)},${lit(session)},${epoch},${lit(data)}::jsonb);`);
  return {challenge: id, owner, session, epoch, purpose, publicKeyHash: createHash('sha256').update(raw).digest('hex')};
}
const credentialId = 'itCred_' + randomBytes(6).toString('hex');
psql(`insert into autotax_private.mst_vault_device_credentials_v1(user_id,credential_id,cose_public_key,user_handle,enrollment_trust,device_type,backed_up,counter)
 values (${lit(A)},${lit(credentialId)},decode(${lit(randomBytes(77).toString('hex'))},'hex'),'aXQtdXNlcg','independently-approved','singleDevice',false,10);`);
const counter = () => psql(`select counter from autotax_private.mst_vault_device_credentials_v1 where credential_id=${lit(credentialId)};`);
const authA = {owner: A, session: SA};

const b = brokerChallenge(A, SA);
const started = await route.begin(authA, b);
check('IT1', 'begin issues a ticket with allowCredentials=[enrolled], UV required, timeout <= 45 s',
  /^[0-9a-f-]{36}$/.test(started.ticket) && started.publicKey.allowCredentials.length === 1 &&
  started.publicKey.allowCredentials[0].id === credentialId && started.publicKey.userVerification === 'required' &&
  started.publicKey.rpId === rpId && started.publicKey.timeout <= 45000);
const response = {id: credentialId, signedChallenge: started.publicKey.challenge, counter: 11};
const grant = await route.complete(authA, {ticket: started.ticket, response});
const [h, p, s] = grant.split('.');
const claims = JSON.parse(Buffer.from(p, 'base64url'));
const sigOk = await webcrypto.subtle.verify({name: 'ECDSA', hash: 'SHA-256'}, keys.publicKey, Buffer.from(s, 'base64url'), new TextEncoder().encode(h + '.' + p));
check('IT2', 'complete returns an ES256 grant bound to sub/sid/challenge/key_sha256/epoch/purpose (<= 30 s)',
  sigOk && claims.aud === 'autotax-vault-broker-v1' && claims.iss === issuer && claims.sub === A && claims.sid === SA &&
  claims.challenge === b.challenge && claims.key_sha256 === b.publicKeyHash && claims.epoch === 1 &&
  claims.purpose === 'enroll' && claims.exp - claims.iat <= 30);
check('IT3', 'authenticator counter CAS-updated in the store (10 -> 11)', counter() === '11');
check('IT4', 'replaying the same ticket+assertion is denied', await denied(route.complete(authA, {ticket: started.ticket, response})));

const again = await route.begin(authA, b);
check('IT5', 'cloned/stale authenticator (counter not increasing) is denied; stored counter unchanged',
  await denied(route.complete(authA, {ticket: again.ticket, response: {...response, signedChallenge: again.publicKey.challenge, counter: 11}})) &&
  counter() === '11');
// Observation for CW1 (not a store defect): the issuer rejects a non-increasing counter before
// consumeAuthorized, so that ticket is not burned and lives until its <=45 s expiry.
check('IT5b', 'OBSERVATION: issuer-side rejection leaves the ticket live until expiry (CW1 hardening note)',
  (await store.read(again.ticket)) !== null);
// r2 store op burn. ADAPTED: CW1's issuer does not call it yet; this models the wiring CW1 is asked to add
// (on any verify/counter refusal: await store.burn(ticket, auth.owner)).
const burned = await store.burn(again.ticket, A);
check('IT5c', 'ADAPTED wiring: store.burn after an issuer refusal removes the ticket; a retry on it is denied',
  burned === true && (await store.read(again.ticket)) === null &&
  await denied(route.complete(authA, {ticket: again.ticket, response: {...response, signedChallenge: again.publicKey.challenge, counter: 12}})) &&
  counter() === '11');

const wrong = await route.begin(authA, b);
check('IT6', 'assertion over a different challenge is denied',
  await denied(route.complete(authA, {ticket: wrong.ticket, response: {...response, signedChallenge: 'x'.repeat(43), counter: 12}})));

const other = await route.begin(authA, b);
check('IT7', 'another account cannot complete the owner\'s ticket',
  await denied(route.complete({owner: B, session: SB}, {ticket: other.ticket, response: {...response, signedChallenge: other.publicKey.challenge, counter: 12}})));

const unknown = await route.begin(authA, b);
check('IT8', 'a credential outside allowCredentials is denied',
  await denied(route.complete(authA, {ticket: unknown.ticket, response: {...response, id: 'notEnrolled', signedChallenge: unknown.publicKey.challenge, counter: 12}})));

const S2 = webcrypto.randomUUID();
psql(`insert into auth.sessions(id,user_id,aal,not_after) values (${lit(S2)},${lit(A)},'aal2',null);`);
const b2 = brokerChallenge(A, S2);
const pending = await route.begin({owner: A, session: S2}, b2);
psql(`delete from auth.sessions where id=${lit(S2)};`);
check('IT9', 'logout between begin and complete denies the grant',
  await denied(route.complete({owner: A, session: S2}, {ticket: pending.ticket, response: {...response, signedChallenge: pending.publicKey.challenge, counter: 12}})));

const rev = await route.begin(authA, b);
psql(`update autotax_private.mst_vault_device_credentials_v1 set revision=revision+1 where credential_id=${lit(credentialId)};`);
check('IT10', 'credential revision change between begin and complete denies the grant',
  await denied(route.complete(authA, {ticket: rev.ticket, response: {...response, signedChallenge: rev.publicKey.challenge, counter: 12}})));

psql(`update autotax_private.mst_vault_device_credentials_v1 set backed_up=true where credential_id=${lit(credentialId)};`);
check('IT11', 'a synced/backed-up credential is not offered (begin denied)', await denied(route.begin(authA, b)));
psql(`update autotax_private.mst_vault_device_credentials_v1 set backed_up=false where credential_id=${lit(credentialId)};`);

const forged = {...b, publicKeyHash: 'f'.repeat(64)};
check('IT12', 'begin with a binding that does not match the pending broker challenge is denied', await denied(route.begin(authA, forged)));

psql(`delete from autotax_private.mst_vault_challenges_v1 where challenge_id=${lit(b.challenge)};`);
check('IT13', 'once the broker challenge is consumed no new ceremony can start for it', await denied(route.begin(authA, b)));

process.exit(results.every(Boolean) ? 0 : 1);
