include $(TOPDIR)/rules.mk

PKG_NAME:=swtpm
PKG_VERSION:=0.10.2
PKG_RELEASE:=1

PKG_SOURCE:=$(PKG_NAME)-$(PKG_VERSION).tar.gz
PKG_SOURCE_URL:=https://codeload.github.com/stefanberger/swtpm/tar.gz/refs/tags/v$(PKG_VERSION)?
PKG_HASH:=f61cf6f1e9bbcb4cefb30b70cafaf1c4df54c6961e65cfa63830e8ad0e220134
PKG_BUILD_DIR:=$(BUILD_DIR)/$(PKG_NAME)-$(PKG_VERSION)

PKG_MAINTAINER:=LinkEase <support@linkease.com>
PKG_LICENSE:=BSD-3-Clause
PKG_LICENSE_FILES:=LICENSE
PKG_FIXUP:=autoreconf
PKG_INSTALL:=1
PKG_BUILD_PARALLEL:=1

include $(INCLUDE_DIR)/package.mk

define Package/swtpm
  SECTION:=utils
  CATEGORY:=Utilities
  TITLE:=Software TPM 2.0 emulator for QEMU/Incus
  URL:=https://github.com/stefanberger/swtpm
  DEPENDS:=+libtpms +libopenssl +libtasn1 +glib2 +json-glib +libgmp
endef

CONFIGURE_ARGS += \
	--disable-tests \
	--disable-hardening \
	--with-openssl \
	--without-cuse \
	--without-gnutls \
	--without-seccomp \
	--without-selinux \
	--with-tss-user=root \
	--with-tss-group=root \
	--enable-default-pcr-banks=sha256

define Package/swtpm/install
	$(INSTALL_DIR) $(1)/usr/bin $(1)/usr/lib $(1)/usr/share/licenses/swtpm
	$(INSTALL_BIN) $(PKG_INSTALL_DIR)/usr/bin/swtpm $(1)/usr/bin/
	$(CP) $(PKG_INSTALL_DIR)/usr/lib/swtpm/libswtpm_libtpms.so.* $(1)/usr/lib/
	$(INSTALL_DATA) $(PKG_BUILD_DIR)/LICENSE $(1)/usr/share/licenses/swtpm/
	find $(1) -type d -exec chmod 0755 {} +
endef

$(eval $(call BuildPackage,swtpm))
