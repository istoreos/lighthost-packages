include $(TOPDIR)/rules.mk

# OpenWrt's metadata scan sets DUMP=1, so rules.mk skips .config there.
# Read the selected package format to keep feed metadata on the same branch
# as the actual build while preserving the 24.10/IPK recipe below.
ifeq ($(DUMP),1)
-include $(TOPDIR)/.config
endif

PKG_NAME:=incus
ifeq ($(CONFIG_USE_APK),y)
PKG_VERSION:=7.0.2
PKG_RELEASE:=4
PKG_SOURCE:=incus-v$(PKG_VERSION)-vendored.tar.gz
# The vendored source is versioned with this feed so a clean firmware checkout
# can build Incus before any external release asset has been published.
PKG_SOURCE_URL:=file://$(realpath $(CURDIR)/../distfiles)
PKG_HASH:=157925b5684e4ae902b1755b4975187146b73b4d9935c3433f7632855ca4eea0
PKG_BUILD_DIR:=$(BUILD_DIR)/incus-$(PKG_VERSION)
PATCH_DIR:=$(CURDIR)/patches-v7
INCUS_VERSION_PACKAGE:=github.com/lxc/incus/v7/internal/version
INCUS_BUILD_VERSION:=$(PKG_VERSION)
INCUS_TITLE:=LightHost Incus 7.0 LTS container and VM runtime
INCUS_TARGET_DEPENDS:=@TARGET_x86_64
INCUS_EXTRA_DEPENDS:=incus-agent (=$(PKG_VERSION)-r$(PKG_RELEASE)), \
	liblxc (>=7.0.0-r1), libcowsql (>=1.15.9-r1), lxcfs (>=6.0.6-r3), \
	libfuse3-3 (>=3.17.3-r2), coreutils-dd (>=9.9-r2), coreutils-nice (>=9.9-r2), \
	qemu-x86_64-softmmu (>=10.1.2-r2), qemu-img (>=10.1.2-r1), \
	lighthost-qemu-firmware (>=202302-r2), swtpm (>=0.10.2-r1), lvm2 (>=2.03.33-r2), \
	thin-provisioning-tools (>=1.3.4-r2), \
	kmod-vhost-vsock (>=6.12.112-r1), kmod-dm-snapshot (>=6.12.112-r1), \
	kmod-dm-thin-pool (>=6.12.112-r1)
INCUS_AGENT_DEPENDS:=+incus-agent
INCUS_VM_RUNTIME_DEPENDS:=+libfuse3 +coreutils-dd +coreutils-nice +mount-utils +prlimit \
	+lvm2 +thin-provisioning-tools +kmod-kvm-intel +kmod-kvm-amd \
	+kmod-vhost-net +kmod-vhost-vsock +kmod-veth +kmod-tun +kmod-fuse \
	+kmod-dm-thin-pool +kmod-dm-snapshot
INCUS_IDMAP_DEPENDS:=+shadow-newuidmap +shadow-newgidmap +lxc-unprivileged
else
PKG_VERSION:=6.0.6
PKG_RELEASE:=3
PKG_SOURCE:=incus-$(PKG_VERSION)-lighthost.3-r3-x86_64.tar.gz
PKG_SOURCE_URL:=https://github.com/istoreos/lighthost-packages/releases/download/incus-v6.0.6-lighthost.3-r3/
PKG_HASH:=3dcb9c140d31f601c5f7ca89ade7659cdd8b028355658a03dc1b8d6e7b00bbc8
PKG_BUILD_DIR:=$(BUILD_DIR)/$(PKG_NAME)-$(PKG_VERSION)
INCUS_TARGET_DEPENDS:=@TARGET_x86_64 +libgcc
INCUS_VERSION_PACKAGE:=github.com/lxc/incus/v6/internal/version
INCUS_BUILD_VERSION:=$(PKG_VERSION)-lighthost.$(PKG_RELEASE)
INCUS_TITLE:=LightHost system-container runtime based on Incus 6.0 LTS
endif

PKG_MAINTAINER:=LinkEase <support@linkease.com>
PKG_LICENSE:=Apache-2.0
PKG_LICENSE_FILES:=COPYING
PKG_BUILD_PARALLEL:=1

include $(INCLUDE_DIR)/package.mk

ifneq ($(CONFIG_USE_APK),y)
# The 24.10 release contains already-stripped, SHA-bound binaries.
RSTRIP:=:
STRIP:=:
endif

define Package/incus
  SECTION:=admin
  CATEGORY:=Administration
  TITLE:=$(INCUS_TITLE)
  EXTRA_DEPENDS:=$(INCUS_EXTRA_DEPENDS)
  URL:=https://linuxcontainers.org/incus/
  DEPENDS:=$(INCUS_TARGET_DEPENDS) +libacl +libcap +libcowsql +liblxc +libsqlite3 +libudev-zero +libuv +libpthread \
	+lxc-common +lxc-configs +lxc-hooks +lxc-init +lxc-monitord +lxc-user-nic \
	+lxcfs $(INCUS_AGENT_DEPENDS) $(INCUS_VM_RUNTIME_DEPENDS) +rsync +squashfs-tools-unsquashfs $(INCUS_IDMAP_DEPENDS)
endef

ifeq ($(CONFIG_USE_APK),y)
define Package/incus/description
 Incus 7.0.2 LTS daemon, client, and VM runtime for LightHost on iStoreOS 25.
endef
else
define Package/incus/description
 Incus daemon and local command-line client for the LightHost system-container
 runtime. This package intentionally excludes QEMU and VM helper binaries.
endef
endif

define Package/incus-agent
  SECTION:=admin
  CATEGORY:=Administration
  TITLE:=LightHost Incus virtual-machine guest agent
  URL:=https://linuxcontainers.org/incus/
  DEPENDS:=@TARGET_x86_64
endef

define Package/incus-agent/description
 Version-locked Incus agent injected into virtual machines. On iStoreOS 25,
 the Incus runtime requires this matching package for VM agent support.
endef

ifeq ($(CONFIG_USE_APK),y)
define Package/incus/postinst
#!/bin/sh
if [ -z "$${IPKG_INSTROOT}" ]; then
	for mapping in /etc/subuid /etc/subgid; do
		[ ! -L "$${mapping}" ] || exit 1
		if [ ! -e "$${mapping}" ]; then
			printf '%s\n' 'root:1000000:1000000000' > "$${mapping}" || exit 1
			chmod 0644 "$${mapping}" || exit 1
		else
			[ -f "$${mapping}" ] || exit 1
		fi
	done
fi
exit 0
endef
endif

ifneq ($(CONFIG_USE_APK),y)
# The 24.10 source patches are already applied to the published payload.
define Build/Patch
endef

define Build/Compile
	test "$(ARCH)" = x86_64
	cd $(PKG_BUILD_DIR) && sha256sum -c PAYLOAD.SHA256
endef
else
INCUS_GO:=$(LIGHTHOST_GO_ROOT)/bin/go
INCUS_GO_CACHE:=$(TMP_DIR)/go-build-incus-$(PKG_VERSION)

define Build/Compile
	test "$(ARCH)" = x86_64
	test -x "$(INCUS_GO)"
	mkdir -p "$(PKG_BUILD_DIR)/bin" "$(INCUS_GO_CACHE)"
	cd "$(PKG_BUILD_DIR)" && \
		PATH="$(STAGING_DIR_HOST)/bin:$$$$PATH" \
		GOOS=linux GOARCH=amd64 GOAMD64=v1 \
		GOTOOLCHAIN=local GOPROXY=off GOSUMDB=off GOFLAGS=-mod=vendor \
		GOCACHE="$(INCUS_GO_CACHE)" CGO_ENABLED=1 \
		CC="$(TARGET_CC)" CXX="$(TARGET_CXX)" \
		CGO_CFLAGS="$(TARGET_CFLAGS) -Wno-error=format-nonliteral" \
		CGO_CPPFLAGS="$(TARGET_CPPFLAGS)" \
		CGO_CXXFLAGS="$(TARGET_CXXFLAGS)" \
		CGO_LDFLAGS="$(TARGET_LDFLAGS)" \
		CGO_LDFLAGS_ALLOW='(-Wl,-wrap,pthread_create)|(-Wl,-z,now)' \
		PKG_CONFIG="$(STAGING_DIR_HOST)/bin/pkg-config" \
		"$(INCUS_GO)" build -buildvcs=false -trimpath -tags libsqlite3 \
			-ldflags "-X $(INCUS_VERSION_PACKAGE).Version=$(INCUS_BUILD_VERSION)" \
			-o bin/incusd ./cmd/incusd
	cd "$(PKG_BUILD_DIR)" && \
		PATH="$(STAGING_DIR_HOST)/bin:$$$$PATH" \
		GOOS=linux GOARCH=amd64 GOAMD64=v1 \
		GOTOOLCHAIN=local GOPROXY=off GOSUMDB=off GOFLAGS=-mod=vendor \
		GOCACHE="$(INCUS_GO_CACHE)" CGO_ENABLED=1 \
		CC="$(TARGET_CC)" CXX="$(TARGET_CXX)" \
		CGO_CFLAGS="$(TARGET_CFLAGS) -Wno-error=format-nonliteral" \
		CGO_CPPFLAGS="$(TARGET_CPPFLAGS)" \
		CGO_CXXFLAGS="$(TARGET_CXXFLAGS)" \
		CGO_LDFLAGS="$(TARGET_LDFLAGS)" \
		CGO_LDFLAGS_ALLOW='(-Wl,-wrap,pthread_create)|(-Wl,-z,now)' \
		PKG_CONFIG="$(STAGING_DIR_HOST)/bin/pkg-config" \
		"$(INCUS_GO)" build -buildvcs=false -trimpath -tags libsqlite3 \
			-ldflags "-X $(INCUS_VERSION_PACKAGE).Version=$(INCUS_BUILD_VERSION)" \
			-o bin/incus ./cmd/incus
	cd "$(PKG_BUILD_DIR)" && \
		PATH="$(STAGING_DIR_HOST)/bin:$$$$PATH" \
		GOOS=linux GOARCH=amd64 GOAMD64=v1 \
		GOTOOLCHAIN=local GOPROXY=off GOSUMDB=off GOFLAGS=-mod=vendor \
		GOCACHE="$(INCUS_GO_CACHE)" CGO_ENABLED=0 \
		"$(INCUS_GO)" build -buildvcs=false -trimpath -tags agent,netgo \
			-ldflags "-X $(INCUS_VERSION_PACKAGE).Version=$(INCUS_BUILD_VERSION)" \
			-o bin/incus-agent ./cmd/incus-agent
endef
endif

define Package/incus/install
	$(INSTALL_DIR) $(1)/usr/bin $(1)/usr/sbin
	$(INSTALL_BIN) $(PKG_BUILD_DIR)/bin/incus $(1)/usr/bin/incus
	$(INSTALL_BIN) $(PKG_BUILD_DIR)/bin/incusd $(1)/usr/sbin/incusd
	find $(1) -type d -exec chmod g-s {} +
endef

define Package/incus-agent/install
	$(INSTALL_DIR) $(1)/usr/bin
	$(INSTALL_BIN) $(PKG_BUILD_DIR)/bin/incus-agent $(1)/usr/bin/incus-agent
	find $(1) -type d -exec chmod g-s {} +
endef

$(eval $(call BuildPackage,incus))
$(eval $(call BuildPackage,incus-agent))
