# Incus 7.0 固定镜像发布

## 当前本地测试方式

四个镜像和校验文件已存于本机 `/projects/sda3-projects/lighthost-images/`。
`sha256sum -c SHA256SUMS` 与 `python3 verify-local.py` 均通过。测试机
`root@192.168.9.211` 已直接导入全部四个镜像；LightHost r103 将它们识别为
`available`，创建容器和 Debian VM 无需下载地址。`image_remote_url` 保持为空。
本机目录中的 `README.md` 与 `LOCAL-IMPORT.tsv` 给出离线导入映射。

以下 HTTPS 发布步骤留待未来统一镜像服务上线时使用。

## 当前产物

四个经过 SHA-256 和 Incus 指纹双重校验的镜像已在构建服务器暂存：

`/builders/projects/lighthost/releases/istoreos25-incus7-images-20261222-01/`

这个目录是一个完整的 Incus SimpleStreams 静态站点。上传时保留 `images/` 和 `streams/v1/` 的相对路径，不能单独上传磁盘文件或改名。`streams/v1/index.json` 是入口。四个固定指纹见 `lighthost/files/images.x86_64-2512.lock.tsv`。该目录暂存，不代表已经对设备发布。

## LinkEase 需要准备什么

1. 准备一个可以公开读取的 HTTPS 静态文件地址，例如 `https://downloads.example.com/lighthost/images/20261222/`。这个地址就是“HTTPS 基础地址”；无需 API、登录或数据库。
2. 准备该地址对应的文件位置。例如对象存储桶中的 `lighthost/images/20261222/` 前缀，或 Nginx 服务器的 `/srv/www/lighthost/images/20261222/` 目录。这就是“可上传的位置”。该位置需要约 1 GiB 空间。
3. 将暂存目录的**内容**原样上传到该位置；发布后不要覆盖其中的文件。后续版本使用新路径，以保留已经被固定指纹引用的旧版本。
4. 在浏览器或终端验证 `https://…/streams/v1/index.json` 返回 JSON，且 `https://…/streams/v1/images.json` 和 `images/` 下的文件都可以直接下载。

若采用已有的 Nginx 服务器，一个示例是：

```sh
rsync -a /builders/projects/lighthost/releases/istoreos25-incus7-images-20261222-01/ \
  webserver:/srv/www/lighthost/images/20261222/
```

需要由现有站点把 `/srv/www/lighthost/images/20261222/` 映射到上述 HTTPS 地址。对象存储也可以，只需保证 URL 路径与文件树一致。

## 发布前验收

在一台安装了 Incus 7 的机器上执行：

```sh
incus remote add lighthost-images https://downloads.example.com/lighthost/images/20261222/ --protocol=simplestreams
incus image list lighthost-images:
```

列表必须包含四个锁定指纹。设备上的 LightHost APK 使用同一镜像锁文件；设置以下配置后，服务启动时会把远端写到 p5 管理卷内的 Incus 客户端配置中：

```sh
uci set lighthost.@lighthost[0].image_remote_url='https://downloads.example.com/lighthost/images/20261222/'
uci commit lighthost
/etc/init.d/lighthost restart
```

在真实地址确定前，保持 `image_remote_url` 为空。LightHost 仍可使用已经本地导入、且指纹匹配的镜像。固定指纹允许检测镜像内容是否被替换，但 HTTPS 站点仍须保持发布文件不可变。
