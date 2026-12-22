include $(TOPDIR)/rules.mk

PKG_NAME:=libtpms
PKG_VERSION:=0.10.2
PKG_RELEASE:=2

PKG_SOURCE:=$(PKG_NAME)-$(PKG_VERSION).tar.gz
PKG_SOURCE_URL:=https://codeload.github.com/stefanberger/libtpms/tar.gz/refs/tags/v$(PKG_VERSION)?
PKG_HASH:=edac03680f8a4a1c5c1d609a10e3f41e1a129e38ff5158f0c8deaedc719fb127
PKG_BUILD_DIR:=$(BUILD_DIR)/$(PKG_NAME)-$(PKG_VERSION)

PKG_MAINTAINER:=LinkEase <support@linkease.com>
PKG_LICENSE:=BSD-3-Clause
PKG_LICENSE_FILES:=LICENSE
PKG_FIXUP:=autoreconf
PKG_INSTALL:=1
PKG_BUILD_PARALLEL:=1

include $(INCLUDE_DIR)/package.mk

define Package/libtpms
  SECTION:=libs
  CATEGORY:=Libraries
  TITLE:=TPM 2.0 software emulation library
  URL:=https://github.com/stefanberger/libtpms
  DEPENDS:=+libopenssl
endef

CONFIGURE_ARGS += \
	--disable-static \
	--enable-shared \
	--without-tpm1 \
	--with-tpm2 \
	--with-openssl

define Build/InstallDev
	$(INSTALL_DIR) $(1)/usr/include/libtpms $(1)/usr/lib/pkgconfig $(1)/usr/lib
	$(CP) $(PKG_INSTALL_DIR)/usr/include/libtpms/. $(1)/usr/include/libtpms/
	$(INSTALL_DATA) $(PKG_INSTALL_DIR)/usr/lib/pkgconfig/libtpms.pc $(1)/usr/lib/pkgconfig/
	$(CP) $(PKG_INSTALL_DIR)/usr/lib/libtpms.so* $(1)/usr/lib/
endef

define Package/libtpms/install
	$(INSTALL_DIR) $(1)/usr/lib $(1)/usr/share/licenses/libtpms
	$(CP) $(PKG_INSTALL_DIR)/usr/lib/libtpms.so.* $(1)/usr/lib/
	$(INSTALL_DATA) $(PKG_BUILD_DIR)/LICENSE $(1)/usr/share/licenses/libtpms/
	find $(1) -type d -exec chmod 0755 {} +
endef

$(eval $(call BuildPackage,libtpms))
