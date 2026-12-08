# Dependency remediation (December 8, 2026)

This maintenance branch is separate from the course's frozen evidence and the refactor-only public PR. The initial npm audit on eb418216 reported three high-severity package findings. A trial upgrade to Transformers.js 4.3.2 cleared the audit but changed the browser runtime and failed 24 of 2,361 Node tests; it is not the proposed release.

The proposed change instead keeps Transformers.js 3.8.1 and its paired ORT Web, model, runtime and license pins unchanged. It explicitly overrides the installed Node-side transitive packages sharp to 0.35.6 and tar to 8.1.5. This is a deliberate, compatibility-tested override beyond the original upstream declared ranges, not a blanket forced upgrade. Remove the overrides only after a reviewed compatible upstream update. The lockfile records exact package resolution and npm's integrity values. The Linux CI gate requires an audit with no high or critical findings.

Local Windows verification: normal npm installation with the existing CI CUDA-skip option; npm audit returned zero findings at check time; all 3,166 Node tests passed; a benign in-memory PNG conversion and archive round-trip passed. The standard MiniLM artifact materializer verified the immutable pins, ordinary site build succeeded, and all three shipped Transformers/ORT runtime file hashes matched the previous tested build. These are not new GPU inference measurements. Full public build/Windows+Linux CI and production deployment are separate gates. No exploitation or malicious archive tests were run; a zero audit count does not prove the absence of vulnerabilities.

The full Python site regression suite independently completed 249/249 tests (106.658 seconds), exit 0.
