// CC1 ADAPTATION for CW1 t3 broker-cloudflare.mjs against Web cd2870ca (harness bytes unchanged).
// cd2870ca docs/mst-vault-v2.js brokerExchange() now uses AbortController (pending device-proof
// cancellation). The t3 harness evaluates it in vm.runInNewContext with sandbox
// {crypto,TextEncoder,btoa,atob} only, so enrollment throws ReferenceError inside a swallowed
// promise and silently never enrolls. Browsers and MV3 service workers provide AbortController;
// inject the platform globals the page would have, only when the sandbox lacks them.
import vm from 'node:vm';
const original = vm.runInNewContext;
vm.runInNewContext = function (code, sandbox, ...rest) {
  if (sandbox && typeof sandbox === 'object') {
    for (const [k, v] of Object.entries({AbortController, AbortSignal, DOMException})) {
      if (!(k in sandbox)) sandbox[k] = v;
    }
  }
  return original.call(this, code, sandbox, ...rest);
};
