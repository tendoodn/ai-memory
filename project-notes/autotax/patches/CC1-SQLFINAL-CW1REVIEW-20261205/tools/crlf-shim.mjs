// CC1 Windows ADAPTATION for CW1 broker-cloudflare.mjs (harness bytes unchanged).
// psql.exe on Windows writes CRLF; CW1's /ERROR:\s+([^\n]+)/ then captures "CODE\r", which the
// Worker's publicErrors allow-list rejects (=> 503). Normalise CRLF -> LF in execFileSync output only.
import cp from 'node:child_process';
import {syncBuiltinESMExports} from 'node:module';
const original = cp.execFileSync;
const lf = v => (typeof v === 'string' ? v.replace(/\r\n/g, '\n') : v);
cp.execFileSync = function (...args) {
  try { return lf(original.apply(this, args)); }
  catch (error) { error.stderr = lf(error.stderr); error.stdout = lf(error.stdout); throw error; }
};
syncBuiltinESMExports();
