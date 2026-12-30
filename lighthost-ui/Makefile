include $(TOPDIR)/rules.mk
ifeq ($(DUMP),1)
-include $(TOPDIR)/.config
endif
LIGHTHOST_ARCH:=$(if $(ARCH),$(ARCH),$(subst ",,$(CONFIG_TARGET_ARCH_PACKAGES)))

PKG_NAME:=lighthost-ui
PKG_VERSION:=0.3.0
ifeq ($(CONFIG_USE_APK),y)
ifeq ($(LIGHTHOST_ARCH),x86_64)
LIGHTHOST_UI_FROM_SOURCE?=$(if $(LIGHTHOST_SOURCE_ROOT),1,0)
PKG_RELEASE:=134
LIGHTHOST_UI_FROM_RELEASE:=$(if $(filter 1,$(LIGHTHOST_UI_FROM_SOURCE)),,1)
ifneq ($(LIGHTHOST_UI_FROM_SOURCE),1)
PKG_SOURCE:=lighthost-ui-$(PKG_VERSION)-r134-x86_64.tar.gz
PKG_SOURCE_URL:=https://github.com/istoreos/lighthost-packages/releases/download/lighthost-ui-v0.3.0-r134/
PKG_HASH:=46d6b86d32868ceb1ff689b6e74e12d3c04c164f0981e03cae8e5e9f2643672e
endif
LIGHTHOST_UI_EXTRA_DEPENDS:=lighthost (>=0.3.0-r134), lighthost-spice-console (>=0.3.0-r134)
else
PKG_RELEASE:=90
LIGHTHOST_UI_EXTRA_DEPENDS:=lighthost (>=0.3.0-r89), lighthost-spice-console (>=0.3.0-r89)
endif
else
PKG_RELEASE:=87.2
endif
ifneq ($(LIGHTHOST_UI_FROM_RELEASE),1)
PKG_SOURCE:=lighthost-ui-$(PKG_VERSION)-r87.2-x86_64.tar.gz
PKG_SOURCE_URL:=https://github.com/istoreos/lighthost-packages/releases/download/lighthost-ui-v0.3.0-r87.2/
PKG_HASH:=0b7243702f7dc52e40e01b994702c8e4964294440cef39eb6b2ff5e110b5f692
endif
PKG_BUILD_DIR:=$(BUILD_DIR)/$(PKG_NAME)-$(PKG_VERSION)
PKG_MAINTAINER:=LinkEase <support@linkease.com>
PKG_LICENSE:=UNLICENSED

include $(INCLUDE_DIR)/package.mk

define Package/lighthost-ui
  SECTION:=admin
  CATEGORY:=Administration
  TITLE:=LightHost LinkEase Desktop interface
  URL:=https://github.com/linkease/linkease-lighthost
  DEPENDS:=+lighthost +lighthost-spice-console +linkease-app-entry
  EXTRA_DEPENDS:=$(LIGHTHOST_UI_EXTRA_DEPENDS)
  $(if $(filter y,$(CONFIG_USE_APK)),$(if $(LIGHTHOST_UI_FROM_SOURCE),,PKGARCH:=all))
endef

define Package/lighthost-ui/description
 React interface and LinkEaseFull plugin manifest for the LightHost control plane.
endef

ifeq ($(CONFIG_USE_APK),y)
define Package/lighthost-ui/prerm
#!/bin/sh
if [ -z "$${IPKG_INSTROOT}" ]; then
	link=/usr/share/linkeasefull/desktop-apps.d/25-lighthost-plugin.json
	[ "$$(readlink "$${link}" 2>/dev/null)" != "/usr/share/lighthost/lighthost-plugin.json" ] || rm -f "$${link}"
	link=/usr/share/linkease/apps.d/25-lighthost-plugin.json
	[ "$$(readlink "$${link}" 2>/dev/null)" != "/usr/share/lighthost/lighthost-plugin.json" ] || rm -f "$${link}"
fi
exit 0
endef
else
define Package/lighthost-ui/prerm
#!/bin/sh
if [ -z "$${IPKG_INSTROOT}" ]; then
	link=/usr/share/linkeasefull/desktop-apps.d/25-lighthost-plugin.json
	[ "$$(readlink "$${link}" 2>/dev/null)" != "/usr/share/lighthost/lighthost-plugin.json" ] || rm -f "$${link}"
fi
exit 0
endef
endif

define Build/Configure
endef

ifeq ($(LIGHTHOST_UI_FROM_SOURCE),1)
define Build/Prepare
	rm -rf $(PKG_BUILD_DIR)
	test -f "$(LIGHTHOST_SOURCE_ROOT)/frontend/dist/index.html"
	$(INSTALL_DIR) $(PKG_BUILD_DIR)/frontend-dist
	$(CP) $(LIGHTHOST_SOURCE_ROOT)/frontend/dist/. $(PKG_BUILD_DIR)/frontend-dist/
endef

define Build/Compile
	test -f "$(PKG_BUILD_DIR)/frontend-dist/index.html"
endef
else ifeq ($(LIGHTHOST_UI_FROM_RELEASE),1)
define Build/Compile
	cd $(PKG_BUILD_DIR) && sha256sum -c PAYLOAD.SHA256
endef
else
define Build/Compile
	$(if $(CONFIG_USE_APK),,test "$(ARCH)" = x86_64)
	cd $(PKG_BUILD_DIR) && sha256sum -c PAYLOAD.SHA256
endef
endif

define Package/lighthost-ui/install
	$(INSTALL_DIR) $(1)/usr/share/lighthost/www \
		$(1)/usr/share/linkeasefull/desktop-apps.d
	$(if $(CONFIG_USE_APK),$(INSTALL_DIR) $(1)/usr/share/linkease/apps.d)
	$(CP) $(PKG_BUILD_DIR)/frontend-dist/. $(1)/usr/share/lighthost/www/
	find $(1)/usr/share/lighthost/www -type d -exec chmod 0755 {} +
	find $(1)/usr/share/lighthost/www -type f -exec chmod 0644 {} +
	$(INSTALL_DATA) ./files/logo.svg $(1)/usr/share/lighthost/www/logo.svg
	$(INSTALL_DATA) ./files/lighthost-plugin.json $(1)/usr/share/lighthost/lighthost-plugin.json
	ln -sf /usr/share/lighthost/lighthost-plugin.json \
		$(1)/usr/share/linkeasefull/desktop-apps.d/25-lighthost-plugin.json
	$(if $(CONFIG_USE_APK),ln -sf /usr/share/lighthost/lighthost-plugin.json $(1)/usr/share/linkease/apps.d/25-lighthost-plugin.json)
	find $(1) -type d -exec chmod g-s {} +
endef

$(eval $(call BuildPackage,lighthost-ui))

