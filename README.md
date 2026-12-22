# LightHost OpenWrt packages

This repository is the standalone OpenWrt package feed for LightHost. It owns
the package recipes and package-local files required to build the native
LightHost control plane and Incus runtime. It does not contain an iStoreOS
source tree, firmware build outputs, or a shared download cache.

The LightHost product source, firmware assembly, release manifests, and
qualification tests remain in
[`linkease/linkease-lighthost`](https://github.com/linkease/linkease-lighthost).
Platform changes to the iStoreOS base tree are maintained in
[`linkease/istorework-os`](https://github.com/linkease/istorework-os), while
adaptations to the standard packages feed are maintained in
[`linkease/istorework-packages`](https://github.com/linkease/istorework-packages).

## Packages

The feed currently provides:

1. `lxcfs`
2. `raft`
3. `cowsql`
4. `incus` and `incus-agent`
5. `lighthost`, `lighthost-ui`, and `lighthost-spice-console`
6. `qemu`, `lxc`, `fuse3`, `lvm2`, `coreutils`, `libtpms`, and `swtpm`
7. `usbredir`, `libaio`, and `lighthost-qemu-firmware`
8. `lighthost-dhcp-release`

The iStoreOS 25 runtime's version-sensitive recipes are included here, so a
future firmware build can select the same QEMU, LXC, FUSE, LVM and TPM packages
used by the tested Incus 7 APK. Standard system libraries still come from the
pinned iStoreOS packages feed. See [the Incus 7 feed integration contract](docs/ISTOREOS25-INCUS7-FEED.md).

## Reproducible use

Formal builds must pin this feed by full Git commit. Tracking `main` directly
is allowed for development only. The release manifest in `linkease-lighthost`
also pins the iStoreOS base, standard feeds, package set, configuration, source
archives, and their SHA-256 values.

The firmware builder materializes this repository as a dedicated feed in a
new per-build workspace. Do not copy these packages into a persistent or
shared iStoreOS checkout.

`lighthost`, `incus`, and `lighthost-qemu-firmware` consume immutable prebuilt
inputs from the public [2026-10-14 Release](https://github.com/istoreos/istorework-packages/releases/tag/lighthost-public-build-inputs-20261014)
in `istoreos/istorework-packages`. The recipes pin `PKG_SOURCE_URL` and `PKG_HASH`
and verify the internal payload manifest. They require neither an external
`LIGHTHOST_SOURCE_ROOT`, a locally installed Go compiler, nor a pre-existing
frontend dist. Other libraries retain their public, version-locked upstreams.

These prebuilt inputs support **x86_64 musl / iStoreOS 24.10**. The product was
built from committed source `65cf9c4d81710b5d0e6dff472e15d0788abbc33b` as
`0.3.0-r82`; Incus remains on the latest supported 6.0 LTS release, 6.0.6. The
firmware comes from QEMU 9.1.3 / EDK2 stable202302 and the locked public
Microsoft certificate template. Product backend source is not included in the
public binary input. The Incus source patch offer and third-party notices are
included. Build records and six tested IPKs accompany the inputs in the Release.

Public build inputs do not establish physical VM/Windows qualification or a
complete firmware/runtime release. VM stable enablement and device deployment
require their separate product gates. See [the build record](docs/PUBLIC-BUILD-INPUTS-20261014.md).

## iStoreOS 25 x86_64 APK development line

The x86_64 APK line uses Incus **7.0.2 LTS** (`incus` and `incus-agent`
`7.0.2-r4`), LightHost Core `0.3.0-r103`, and UI and SPICE Console `0.3.0-r92`.
Incus builds from a SHA-locked vendored source archive, while Core builds from
a frozen `linkease-lighthost` source tree. The x86_64 Core recipe verifies a
normalized SHA-256 of its backend, image locks and notice generator before
building. The UI and Console build from that
tree's prepared frontend output. The iStoreOS 24.10/IPK line still uses its
locked Incus 6.0.6 inputs. ARM64 is not qualified for the Incus 7 runtime and
the Incus APK recipes reject non-x86_64 targets.

Upstream Incus 7.0.2 declares **Go 1.26.7** and a minimum Linux kernel of
**6.12**. Set `LIGHTHOST_GO_ROOT` to the Go 1.26.7 toolchain for the APK build;
the older Go 1.25.14 path cannot build this source. The candidate on
`192.168.9.211` runs iStoreOS 25.12.6 with Linux 6.12.112. Its Incus runtime
uses LXC 7.0.0 and QEMU 10.1.2. The feed adds matching `kmod-vhost-vsock`,
`kmod-dm-snapshot`, and `kmod-dm-thin-pool` dependencies. Kernel package
definitions live in the `lighthost-25.12` branch of `istorework-os`.
`thin-provisioning-tools` `1.3.4-r2` supplies `thin_check` and
`thin_metadata_size` for
Quickstart's LVM purposes; see its package README for the offline Rust build.
The separate x86_64 `lighthost` firmware profile in `istorework-os` embeds
only the kernel capabilities and basic disk tools. Incus, QEMU and LightHost
are installed later as APKs. See the [base-image build and acceptance contract](docs/ISTOREOS25-LIGHTHOST-BASE.md).
The APK image catalog pins four immutable container/VM fingerprints. The
verified static tree is staged at `/projects/sda3-projects/lighthost-images`;
the test host has all four images imported locally. No download URL is
required for current functional tests. Future publication is described in the
[mirror instructions](docs/ISTOREOS25-INCUS7-IMAGE-MIRROR.md).

Build against a matching x86_64 iStoreOS 25 SDK and frozen product source.
The Incus 7 and thin-provisioning-tools vendored archives are committed under
`distfiles/` and fetched by their recipes through local `file://` URLs with
pinned SHA-256 values. Other
source archives retain their upstream URLs or are supplied by the pinned
shared download cache. No Incus image download service is required to build
the APK.

```sh
make -C "$feed/incus" TOPDIR="$sdk" \
  LIGHTHOST_GO_ROOT=/builders/shared/toolchains/go1.26.7 \
  PKG_SOURCE_DATE_EPOCH="$epoch" compile -j1 V=sc
make -C "$feed/lighthost" TOPDIR="$sdk" \
  LIGHTHOST_SOURCE_ROOT="$source" \
  LIGHTHOST_GO_ROOT=/builders/shared/toolchains/go1.26.7 \
  LIGHTHOST_PKG_RELEASE=103 PKG_SOURCE_DATE_EPOCH="$epoch" compile -j1 V=sc
make -C "$feed/lighthost-ui" TOPDIR="$sdk" \
  LIGHTHOST_SOURCE_ROOT="$source" PKG_SOURCE_DATE_EPOCH="$epoch" compile -j1 V=sc
make -C "$feed/lighthost-spice-console" TOPDIR="$sdk" \
  LIGHTHOST_SOURCE_ROOT="$source" PKG_SOURCE_DATE_EPOCH="$epoch" compile -j1 V=sc
```

The x86_64 UI depends on Core and SPICE Console `0.3.0-r92` or newer, while
Core depends on Incus `7.0.2-r4` or newer. `incus` requires its matching agent
and the runtime tools in its APK metadata. Actual `data-root`, containerd,
LVM and VM storage still require runtime checks; an installable APK alone does
not establish them.

The APK dependency on `libsqlite3` resolves through iStoreOS 25's
`libsqlite3-0` provider. The Go binary also needs `libgcc1`. The startup token
uses BusyBox `hexdump`, so the removed `coreutils-base64` split package is not
needed by APK. The UI installs the current LinkEase app registration and its
legacy compatibility link.

The ARM64 package includes an empty image catalog until ARM image fingerprints
are qualified. The current product source marks ARM hosts as unsupported for
VM readiness, and the iStoreOS 25 ARM64 test host has no Incus package or
`/dev/kvm`. APK dependency resolution alone does not qualify container or VM
operation on that host.

## Build order

The matching kernel modules, thin metadata tools and runtime libraries must
be available before Incus. Application packages are built last:

```text
kmod-vhost-vsock / kmod-dm-snapshot / kmod-dm-thin-pool
thin-provisioning-tools / lxcfs
raft -> cowsql -> incus + incus-agent
usbredir/libaio/qemu firmware helpers
lighthost -> lighthost-spice-console -> lighthost-ui
```

Build and release entry points are owned by `linkease-lighthost`; this feed is
not a standalone firmware distribution.
