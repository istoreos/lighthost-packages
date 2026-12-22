# iStoreOS 25 LightHost r104 component inputs

Source commit: `linkease/linkease-lighthost@3e9dc6bb4e75cd0c1266e206579e7270ceef3ccb`.
The normalized backend, image/media locks and notice generator SHA-256 is
`19c8e5c7a807d97b470111a7e1a5257b190cd9f72f1aec1758db6305ba5d4ec9`.
The target is iStoreOS 25.12.6 x86_64 musl. Incus remains 7.0.2-r4.

| Component | APK version | Public input tag | Input SHA-256 |
| --- | --- | --- | --- |
| Core | 0.3.0-r104 | `lighthost-v0.3.0-r104` | `d7ded78a3b4016c7da1c6ae3cd774a5e9cc9ad8a26b01e77793d50c620ce3c78` |
| UI | 0.3.0-r93 | `lighthost-ui-v0.3.0-r93` | `83bfe3faf58a3f9cd48cca1d01a2cef9b596ee69349c077b248ba01010c3bb8e` |
| SPICE Console | 0.3.0-r93 | `lighthost-spice-console-v0.3.0-r93` | `22ab55618633d1236fb32761d6925f7f92c616e0e89d8e965bc65d3927cc1618` |

Each input archive contains `BUILD-INFO.json` and `PAYLOAD.SHA256`. Core
contains only the built programs, their dependency notices and the pinned VM
media lock. UI contains the rebuilt frontend output; Console contains the
GPL/LGPL source and notices. The private backend source is not in these public
archives. The package recipes use exact release tags and `PKG_HASH`; they do
not track GitHub's floating `latest` link. This makes a future firmware build
repeatable and makes upgrades an explicit reviewed feed change.

The r104 Core program was built on `abc@192.168.9.19:7022` with the iStoreOS
25.12.6 x86_64 SDK and Go 1.26.7 from the merged source. The same SDK
repackaged the input into an r104 APK; the source-built and release-input APK
payloads were byte-identical. UI was rebuilt from the merged main branch and
then packaged from its release input. The three release-input archives passed
their internal SHA-256 manifests.

All three public prereleases were checked by anonymous download against their
component manifests. In the SDK, an empty `DL_DIR` downloaded the three input
archives through the recipe URLs and verified their `PKG_HASH` values. Building
again from only those public downloads produced APKs byte-identical to the
published packages:

| APK | SHA-256 |
| --- | --- |
| `lighthost-0.3.0-r104.apk` | `04e398cf47786d764af4713016e83ba71427295cb72da5de9f3749c4e9f68f5d` |
| `lighthost-ui-0.3.0-r93.apk` | `20d6eea7ab49c17c5f780a1e238b944c614ff69a4726c91557ee2e932559513f` |
| `lighthost-spice-console-0.3.0-r93.apk` | `890e057bcd5a43dcde3944dd470d936efd08e679349fdf0b14d3a83c47552606` |

## Test device upgrade

On 2026-12-22, `root@192.168.9.211` was upgraded from Core r103, UI r92 and
Console r92 using those three local APK files. `apk --simulate` selected exactly
the three upgrades and no new packages. The installed Core is r104, UI and
Console are r93, and `incus` plus `incus-agent` remain 7.0.2-r4. The installed
Core executable SHA-256 matches the release-built APK payload:
`c653a26712f68842ef316ed960462806b47a2551ad9cf471d820b7d41e84c0c5`.

After the upgrade, both LightHost init services reported running,
`lighthost-ready` returned `ready`, and the Incus client and server both
reported 7.0.2. The five existing stopped instances (`m2-container`, `m2-vm`,
`m3-vm`, `m5-container`, `m5-container-restored`) remained present. The
management volume was still mounted at
`/mnt/volume-21babfbd2cc259fb3dc34bd0`, separate from the 1.9 GiB system
overlay. This was a package upgrade smoke check; no reboot or full workload
lifecycle was run.

Use `scripts/assemble-istoreos25-release-inputs.py` only with the frozen
product source and matching Core APK recorded above. It does not compile the product. Never
replace an existing release asset under the same tag; changes require new
package revisions, assets and hashes.
