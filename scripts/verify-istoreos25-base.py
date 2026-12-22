#!/usr/bin/env python3
"""Check a built x86_64 LightHost base image, not just its source profile."""

import argparse
from pathlib import Path


REQUIRED_PACKAGES = {
    "kmod-kvm-intel", "kmod-kvm-amd", "kmod-vhost-net", "kmod-vhost-vsock",
    "kmod-veth", "kmod-tun", "kmod-fuse", "kmod-br-netfilter",
    "kmod-dm-thin-pool", "kmod-dm-snapshot", "lvm2",
    "thin-provisioning-tools", "block-mount", "mount-utils", "lsblk",
    "parted", "e2fsprogs",
}
FORBIDDEN_PACKAGES = {
    "incus", "incus-agent", "lighthost", "lighthost-ui",
    "lighthost-spice-console", "lxcfs", "liblxc", "swtpm",
    "qemu-x86_64-softmmu", "qemu-img", "lighthost-qemu-firmware",
}
REQUIRED_KERNEL = {
    "CONFIG_CGROUPS", "CONFIG_MEMCG", "CONFIG_BLK_CGROUP",
    "CONFIG_CGROUP_PIDS", "CONFIG_CGROUP_BPF", "CONFIG_CPUSETS",
    "CONFIG_CGROUP_CPUACCT", "CONFIG_CGROUP_SCHED", "CONFIG_CFS_BANDWIDTH",
    "CONFIG_NAMESPACES", "CONFIG_UTS_NS", "CONFIG_IPC_NS",
    "CONFIG_USER_NS", "CONFIG_PID_NS", "CONFIG_NET_NS",
    "CONFIG_SECCOMP", "CONFIG_SECCOMP_FILTER", "CONFIG_AIO",
    "CONFIG_OVERLAY_FS", "CONFIG_FANOTIFY", "CONFIG_BLK_DEV_LOOP",
}
REQUIRED_MODULES = {
    "CONFIG_KVM", "CONFIG_KVM_INTEL", "CONFIG_KVM_AMD",
    "CONFIG_VHOST_NET", "CONFIG_VHOST_VSOCK", "CONFIG_VETH",
    "CONFIG_TUN", "CONFIG_FUSE_FS", "CONFIG_DM_THIN_PROVISIONING",
    "CONFIG_DM_SNAPSHOT", "CONFIG_BRIDGE_NETFILTER",
}


def verify(manifest: str, kernel_config: str) -> list[str]:
    packages = {line.split()[0] for line in manifest.splitlines() if line.strip()}
    config = dict(line.split("=", 1) for line in kernel_config.splitlines()
                  if line.startswith("CONFIG_") and "=" in line)
    errors = []
    missing = REQUIRED_PACKAGES - packages
    unexpected = FORBIDDEN_PACKAGES & packages
    if missing:
        errors.append("missing packages: " + ", ".join(sorted(missing)))
    if unexpected:
        errors.append("runtime baked into base image: " + ", ".join(sorted(unexpected)))
    bad_kernel = sorted(key for key in REQUIRED_KERNEL if config.get(key) != "y")
    if bad_kernel:
        errors.append("missing built-in kernel features: " + ", ".join(bad_kernel))
    bad_modules = sorted(key for key in REQUIRED_MODULES if config.get(key) not in {"y", "m"})
    if bad_modules:
        errors.append("missing kernel modules: " + ", ".join(bad_modules))
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="built lighthost image .manifest")
    parser.add_argument("kernel_config", type=Path, help="built Linux kernel .config")
    args = parser.parse_args()
    errors = verify(args.manifest.read_text(), args.kernel_config.read_text())
    if errors:
        for error in errors:
            print("FAIL:", error)
        return 1
    print("PASS: base image has Incus 7 kernel/tools and no Incus runtime")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
