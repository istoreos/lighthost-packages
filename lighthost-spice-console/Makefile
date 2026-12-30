include $(TOPDIR)/rules.mk
ifeq ($(DUMP),1)
-include $(TOPDIR)/.config
endif
LIGHTHOST_ARCH:=$(if $(ARCH),$(ARCH),$(subst ",,$(CONFIG_TARGET_ARCH_PACKAGES)))

PKG_NAME:=lighthost-spice-console
PKG_VERSION:=0.3.0
ifeq ($(CONFIG_USE_APK),y)
ifeq ($(LIGHTHOST_ARCH),x86_64)
LIGHTHOST_CONSOLE_FROM_SOURCE?=$(if $(LIGHTHOST_SOURCE_ROOT),1,0)
PKG_RELEASE:=134
LIGHTHOST_CONSOLE_FROM_RELEASE:=$(if $(filter 1,$(LIGHTHOST_CONSOLE_FROM_SOURCE)),,1)
ifneq ($(LIGHTHOST_CONSOLE_FROM_SOURCE),1)
PKG_SOURCE:=lighthost-spice-console-$(PKG_VERSION)-r134-x86_64.tar.gz
PKG_SOURCE_URL:=https://github.com/istoreos/lighthost-packages/releases/download/lighthost-spice-console-v0.3.0-r134/
PKG_HASH:=ac226ba22ae5f3f0004a99f10d0e03a0be122a5f4bb8cbb87ca9da45d5581d70
endif
LIGHTHOST_CONSOLE_MINIMUM:=0.3.0-r134
else
PKG_RELEASE:=89
LIGHTHOST_CONSOLE_MINIMUM:=0.3.0-r89
endif
else
PKG_RELEASE:=87
endif
ifneq ($(LIGHTHOST_CONSOLE_FROM_RELEASE),1)
PKG_SOURCE:=lighthost-spice-console-$(PKG_VERSION)-r87-x86_64.tar.gz
PKG_SOURCE_URL:=https://github.com/istoreos/lighthost-packages/releases/download/lighthost-spice-console-v0.3.0-r87/
PKG_HASH:=d1196189dc0bc46eaa25677ee93d99aacc302c953ceda7f39def3a03e2c0f6db
endif
PKG_BUILD_DIR:=$(BUILD_DIR)/$(PKG_NAME)-$(PKG_VERSION)
PKG_MAINTAINER:=LinkEase <support@linkease.com>
PKG_LICENSE:=GPL-3.0-or-later LGPL-3.0-or-later
PKG_LICENSE_FILES:=$(if $(or $(LIGHTHOST_CONSOLE_FROM_SOURCE),$(LIGHTHOST_CONSOLE_FROM_RELEASE)),spice-console/)LICENSE $(if $(or $(LIGHTHOST_CONSOLE_FROM_SOURCE),$(LIGHTHOST_CONSOLE_FROM_RELEASE)),spice-console/)vendor/spice/COPYING $(if $(or $(LIGHTHOST_CONSOLE_FROM_SOURCE),$(LIGHTHOST_CONSOLE_FROM_RELEASE)),spice-console/)vendor/spice/COPYING.LESSER

include $(INCLUDE_DIR)/package.mk

define Package/lighthost-spice-console
  SECTION:=admin
  CATEGORY:=Administration
  TITLE:=LightHost SPICE graphical console
  URL:=https://github.com/linkease/linkease-lighthost
  DEPENDS:=+lighthost
  $(if $(CONFIG_USE_APK),EXTRA_DEPENDS:=lighthost (>=$(LIGHTHOST_CONSOLE_MINIMUM)))
  $(if $(filter y,$(CONFIG_USE_APK)),$(if $(LIGHTHOST_CONSOLE_FROM_SOURCE),,PKGARCH:=all))
endef

define Package/lighthost-spice-console/description
 Independently delivered GPL-3.0 graphical console adapter with the
 LGPL-3.0-or-later spice-html5 browser library.
endef

define Build/Configure
endef

ifeq ($(LIGHTHOST_CONSOLE_FROM_SOURCE),1)
define Build/Prepare
	rm -rf $(PKG_BUILD_DIR)
	test -f "$(LIGHTHOST_SOURCE_ROOT)/spice-console/index.html"
	$(INSTALL_DIR) $(PKG_BUILD_DIR)/spice-console
	$(CP) $(LIGHTHOST_SOURCE_ROOT)/spice-console/. $(PKG_BUILD_DIR)/spice-console/
endef

define Build/Compile
	test -f "$(PKG_BUILD_DIR)/spice-console/index.html"
endef
else ifeq ($(LIGHTHOST_CONSOLE_FROM_RELEASE),1)
define Build/Compile
	cd $(PKG_BUILD_DIR) && sha256sum -c PAYLOAD.SHA256
endef
else
define Build/Compile
	$(if $(CONFIG_USE_APK),,test "$(ARCH)" = x86_64)
	cd $(PKG_BUILD_DIR) && sha256sum -c PAYLOAD.SHA256
endef
endif

define Package/lighthost-spice-console/install
	$(INSTALL_DIR) $(1)/usr/share/lighthost/www/spice-console
	$(CP) $(PKG_BUILD_DIR)/spice-console/. $(1)/usr/share/lighthost/www/spice-console/
	find $(1)/usr/share/lighthost/www/spice-console -type d -exec chmod 0755 {} +
	find $(1)/usr/share/lighthost/www/spice-console -type f -exec chmod 0644 {} +
	find $(1) -type d -exec chmod g-s {} +
endef

$(eval $(call BuildPackage,lighthost-spice-console))

