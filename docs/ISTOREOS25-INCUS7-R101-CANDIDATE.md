# iStoreOS 25 / Incus 7.0.2 / LightHost r101 候选版

构建机：`abc@192.168.9.19:7022`。APK 包位于：

`/builders/projects/lighthost/releases/istoreos25-incus7-r4-lighthost-r101-20261222-01/`

该目录有 25 个 APK 和 `SHA256SUMS`；尚未生成签名软件源索引。Incus 与 thin 工具沿用已经在 `root@192.168.9.211` 验证的 r4/r2 版本。LightHost r101 的 SHA-256 是 `94a47ab232f291e897e43c332d1a4722dfdc72bc5d76856fa9e9ac1b8e11f8e1`。

r101 把 x86_64 APK 的固定镜像目录切换到 LinkEase 镜像远端 `lighthost-images`。四个镜像文件、SimpleStreams 索引和校验清单暂存在：

`/builders/projects/lighthost/releases/istoreos25-incus7-images-20261222-01/`

这个目录约 968 MiB。归档脚本确认八个上游文件各自的 SHA-256 及四个合并指纹；`incus-simplestreams verify` 和发布目录的 `SHA256SUMS` 均通过。镜像站点的部署步骤见 `docs/ISTOREOS25-INCUS7-IMAGE-MIRROR.md`。

## 已通过

- LightHost r101 从固定的产品源码快照和 Go 1.26.7 构建，APK 包成功生成；29 项软件包测试通过。
- r101 的镜像锁与归档计划在 ID、类型、别名、指纹上逐项一致。
- 测试机 `192.168.9.211` 已从归档导入四个镜像，Incus 实际返回的四个完整指纹与锁文件一致。`apk add --simulate --no-network` 只解析出 LightHost r100→r101 一个升级；实际升级成功，`lighthost-ready` 返回 `ready`，两个守护进程均加载了新目录，其中 root helper 的 `INCUS_CONF` 位于 p5 管理卷。五个原有实例仍在且均保持停止。导入暂存文件已从 p5 清除，镜像本身保留。
- 使用新 Ubuntu 24.04 固定镜像在 p6 LVM 池启动了一台临时容器，容器内读到 Ubuntu 24.04.5 LTS；停止后临时容器自动删除，原有五个实例仍在。
- 旧候选版 r100 的 Incus 7.0.2、五个原有实例、p5/p6 存储和 Linux VM 快照还原已在测试机上通过；详见 `docs/ISTOREOS25-INCUS7-R4-CANDIDATE.md`。

## 仍需验收

- 使用新目录的 LightHost API 正式创建流程；本地镜像已导入，仍需验证产品 API 操作。
- 固件 `lighthost` profile 的完整镜像构建及最终 manifest/kernel config 验证。当前内核新启用模块引出了未覆盖的 Kconfig 项，三次构建循环均停在配置同步，尚无可发布固件镜像。
- LinkEase HTTPS 镜像地址、不可变上传位置、签名 APK 源以及 Windows VM/Quickstart UI 的用户验收。

这些门槛完成前，候选版不能作为正式上线版本。
