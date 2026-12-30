# iStoreOS 25 LightHost 0.3.0-r134 component release

Target: iStoreOS 25.12.6, x86_64, musl, APK. Source: `linkease/linkease-lighthost@32a7d8b8e8d44c64ad4311e81f0df312af93238e` on `release/lighthost-0.3.0-r133`. Feed recipes: `istoreos/lighthost-packages@00194328ee9c02708967d91ff7ae85d9de66c0d0` on `release/lighthost-0.3.0-r134`. Core requires Incus `>=7.0.2-r4`; UI requires Core and SPICE Console `>=0.3.0-r134`.

| Component | Public release | Build input SHA-256 | APK SHA-256 |
| --- | --- | --- | --- |
| Core | [lighthost-v0.3.0-r134](https://github.com/istoreos/lighthost-packages/releases/tag/lighthost-v0.3.0-r134) | `cb142dff7856902fc2b22d407d4ffe607ca2ddd5d000d29b6c1d15cbf4425382` | `0d5701dc96740fe769ffbb1e9540cd59dcd01bfe0a6772fbbfb0d81dc158a8e8` |
| UI | [lighthost-ui-v0.3.0-r134](https://github.com/istoreos/lighthost-packages/releases/tag/lighthost-ui-v0.3.0-r134) | `46d6b86d32868ceb1ff689b6e74e12d3c04c164f0981e03cae8e5e9f2643672e` | `2727bd3ac93de37cd06a07f6f58c02f90813ecaf08f6a922e10081991a9a551c` |
| SPICE Console | [lighthost-spice-console-v0.3.0-r134](https://github.com/istoreos/lighthost-packages/releases/tag/lighthost-spice-console-v0.3.0-r134) | `ac226ba22ae5f3f0004a99f10d0e03a0be122a5f4bb8cbb87ca9da45d5581d70` | `4b3721a171f543a6f74745e2dcfc0b0a722612752358ebbc8fde1ac266642049` |

Each prerelease includes its APK, immutable SDK build input, `BUILD-INFO.json`, `SHA256SUMS`, and component manifest. The source digest recorded in each `BUILD-INFO.json` is `b09f9397de98865b13e106dba7d8fee72ef75902c1d2c041ee085d761eab1c3e`, computed from the exact committed Git archive identified above. This release supersedes r133 because that revision recorded the archive digest of the preceding test-only commit. The r133 assets remain unchanged for audit.

The source was built on `abc@192.168.9.19:7022` with the iStoreOS 25.12.6 x86_64 SDK and `/builders/shared/toolchains/go1.25.14`. Candidate APKs and checksums are retained in `/builders/projects/lighthost/releases/release-r134-20261230/`. The source-built Core, UI, and Console APKs each matched a second APK built from the published release input byte for byte. All three release drafts passed uploaded asset readback, and all three public prereleases passed anonymous download and manifest verification. Fresh SDK downloads using the feed recipes matched the pinned build input hashes.

Local checks passed: backend general package suite, targeted Incus Docker/Windows adapter tests, 212 frontend tests, TypeScript and both frontend builds, SPICE console acceptance tests, and 31 feed tests. No device installation, firmware image build, or long-running workload acceptance is claimed by this component prerelease.
