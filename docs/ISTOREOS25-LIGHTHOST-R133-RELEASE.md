# iStoreOS 25 LightHost 0.3.0-r133 component release

**Superseded for new builds.** The `BUILD-INFO.json` source digest was calculated from the commit immediately before the final test-only source commit, so it cannot be reproduced by archiving the manifest's source commit. The product code is unchanged, but provenance must be exact. Use r134 instead; r133 tags and assets remain available for audit and must not be replaced.

Target: iStoreOS 25.12.6, x86_64, musl, APK. Source: `linkease/linkease-lighthost@32a7d8b8e8d44c64ad4311e81f0df312af93238e` on `release/lighthost-0.3.0-r133`. Feed recipes: `istoreos/lighthost-packages@6f5d42b4bc43192de31c6ac7750a30ea74de1a2c`. Core requires Incus `>=7.0.2-r4`; UI requires Core and SPICE Console `>=0.3.0-r133`.

| Component | Public release | Build input SHA-256 | APK SHA-256 |
| --- | --- | --- | --- |
| Core | [lighthost-v0.3.0-r133](https://github.com/istoreos/lighthost-packages/releases/tag/lighthost-v0.3.0-r133) | `9800ece7ea32ff986e67504acd071e30cc7253b0f342b5353e61d7bd78bb9cde` | `b07744bc1fe6eb575e574a55d99f1bff31d3fd5d2bdb7579ba1519685e6776c7` |
| UI | [lighthost-ui-v0.3.0-r133](https://github.com/istoreos/lighthost-packages/releases/tag/lighthost-ui-v0.3.0-r133) | `6dd7960e6e7f0a94449004fb676d20735f7274276c6d3a2b5f4090b90fabef2c` | `90cae240d845f382a9e4d7d9f55dcd7cfda0933821823cd826ec1c9146e2d994` |
| SPICE Console | [lighthost-spice-console-v0.3.0-r133](https://github.com/istoreos/lighthost-packages/releases/tag/lighthost-spice-console-v0.3.0-r133) | `36e21ef32888871695bd440fe3c36d25fecbc0a95d6b8454590a480aa30f541b` | `83f10a5efaf7e4aa5c7fb1882bb3c375b17aed0cde6465de2c8642977589d58e` |

Each prerelease includes its APK, immutable SDK build input, `BUILD-INFO.json`, `SHA256SUMS`, and component manifest. The Core input contains built programs and dependency notices; it does not expose backend source. The SPICE input contains its GPL/LGPL source and license files.

The source was built on `abc@192.168.9.19:7022` with the iStoreOS 25.12.6 x86_64 SDK and `/builders/shared/toolchains/go1.25.14`. Candidate APKs and checksums are retained in `/builders/projects/lighthost/releases/release-r133-20261230/`. The source-built Core, UI, and Console APKs each matched a second APK built from their release input byte for byte. Fresh SDK downloads using the default feed recipes matched the pinned archive hashes. Draft upload readback and anonymous public downloads passed all component manifest checks.

Local checks passed: backend general package suite, targeted Incus Docker/Windows adapter tests, 212 frontend tests, TypeScript and both frontend builds, SPICE console acceptance tests, and 31 feed tests. No device installation, firmware image build, or long-running workload acceptance is claimed by this component prerelease.
