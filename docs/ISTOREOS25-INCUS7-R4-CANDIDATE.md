# Incus 7.0.2-r4 / LightHost 0.3.0-r100 candidate

Development batch: `abc@192.168.9.19:7022`,
`/builders/projects/lighthost/work/incus7-25.12.6-x86_64-20261221`.
Candidate APK bundle:
`/builders/projects/lighthost/releases/istoreos25-incus7-r4-lighthost-r100-20261222-01`.
The bundle contains 25 APKs and a checked SHA-256 manifest. It is a test
bundle, not a signed repository index. The unchanged UI and SPICE Console are
`0.3.0-r92`; the bundled Quickstart backend is `0.18.0-r3`.

| Package | Version | SHA-256 |
| --- | --- | --- |
| incus | 7.0.2-r4 | `19081b6f65c584814babd6b4f386f5e9b12e267f7a998dac94dc4e7aaf18a90b` |
| incus-agent | 7.0.2-r4 | `ca8311bb780ac4d1ddacee1cd6da19849e96d5c3c7b6f443ac2d4d06d0c032bb` |
| thin-provisioning-tools | 1.3.4-r2 | `9d122dafdbc67bdfa2f1cae0eb39a25be5a90b2cf2ff39d114ba4efddcfb56f2` |
| lighthost | 0.3.0-r100 | `5d68466f5e391c935f13db9baa9c5d1bc2dafd88e7f3038ee4e05529f6bf5715` |

Core source is the committed `linkease-lighthost` tree
`5717ed6966277acc25a9683b59d3408865c50536`, with vendored Go modules,
built using Go 1.26.7 and `PKG_SOURCE_DATE_EPOCH=1797900413`.
The Core recipe checks source digest
`25e22c64d1ecedcba69559e8e03320be6a073a7900d50263f88d7cedb7c536dc`.
The Incus vendored source is pinned by `incus/Makefile` SHA-256. The SDK is
for iStoreOS 25.12.6 x86_64 / Linux 6.12.112. This APK release does not
change the 24.10/IPK recipe.

## Acceptance completed

- The x86_64 `lighthost` firmware profile selected the required kernel
  modules and basic disk tools with `make defconfig`; no Incus, QEMU or
  LightHost runtime was selected for the image.
- The four changed APKs compiled. The Incus APK requires its matching agent,
  thin metadata tools, QEMU/LXC stack and VM/container modules. The LightHost
  APK requires Incus `>=7.0.2-r4`. `libgcc` in source dependencies resolved to
  APK package `libgcc1`.
- On `root@192.168.9.211`, an offline `apk add --simulate` resolved precisely
  the four upgrades. All four installed. Incus client and server report
  7.0.2; LightHost reports r100; `thin_check -V` reports 1.3.4.
- Before upgrading, all five instances were stopped. The Incus management
  state and the p6 VG metadata were backed up under the p5 management volume
  at `lighthost/backups/pre-incus7-r4-20261222`. A dry-run rsync found no
  differences after backup.
- The five instances remained present after upgrade. A container and a Linux
  VM started and stopped normally; the VM agent read its existing sentinel.
- A separate disposable copy of the Linux VM on the p6 LVM thin pool was
  snapshotted, modified, restored, booted, and read back its original sentinel.
  The copy was then deleted; the five original instances were unchanged.
- After upgrading, the host rebooted from boot ID
  `87e4194a-1e0a-4056-a407-6ce9714761b9` to
  `084c31e4-4556-46ac-8d40-3c70c5a29106`. The p5 EXT4 volume mounted,
  the p6 Incus thin pool remained active, Incus and LightHost were running,
  `lighthost-ready` returned `ready`, and all five instances remained present.
  Both pre-existing `m5-base` snapshots remained present. The system overlay
  still had about 1.3 GiB available.

## Remaining release gates

The new firmware image must finish building and its actual image manifest and
kernel `.config` must pass `scripts/verify-istoreos25-base.py`. A signed APK index and immutable
download inputs are still needed before publishing.

The LightHost fixed image catalog points to four upstream fingerprints that
were no longer available during M5, so the formal first-use create flow is
not qualified. Windows VM installation and console acceptance require Windows
media and the user's planned Quickstart WEB UI test. RAID real-disk acceptance
was explicitly deferred by the user. This candidate is not yet a final
production release.
