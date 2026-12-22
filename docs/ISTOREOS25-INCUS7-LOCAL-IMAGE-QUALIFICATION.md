# Incus 7 本地固定镜像功能验收（2026-12-22）

## 输入与目标

- 本机归档：`/projects/sda3-projects/lighthost-images/`，约 969 MiB。含四个镜像、SimpleStreams 索引、`SHA256SUMS`、离线导入映射与校验脚本。
- 测试机：`root@192.168.9.211`，iStoreOS 25.12.6 / Linux 6.12.112，Incus `7.0.2-r4`、LightHost `0.3.0-r103`。
- p5 EXT4 承载 LightHost/Incus 管理数据，p6 的 `qs_host_56d5eca55eb2d87d` LVM thin 池承载实例磁盘。`image_remote_url` 为空；镜像不经网络远端下载。

## 实测结果

1. 本机归档的 13 个原始文件通过 `sha256sum -c SHA256SUMS`；`verify-local.py` 将四对 metadata 与 squashfs/qcow2 合并计算，全部匹配发布锁文件中的完整 Incus 指纹。
2. 目标机已离线导入四个镜像。LightHost 的 `GET /images` 将四个固定指纹全部报告为 `available`。
3. 经 LightHost 本机 acceptance API 提交 Ubuntu 24.04 容器创建，Operation 为 `succeeded`；`GET /environments/{id}` 报告 `running/healthy`，来宾获得 `192.168.100.208`。同一 API 的停止与删除操作均成功。
4. Debian 12 cloud VM 首次创建暴露 p6 池默认根盘 1 GiB 小于镜像 4 GiB 的问题。产品源码提交 `97d049a` 给镜像 VM 配置 16 GiB 默认根盘，LightHost r102 实机复测：Operation 为 `succeeded`，`running/healthy`，来宾代理读到 Debian 12，来宾获得 `192.168.100.241`，接口显示 `rootDiskBytes.requested=17179869184`。停止与删除操作均成功。
5. r103 的 APK 升级脚本修正服务热升级：安装前 LightHost PID 为 `13287 13286`，安装后自动变为 `19021 19020`；`lighthost-ready` 返回 `ready`，四个镜像仍为 `available`。
6. 测试创建的成功及失败记录均已通过产品 API 删除。LightHost 环境列表为空；Incus 实例列表只剩原有五个，均停止。未更改原有实例。

## 构建与测试

r103 APK SHA-256：`278a6269b465005b39973ae985f36917484776c2c5c8d3e883fad70705e23581`。25 个 APK 与校验清单在构建机：

`/builders/projects/lighthost/releases/istoreos25-incus7-r4-lighthost-r103-20261222-01/`

Core 源码由产品仓库 `97d049a` 构建，归一化源码 SHA-256 为 `23792dc7699aa7660beeb8b4efe6bb0d5af9f5bb02d3bfd10fb377f393e8a85e`。本机 Go `internal/environment` 与 `adapters/httpapi` 包测试通过；`adapters/incusruntime` 的创建路径测试通过。运行整个 `adapters/incusruntime` 包时，较早的快照清理测试在 10 分钟后超时，因此该包的全量测试尚未通过。实机创建、来宾、停止与删除路径已通过。

## 尚未完成的上线门槛

用户已明确将统一镜像下载地址留待以后；当前资格只覆盖已离线导入镜像的测试机。固件 `lighthost` profile 的完整镜像编译尚未通过 Kconfig 同步；签名 APK 源、Windows VM 与 Quickstart WEB UI 验收也未完成。RAID 实盘测试按用户要求推迟。上述项目完成前，本记录不构成最终上线批准。
