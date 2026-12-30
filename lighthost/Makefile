include $(TOPDIR)/rules.mk
ifeq ($(DUMP),1)
-include $(TOPDIR)/.config
endif
LIGHTHOST_ARCH:=$(if $(ARCH),$(ARCH),$(subst ",,$(CONFIG_TARGET_ARCH_PACKAGES)))

PKG_NAME:=lighthost
PKG_VERSION:=0.3.0
ifeq ($(CONFIG_USE_APK),y)
ifeq ($(LIGHTHOST_ARCH),x86_64)
LIGHTHOST_CORE_FROM_SOURCE?=$(if $(LIGHTHOST_SOURCE_ROOT),1,0)
LIGHTHOST_PKG_RELEASE?=134
LIGHTHOST_INCUS_DEPENDS:=+incus
LIGHTHOST_INCUS_EXTRA_DEPENDS:=incus (>=7.0.2-r4)
LIGHTHOST_X86_FROM_RELEASE:=$(if $(filter 1,$(LIGHTHOST_CORE_FROM_SOURCE)),,1)
ifneq ($(LIGHTHOST_CORE_FROM_SOURCE),1)
PKG_SOURCE:=lighthost-$(PKG_VERSION)-r134-x86_64.tar.gz
PKG_SOURCE_URL:=https://github.com/istoreos/lighthost-packages/releases/download/lighthost-v0.3.0-r134/
PKG_HASH:=cb142dff7856902fc2b22d407d4ffe607ca2ddd5d000d29b6c1d15cbf4425382
endif
else
LIGHTHOST_PKG_RELEASE?=89
endif
PKG_RELEASE:=$(LIGHTHOST_PKG_RELEASE)
LIGHTHOST_TARGET_DEPENDS:=@(x86_64||aarch64)
LIGHTHOST_RUNTIME_DEPENDS:=+ca-bundle +curl +libsqlite3 +shadow-groupadd +shadow-useradd +block-mount +jsonfilter +mount-utils +libgcc
else
PKG_RELEASE:=88
LIGHTHOST_TARGET_DEPENDS:=@TARGET_x86_64
LIGHTHOST_RUNTIME_DEPENDS:=+ca-bundle +curl +coreutils-base64 +libsqlite3 +shadow-groupadd +shadow-useradd +block-mount +jsonfilter +mount-utils
PKG_SOURCE:=lighthost-$(PKG_VERSION)-r88-x86_64.tar.gz
PKG_SOURCE_URL:=https://github.com/istoreos/lighthost-packages/releases/download/lighthost-v0.3.0-r88/
PKG_HASH:=65662e0d5f8064e4bee5cfe85938b67a26a9cf78b8e7919606055c84f561d698
endif
PKG_BUILD_DIR:=$(BUILD_DIR)/$(PKG_NAME)-$(PKG_VERSION)
PKG_MAINTAINER:=LinkEase <support@linkease.com>
PKG_LICENSE:=UNLICENSED
PKG_BUILD_PARALLEL:=1

include $(INCLUDE_DIR)/package.mk

ifeq ($(CONFIG_USE_APK),y)
LIGHTHOST_GO:=$(LIGHTHOST_GO_ROOT)/bin/go
LIGHTHOST_GO_CACHE:=$(TMP_DIR)/go-build-lighthost-$(PKG_VERSION)-$(ARCH)
ifeq ($(ARCH),x86_64)
LIGHTHOST_GOARCH:=amd64
else ifeq ($(ARCH),aarch64)
LIGHTHOST_GOARCH:=arm64
else
LIGHTHOST_GOARCH:=unsupported
endif
endif

# Keep the pinned IPK binary and the Go-stripped APK binary unchanged.
RSTRIP:=:
STRIP:=:

define Package/lighthost
  SECTION:=admin
  CATEGORY:=Administration
  TITLE:=LightHost control plane
  URL:=https://github.com/linkease/linkease-lighthost
  DEPENDS:=$(LIGHTHOST_TARGET_DEPENDS) $(LIGHTHOST_RUNTIME_DEPENDS) $(LIGHTHOST_INCUS_DEPENDS)
  EXTRA_DEPENDS:=$(LIGHTHOST_INCUS_EXTRA_DEPENDS)
endef

define Package/lighthost/description
 LightHost manages an existing native Incus runtime through a non-root control
 daemon and a narrowly scoped root helper. Readiness checks enforce the runtime
 contract. S4 adds EXT4-compatible snapshots, isolated backups and custom data
 volumes. A unified runtime may include QEMU/KVM, while the public VM product
 capability remains disabled until its independent product gates pass.
endef

define Package/lighthost/conffiles
/etc/config/lighthost
/etc/lighthost/usb/allowlist.json
endef

define Package/lighthost/postinst
#!/bin/sh
if [ -z "$${IPKG_INSTROOT}" ]; then
	grep -q '^lighthost:' /etc/group || groupadd --system lighthost
	grep -q '^lighthost:' /etc/passwd || \
		useradd --system --gid lighthost --home-dir /var/run/lighthost \
			--shell /bin/false --no-create-home lighthost
	ubusd_pids="$$(pidof ubusd 2>/dev/null || true)"
	[ -z "$${ubusd_pids}" ] || kill -HUP $${ubusd_pids}
	[ ! -x /etc/init.d/rpcd ] || /etc/init.d/rpcd reload >/dev/null 2>&1 || true
	if [ -x /etc/init.d/lighthost ] && /etc/init.d/lighthost status >/dev/null 2>&1; then
		/etc/init.d/lighthost restart >/dev/null 2>&1 || \
			logger -t lighthost "service restart failed after package upgrade"
	fi
fi
exit 0
endef

define Package/lighthost/prerm
#!/bin/sh
if [ -z "$${IPKG_INSTROOT}" ] && [ -x /etc/init.d/lighthost ]; then
	/etc/init.d/lighthost stop >/dev/null 2>&1 || true
fi
exit 0
endef

define Package/lighthost/postrm
#!/bin/sh
if [ -z "$${IPKG_INSTROOT}" ]; then
	[ ! -x /etc/init.d/rpcd ] || /etc/init.d/rpcd reload >/dev/null 2>&1 || true
fi
exit 0
endef

# The x86_64 APK consumes a pinned public binary input without product source.
# ARM64 APK development still builds from a supplied source tree.
ifeq ($(CONFIG_USE_APK),y)
ifneq ($(LIGHTHOST_X86_FROM_RELEASE),1)
define Build/Prepare
	test "$(LIGHTHOST_GOARCH)" != unsupported
	test -f "$(LIGHTHOST_SOURCE_ROOT)/backend/go.mod"
	test -d "$(LIGHTHOST_SOURCE_ROOT)/backend/vendor"
	$(INSTALL_DIR) $(PKG_BUILD_DIR)/backend $(PKG_BUILD_DIR)/release
	$(CP) $(LIGHTHOST_SOURCE_ROOT)/backend/. $(PKG_BUILD_DIR)/backend/
	$(if $(filter x86_64,$(ARCH)),$(CP) $(LIGHTHOST_SOURCE_ROOT)/release/vm-media-sources.x86_64-2410.lock.tsv $(PKG_BUILD_DIR)/release/)
	python3 "$(LIGHTHOST_SOURCE_ROOT)/scripts/release/go-dependency-notices.py" \
		--vendor "$(PKG_BUILD_DIR)/backend/vendor" --output "$(PKG_BUILD_DIR)/go-dependency-notices"
endef
endif
endif

define Build/Configure
endef

ifeq ($(LIGHTHOST_X86_FROM_RELEASE),1)
define Build/Compile
	test "$(ARCH)" = x86_64
	cd $(PKG_BUILD_DIR) && sha256sum -c PAYLOAD.SHA256
endef
else ifeq ($(CONFIG_USE_APK),y)
define Build/Compile
	test -x "$(LIGHTHOST_GO)"
	$(INSTALL_DIR) $(PKG_BUILD_DIR)/bin $(LIGHTHOST_GO_CACHE)
	cd $(PKG_BUILD_DIR)/backend && \
		PATH="$(STAGING_DIR_HOST)/bin:$$$$PATH" \
		GOOS=linux GOARCH=$(LIGHTHOST_GOARCH) GOAMD64=v1 \
		GOTOOLCHAIN=local GOPROXY=off GOSUMDB=off GOFLAGS=-mod=vendor \
		GOCACHE="$(LIGHTHOST_GO_CACHE)" CGO_ENABLED=1 \
		CC="$(TARGET_CC)" CXX="$(TARGET_CXX)" \
		CGO_CFLAGS="$(TARGET_CFLAGS)" CGO_CPPFLAGS="$(TARGET_CPPFLAGS)" \
		CGO_CXXFLAGS="$(TARGET_CXXFLAGS)" CGO_LDFLAGS="$(TARGET_LDFLAGS)" \
		"$(LIGHTHOST_GO)" build -buildvcs=false -trimpath \
			-ldflags "-s -w -X main.releaseID=$(PKG_VERSION)-r$(PKG_RELEASE)" \
			-o $(PKG_BUILD_DIR)/bin/lighthost ./cmd/lighthost
	cd $(PKG_BUILD_DIR)/backend && \
		GOOS=linux GOARCH=$(LIGHTHOST_GOARCH) GOAMD64=v1 \
		GOTOOLCHAIN=local GOPROXY=off GOSUMDB=off GOFLAGS=-mod=vendor \
		GOCACHE="$(LIGHTHOST_GO_CACHE)" CGO_ENABLED=0 \
		"$(LIGHTHOST_GO)" build -buildvcs=false -trimpath -ldflags "-s -w" \
			-o $(PKG_BUILD_DIR)/bin/lighthost-vm-pilot-policy ./cmd/lighthost-vm-pilot-policy
endef
else
define Build/Compile
	test "$(ARCH)" = x86_64
	cd $(PKG_BUILD_DIR) && sha256sum -c PAYLOAD.SHA256
endef
endif

define Package/lighthost/install
	$(INSTALL_DIR) $(1)/usr/sbin $(1)/usr/bin $(1)/usr/share/lighthost \
		$(1)/etc/init.d $(1)/etc/config $(1)/usr/share/acl.d
	$(INSTALL_BIN) $(PKG_BUILD_DIR)/bin/lighthost $(1)/usr/sbin/lighthost
	$(INSTALL_BIN) $(PKG_BUILD_DIR)/bin/lighthost-vm-pilot-policy $(1)/usr/bin/lighthost-vm-pilot-policy
	$(INSTALL_BIN) ./files/lighthost-vm-pilot-policy $(1)/usr/sbin/lighthost-vm-pilot-policy
	$(INSTALL_BIN) ./files/lighthost.init $(1)/etc/init.d/lighthost
	$(if $(CONFIG_USE_APK),patch -d $(1)/etc/init.d -p1 < ./files/lighthost-apk-init.patch && rm -f $(1)/etc/init.d/lighthost.orig)
	$(if $(filter y-x86_64,$(CONFIG_USE_APK)-$(ARCH)),$(INSTALL_BIN) ./files/lighthost-incus-apk.init $(1)/etc/init.d/lighthost-incus)
	$(INSTALL_BIN) ./files/lighthost-ready $(1)/usr/bin/lighthost-ready
	$(if $(filter y,$(CONFIG_USE_APK)),$(INSTALL_BIN) ./files/lighthost-runtime-prepare $(1)/usr/sbin/lighthost-runtime-prepare)
	$(INSTALL_BIN) ./files/lighthost-diagnostics $(1)/usr/sbin/lighthost-diagnostics
	$(INSTALL_BIN) ./files/lighthost-purge $(1)/usr/sbin/lighthost-purge
	$(INSTALL_BIN) ./files/lighthost-repository-resolve $(1)/usr/sbin/lighthost-repository-resolve
	$(INSTALL_CONF) ./files/lighthost.config $(1)/etc/config/lighthost
	$(INSTALL_DIR) $(1)/etc/lighthost/usb
	chmod 0750 $(1)/etc/lighthost/usb
	$(INSTALL_CONF) ./files/usb-allowlist.json $(1)/etc/lighthost/usb/allowlist.json
	$(INSTALL_DATA) ./files/lighthost-ubus-acl.json $(1)/usr/share/acl.d/lighthost.json
	$(if $(filter y-x86_64,$(CONFIG_USE_APK)-$(ARCH)),$(INSTALL_DATA) ./files/release-apk.env $(1)/usr/share/lighthost/release-apk.env)
	$(if $(CONFIG_USE_APK),$(if $(filter aarch64,$(ARCH)),$(INSTALL_DATA) ./files/images.aarch64-2512.lock.tsv $(1)/usr/share/lighthost/images.aarch64-2512.lock.tsv,$(INSTALL_DATA) ./files/images.x86_64-2512.lock.tsv $(1)/usr/share/lighthost/images.x86_64-2512.lock.tsv),$(INSTALL_DATA) $(PKG_BUILD_DIR)/release/images.x86_64-2410.lock.tsv $(1)/usr/share/lighthost/images.x86_64-2410.lock.tsv)
	$(if $(CONFIG_USE_APK),$(if $(filter x86_64,$(ARCH)),$(INSTALL_DATA) $(PKG_BUILD_DIR)/release/vm-media-sources.x86_64-2410.lock.tsv $(1)/usr/share/lighthost/vm-media-sources.x86_64-2410.lock.tsv,),$(INSTALL_DATA) $(PKG_BUILD_DIR)/release/vm-media-sources.x86_64-2410.lock.tsv $(1)/usr/share/lighthost/vm-media-sources.x86_64-2410.lock.tsv)
	$(INSTALL_DIR) $(1)/usr/share/lighthost/licenses
	$(if $(CONFIG_USE_APK),$(INSTALL_DATA) $(PKG_BUILD_DIR)/$(if $(filter 1,$(LIGHTHOST_CORE_FROM_SOURCE)),go-dependency-notices,$(if $(filter x86_64,$(ARCH)),licenses,go-dependency-notices))/* $(1)/usr/share/lighthost/licenses/,)
	$(if $(CONFIG_USE_APK),,$(CP) $(PKG_BUILD_DIR)/licenses/. $(1)/usr/share/lighthost/licenses/)
	printf '%s\n' '$(PKG_VERSION)-r$(PKG_RELEASE)' > $(1)/usr/share/lighthost/release
	find $(1) -type d -exec chmod g-s {} +
endef

$(eval $(call BuildPackage,lighthost))
