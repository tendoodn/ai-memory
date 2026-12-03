# A2 browser QA reproduction

Use a private directory with the six verified members of the A3 fixture ZIP. The ZIP is the artifact at Drive file `1m_itUSljqFOPgxtwwAAzlVXtkUFlIxw2`. Its SHA256 is `18c2c3645f7ba996184edc6a850ce9ee1e7ee958d9db4799330e5c12914a4478`. Run `sha256sum -c SHA256SUMS` in the extracted directory before adding the QA tools.

The copied native runner is included as `browser-qa-native.py`. The patch `native-runner.patch` shows its changes from the original archive runner, including browser startup, same-window tab selection, stricter validation and measurement output. Apply `regression-runner.patch` to a copy of the native runner named `browser-qa-native-regression.py` to reconstruct the independent regression harness. Both files must sit beside the verified `before.js` and `after.js`.

The experiment used the configured Debian repository to obtain the Xvfb package `2:21.1.16-1.3+deb13u4`. Package SHA256 `893d87bf159b6de077a929fc796a73c39f837d45310b2076e3eeebebb80552b6`. Installed Xorg libraries, Chromium, xauth, Python, Playwright and psutil were reused. Xvfb was extracted into the workspace with `dpkg-deb --extract`. The QA display used a private Xauthority cookie, no TCP listener and a `1280x720x24` screen. An existing equivalent authorized display can also be used. The Chromium command line uses a fresh temporary data directory, private loopback CDP on an ephemeral port, and ordinary Chromium security and throttling defaults. Playwright attaches to the existing default context with `no_defaults=True`.

Run from the fixture directory with `DISPLAY` and `XAUTHORITY` pointing to that authorized display. Keep trials sequential and keep other browser and CPU-intensive work off the test host during each sample.

```sh
python browser-qa-native.py --browser /usr/bin/chromium --probe --runtime-log chromium-probe.log --output probe.json
python browser-qa-native.py --browser /usr/bin/chromium --seconds 65 --pairs 3 --runtime-log chromium-65.log --output browser-results.json
python summarize.py browser-results.json > paired-metrics.json
python browser-qa-native-regression.py --browser /usr/bin/chromium --regression --runtime-log chromium-regression.log --output browser-regression.json
python browser-qa-native.py --browser /usr/bin/chromium --seconds 600 --pairs 1 --runtime-log chromium-600.log --output browser-results-600.json
python summarize.py browser-results-600.json > paired-metrics-600.json
```

Check exit status along with `PROBE_PASS`, `MEASURED` or `REGRESSION_PASS` and the required sample count. In `MEASURED`, verify that each trial recorded real events on the top-level page and iframe and that the contiguous hidden event interval covered the requested duration. Retain HTTP request counters separately from synthetic RPC and session counters. Process records are sampled via CDP and psutil. Use the matched PID/creation-time set for CPU deltas. RSS is a sum across processes and can include shared pages more than once. A five-second sampled maximum can miss instantaneous peaks. Post-resume heap and RSS are snapshots without forced GC.
