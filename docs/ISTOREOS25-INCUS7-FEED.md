# iStoreOS 25: Incus 7 package feed contract

## Scope

The `lighthost-packages` feed supplies the Incus 7.0.2 APK recipe, its matching
agent, and the runtime recipes whose tested versions differ from or require
changes to the standard packages feed. It does **not** embed Incus in the base
firmware image. Standard libraries and tools still resolve from the pinned
iStoreOS/OpenWrt feeds. Kernel modules must be built with the exact firmware
kernel from `istorework-os` `lighthost-25.12`; copying a module APK between
kernel builds is invalid.

The verified x86_64 target is iStoreOS 25.12.6, Linux 6.12.112. The installed
test system at `192.168.9.211` reports Incus client and server 7.0.2 and has
`incus` plus `incus-agent` 7.0.2-r4. This is package version evidence; the
larger product workflow and a complete firmware image build have separate
acceptance gates.

| Source recipe in this feed | Version | Runtime output |
| --- | --- | --- |
| `incus` | 7.0.2-r4 | `incus`, `incus-agent` |
| `lxc` | 7.0.0-r1 | `liblxc` and LXC helpers |
| `lxcfs` | 6.0.6-r3 | `lxcfs` |
| `raft`, `cowsql` | 0.22.1-r1, 1.15.9-r1 | replicated database libraries |
| `qemu` | 10.1.2-r2 | `qemu-x86_64-softmmu`, `qemu-img` and helpers |
| `fuse3` | 3.17.3-r2 | `libfuse3-3` |
| `lvm2` | 2.03.33-r2 | `lvm2` |
| `coreutils` | 9.9-r2 | `coreutils-dd`, `coreutils-nice` |
| `libtpms`, `swtpm` | 0.10.2-r2, 0.10.2-r1 | virtual TPM libraries and daemon |
| `thin-provisioning-tools` | 1.3.4-r2 | thin metadata tools |

The feed also supplies `libaio`, `usbredir`, and `lighthost-qemu-firmware` for
the QEMU build/runtime. The `incus` APK explicitly requires matching agent and
minimum versions of the above runtime outputs. The x86_64 product packages
use the pinned public `lighthost` r104, UI r93, and Console r93 inputs. The
`lighthost` APK requires
Incus 7.0.2-r4 or newer. Keep the base system's `libsqlite3-0` provider and
other standard libraries from its pinned feeds.

## Add the feed to a firmware or SDK build

Use full Git commits for the iStoreOS source, standard feeds, and this feed.
For the tested SDK, the upstream packages feed baseline in
`feeds.conf.default` is `093d551675b1119a06ef224d419905e8d6b2af1a`.
Its ordinary recipes may have the same source package names as this feed. The
LightHost recipes must be the selected symlinks under `package/feeds/lighthost`.

```sh
sdk=/path/to/istoreos-25-sdk-or-source
feed=/path/to/pinned/lighthost-packages
test -f "$sdk/feeds.conf" || cp "$sdk/feeds.conf.default" "$sdk/feeds.conf"
printf 'src-link lighthost %s\n' "$feed" >> "$sdk/feeds.conf"
cd "$sdk"
./scripts/feeds update lighthost
# If a previous build already installed these standard-feed recipes:
./scripts/feeds uninstall qemu lxc fuse3 lvm2 coreutils libaio
./scripts/feeds install -a -f -p lighthost
python3 "$feed/scripts/verify-istoreos25-incus7-feed.py" "$sdk" "$feed"
```

On a new build tree, install this feed before the ordinary packages feed to
avoid duplicate source recipe symlinks. The `scripts/feeds install -a -f`
option alone does not replace recipes already installed from **another feed**;
`uninstall` clears those symlinks first. The SDK `.config` must select
`CONFIG_TARGET_x86_64=y` and `CONFIG_USE_APK=y` before running the verifier.
For the standalone Incus build, set `LIGHTHOST_GO_ROOT` to a Go 1.26.7
toolchain; the previous Go 1.25.14 toolchain is insufficient.

The Incus source is `distfiles/incus-v7.0.2-vendored.tar.gz` in this repository,
with SHA-256
`157925b5684e4ae902b1755b4975187146b73b4d9935c3433f7632855ca4eea0`.
The thin metadata tools source is also in `distfiles/` as
`thin-provisioning-tools-1.3.4-vendored.tar.gz`, SHA-256
`dea82dfdb17d051bae1c9d5895826cc44b6fb47115949e1c06de450b7a49c86d`.
Both recipes use local `file://` source URLs, so a clean download directory
does not depend on a future release asset. Other upstream archives keep their
pinned hashes and should be retained in the shared download cache for an
offline build.

For a minimal base image, use the `lighthost` device profile from
`istorework-os` `lighthost-25.12`, which selects the matching kernel modules and
basic disk tools. Do not set the Incus, QEMU, LXC, or LightHost APKs to `=y` in
that image. Build and install the runtime APKs later using this feed. See
[the base image contract](ISTOREOS25-LIGHTHOST-BASE.md).

## Build evidence and repeatable checks

The tested APK build used the iStoreOS 25.12.6 x86_64 SDK on
`abc@192.168.9.19:7022`; its release bundle is
`/builders/projects/lighthost/releases/istoreos25-incus7-r4-lighthost-r103-20261222-01/`.
The updated product input and its r104/r93 APK build are recorded in
[the product release record](ISTOREOS25-LIGHTHOST-R104-RELEASE.md).
Run the feed verifier above after every feed update. Then confirm that a fresh
download directory can resolve the Incus source:

```sh
mkdir -p "$sdk/tmp/incus-feed-download-check"
make -C "$sdk/package/feeds/lighthost/incus" TOPDIR="$sdk" \
  DL_DIR="$sdk/tmp/incus-feed-download-check" download -j1 V=s
sha256sum "$sdk/tmp/incus-feed-download-check/incus-v7.0.2-vendored.tar.gz"
make -C "$sdk/package/feeds/lighthost/thin-provisioning-tools" TOPDIR="$sdk" \
  DL_DIR="$sdk/tmp/incus-feed-download-check" download -j1 V=s
sha256sum "$sdk/tmp/incus-feed-download-check/thin-provisioning-tools-1.3.4-vendored.tar.gz"
```

Check the generated APK metadata in the final release set, especially the
`incus`/`incus-agent` exact match and the QEMU, LXC, FUSE, TPM, LVM, thin-tool,
and kernel module dependencies. A successful feed check and installed version
do not claim the complete firmware or all LightHost workflows have passed.
