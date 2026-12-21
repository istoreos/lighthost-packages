# iStoreOS 25 thin metadata tools

`Makefile` builds `thin-provisioning-tools` 1.3.4 for the x86_64 musl SDK. The
package installs `thin_check`, `thin_metadata_size`, and the other `pdata_tools`
entry points needed by LVM. Quickstart checks the first two tools before it
offers LVM storage purposes.

The source archive is the upstream `v1.3.4` tree at commit
`b4db8332a7586985149b9545bb2592d4b274c99e`, with the 203 locked Cargo
dependencies vendored under `vendor/` and an offline `.cargo/config.toml`.
The archive SHA-256 is
`dea82dfdb17d051bae1c9d5895826cc44b6fb47115949e1c06de450b7a49c86d`.
The development copy is at
`/builders/shared/openwrt-dl/thin-provisioning-tools-1.3.4-vendored.tar.gz`
on `abc@192.168.9.19:7022`. A release copy accompanies the APK under
`/builders/projects/lighthost/releases/quickstart-thin-tools-25.12.6-x86_64-20261221-01/`.

The SDK build needs Rust 1.95.0 with `x86_64-unknown-linux-musl`, clang and
libclang 18, and staged `libdevmapper` headers and libraries. The batch uses
`THIN_RUSTUP_HOME=/builders/projects/lighthost/work/incus7-25.12.6-x86_64-20261221/toolchains/rustup`
and `THIN_CARGO_HOME=/builders/projects/lighthost/work/incus7-25.12.6-x86_64-20261221/toolchains/cargo`.
Set `CONFIG_PACKAGE_thin-provisioning-tools=y` when invoking the standalone
SDK package compile. Cargo is run with `--frozen` against the vendored tree.

The source URL in `Makefile` is the intended public release location. Until
that release is published, copy the exact archive to the SDK `DL_DIR` and
verify its SHA-256. Do not substitute a bare upstream GitHub archive: it lacks
the offline Cargo dependencies and has a different hash.
