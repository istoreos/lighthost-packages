# iStoreOS 25 LightHost base image and APK handoff

## Goal

The `lighthost-25.12` branch of `linkease/istorework-os` defines an x86_64
`lighthost` device profile. It carries only the kernel support and basic disk
tools needed before installing Incus 7 and LightHost. The normal `generic`
profile is unchanged. Incus, its agent, LXC, QEMU, LightHost Core, UI and
Console remain APKs installed after boot, so the 2 GiB system partition does
not become the instance data store.

The profile includes Intel and AMD KVM, vhost net and vsock, container network,
FUSE, LVM thin and snapshot modules, and LVM/partition/EXT4 tools. Loop support
is already built into the x86 kernel.
`e2fsprogs` is already in the x86 target defaults. It requires the
`thin-provisioning-tools` recipe from this feed to build the base image.

## Build contract

Use a clean iStoreOS source checkout at a pinned `lighthost-25.12` commit and
pin this feed at a full commit. Register the feed in `feeds.conf.default`, run
`./scripts/feeds update lighthost` and `./scripts/feeds install -p lighthost
thin-provisioning-tools`, then select x86 / 64 and the `lighthost` device
profile. A build with the ordinary `generic` profile does not carry this
contract. The firmware builder fetches the pinned vendored thin-tools archive
from this feed's `distfiles/` directory into `DL_DIR`. It also needs the Rust
cross compiler described in
[`thin-provisioning-tools/README.md`](../thin-provisioning-tools/README.md).

For a new build directory, the minimal target selection is:

```text
CONFIG_TARGET_x86=y
CONFIG_TARGET_x86_64=y
CONFIG_TARGET_x86_64_DEVICE_lighthost=y
CONFIG_USE_APK=y
```

Run `make defconfig` after selecting the profile. It must resolve the profile
modules and disk tools to `CONFIG_PACKAGE_...=y` before compilation.
Build with the same toolchain inputs used for `thin-provisioning-tools`:

```sh
make -j3 V=sc DL_DIR=/builders/shared/openwrt-dl \
  THIN_RUSTUP_HOME="$rustup_home" THIN_CARGO_HOME="$cargo_home"
```

The final `.config` must select the `lighthost` image and leave these packages
out of the built-in image: `incus`, `incus-agent`, `lighthost`, `lighthost-ui`,
`lighthost-spice-console`, LXC, QEMU and swtpm. Do not use `CONFIG_ALL=y` or
`CONFIG_ALL_KMODS=y` for this minimal image. OpenWrt's x86 kernel defaults
enable cgroups, user namespaces and seccomp; the built kernel must be checked
because source fragments alone do not prove the final configuration.

After `make -j1`, verify the **built** image manifest and Linux `.config`:

```sh
python3 /path/to/lighthost-packages/scripts/verify-istoreos25-base.py \
  bin/targets/x86/64/*lighthost*.manifest \
  build_dir/target-x86_64_musl/linux-x86_64/linux-*/.config
```

The check fails if required capabilities are absent or the Incus runtime was
accidentally baked into firmware. Install the APK release set only after boot,
with a matching kernel repository. `incus` 7.0.2-r4 declares its thin metadata
tools and VM/container kernel dependencies, and LightHost 0.3.0-r103 requires
that Incus release.

## Storage and runtime acceptance

On the iStoreOS 25 test machine, Quickstart's p5 application thin pool supplies
an EXT4 management volume. Its mounted LightHost directory holds the data
directory and `INCUS_DIR`. The p6 `LightHost reserved` partition is a separate
Incus-owned LVM thin pool for instance disks. Neither directory may resolve
to the 2 GiB system overlay. When invoking the Incus CLI outside the init
script, set `INCUS_DIR` to the path in `/etc/lighthost/runtime.env`; the CLI's
default `/var/lib/incus` socket is not the LightHost runtime socket.

For release acceptance, check a cold boot, all expected instances and
snapshots, container start/stop, VM start/stop, LVM snapshot/restore, data
placement, package solver resolution, and firmware upgrade behavior. The
current five test instances must be preserved. Windows media and RAID require
separate test resources and are not evidence supplied by the base image.
