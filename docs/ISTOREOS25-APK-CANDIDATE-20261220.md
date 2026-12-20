# iStoreOS 25 APK candidate, 2026-12-20

The test host `192.168.3.117` reports iStoreOS 25.12.6,
`rockchip/armv8`, `aarch64_generic`, Linux 6.12.112, and apk-tools 3.0.5.
It has no `/dev/kvm` and no installed Incus package. Its installed
`libsqlite3-0` provides `libsqlite3`; `libgcc1` owns
`/lib/libgcc_s.so.1`. It has BusyBox `hexdump` but no `base64` command.

The candidate APKs use isolated OpenWrt 25.12.2 SDK copies for
`aarch64_generic` and `x86_64` on `192.168.9.19:7022`.
`lighthost` is rebuilt from `linkease-lighthost` commit
`6ce3d17abc838368bee29ea1181f6cbc45ec2f3c` with Go 1.25.14,
vendored modules, and `PKG_SOURCE_DATE_EPOCH=1792639193`. The package
release is `0.3.0-r89`. The UI and SPICE console use their SHA-pinned
static archives and package releases `0.3.0-r90` and `0.3.0-r89`,
respectively, as `noarch`.

The APK UI requires `linkease-app-entry`, `lighthost>=0.3.0-r89` and
`lighthost-spice-console>=0.3.0-r89`; the APK console requires
`lighthost>=0.3.0-r89`. The IPK package versions also contain `-r`, so these
constraints do not use the conditional `$(if $(CONFIG_USE_APK),r)` form used
for dependencies whose IPK versions omit `r`. The APK build logs confirm that
both UI bounds appear in the generated `depends` metadata.

On the test host, `apk add --simulate --allow-untrusted` for the three
local APKs resolved successfully. Substituting the r88 console caused
the solver to reject the UI dependency on console r89. The packages were not
installed. The extracted AArch64 binary loads with the host musl loader and
`libgcc_s.so.1`.

The six candidate APKs and their SHA-256 manifest are in
`/builders/projects/lighthost/releases/istoreos25-apk-candidate-20261220-03/`.
The `-01` candidate has unversioned inter-package dependencies, and the `-02`
candidate still depends on `linkeasefull`; both are superseded.
The x86_64 APKs were built but have no iStoreOS 25 device installation test.

ARM image and VM media sources are not qualified. The ARM package ships
an empty image catalog rather than x86 image fingerprints. The current
backend marks ARM VM readiness unsupported, and the test host lacks Incus
and KVM. Container and VM operations need separate runtime and product
qualification before enabling them on this host.
