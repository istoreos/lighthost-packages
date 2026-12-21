include $(TOPDIR)/rules.mk

PKG_NAME:=thin-provisioning-tools
PKG_VERSION:=1.3.4
PKG_RELEASE:=1
PKG_SOURCE:=$(PKG_NAME)-$(PKG_VERSION)-vendored.tar.gz
PKG_SOURCE_URL:=https://github.com/istoreos/lighthost-packages/releases/download/thin-provisioning-tools-v1.3.4-lighthost.1/
PKG_HASH:=dea82dfdb17d051bae1c9d5895826cc44b6fb47115949e1c06de450b7a49c86d
PKG_BUILD_DIR:=$(BUILD_DIR)/$(PKG_NAME)-$(PKG_VERSION)
PKG_MAINTAINER:=LinkEase <support@linkease.com>
PKG_LICENSE:=GPL-3.0-only
PKG_LICENSE_FILES:=COPYING
PKG_BUILD_PARALLEL:=1

include $(INCLUDE_DIR)/package.mk

THIN_RUSTUP_HOME?=$(HOME)/.rustup
THIN_CARGO_HOME?=$(HOME)/.cargo
THIN_CARGO_TARGET_DIR?=$(PKG_BUILD_DIR)/target
THIN_LIBCLANG_PATH?=/usr/lib/llvm-18/lib
THIN_TARGET_CC:=$(TOOLCHAIN_DIR)/bin/$(TARGET_CROSS)gcc

define Package/thin-provisioning-tools
  SECTION:=utils
  CATEGORY:=Utilities
  TITLE:=Device-mapper thin metadata tools
  URL:=https://github.com/jthornber/thin-provisioning-tools
  DEPENDS:=@TARGET_x86_64 +libdevmapper +libudev-zero +libgcc1
endef

define Package/thin-provisioning-tools/description
 Thin metadata check, sizing, repair and restore tools for LVM and Quickstart.
endef

define Build/Compile
	test -x "$(THIN_CARGO_HOME)/bin/cargo"
	test -r "$(STAGING_DIR)/usr/lib/pkgconfig/libdevmapper.pc"
	$(INSTALL_DIR) $(PKG_BUILD_DIR)/.pkgconfig $(THIN_CARGO_TARGET_DIR)
	ln -sf "$(STAGING_DIR)/usr/lib/pkgconfig/libdevmapper.pc" $(PKG_BUILD_DIR)/.pkgconfig/devmapper.pc
	cd $(PKG_BUILD_DIR) && \
		RUSTUP_HOME="$(THIN_RUSTUP_HOME)" CARGO_HOME="$(THIN_CARGO_HOME)" \
		CARGO_TARGET_DIR="$(THIN_CARGO_TARGET_DIR)" \
		CARGO_TARGET_X86_64_UNKNOWN_LINUX_MUSL_LINKER="$(THIN_TARGET_CC)" \
		CC_x86_64_unknown_linux_musl="$(THIN_TARGET_CC)" \
		STAGING_DIR="$(TOPDIR)/staging_dir" \
		PKG_CONFIG_ALLOW_CROSS=1 PKG_CONFIG_SYSROOT_DIR="$(STAGING_DIR)" \
		PKG_CONFIG_LIBDIR="$(PKG_BUILD_DIR)/.pkgconfig:$(STAGING_DIR)/usr/lib/pkgconfig" \
		LIBCLANG_PATH="$(THIN_LIBCLANG_PATH)" \
		BINDGEN_EXTRA_CLANG_ARGS="--target=x86_64-linux-musl -isystem $(TOOLCHAIN_DIR)/include -isystem $(STAGING_DIR)/usr/include" \
		RUSTFLAGS="-C target-feature=-crt-static -L native=$(STAGING_DIR)/usr/lib" \
		"$(THIN_CARGO_HOME)/bin/cargo" build --release --frozen \
			--target x86_64-unknown-linux-musl --bin pdata_tools -j 2
endef

define Package/thin-provisioning-tools/install
	$(INSTALL_DIR) $(1)/usr/sbin
	$(INSTALL_BIN) $(THIN_CARGO_TARGET_DIR)/x86_64-unknown-linux-musl/release/pdata_tools $(1)/usr/sbin/pdata_tools
	for tool in cache_check cache_dump cache_metadata_size cache_repair cache_restore cache_writeback \
		thin_check thin_delta thin_dump thin_ls thin_repair thin_restore thin_rmap thin_metadata_size \
		thin_metadata_pack thin_metadata_unpack thin_migrate thin_trim era_check era_dump era_invalidate era_restore; do \
		ln -s pdata_tools $(1)/usr/sbin/$$$$tool; \
	done
	find $(1) -type d -exec chmod g-s {} +
endef

$(eval $(call BuildPackage,thin-provisioning-tools))
