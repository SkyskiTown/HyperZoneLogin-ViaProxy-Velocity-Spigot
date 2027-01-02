# 客户端版本与 PlaceholderAPI（0012-C6P 实验性功能）

**目前仅用于隔离的联机验收，不是正式发布版本。原有项目的登录安全和旧版支持验收条件不变。**

## 数据来源

ViaProxy 捕获转换之前的实际客户端协议号 → 独立签名的版本信息 → Velocity 已验证的连接会话 → 原有认证和准入成功之后的 Spigot Player → PlaceholderAPI。

版本信息仅用于展示，不能用于授权、身份认证或访问控制。客户端协议号可能对应多个 Minecraft 小版本，版本值采用 ViaProxy 注册表的真实标签；例如 47 为 1.8.x，5 为 1.7.6-1.7.10。

| Placeholder | 含义 | 示例 |
|---|---|---|
| %hzlvps_client_version% | 转换前客户端的版本或版本范围 | 1.7.6-1.7.10 |
| %hzlvps_client_protocol% | 转换前客户端协议号 | 5 |
| %hzlvps_server_version% | 已验证的目标服务端版本 | 26.4 |

没有可信的版本信息、不是经由已配置 ViaProxy 进入、或连接已经退出时，三个值统一返回 unknown，不伪造后端版本为客户端版本。无效参数不被替换。

## 适用条件与依赖

- 必须使用相互匹配的 C6P ViaProxy、Velocity、Spigot 自有实验性插件与已锁定的原版服务器/代理依赖。不能单独安装扩展就获得远端客户端版本。
- Spigot 上另装官方 PlaceholderAPI 2.12.3 和自有 HZLVPSVersionPlaceholders，后者不需要 Paper 或额外的扩展下载。
- 独立版本元数据密钥：仅在私有隔离环境中生成 32 个随机二进制字节，通过既有安全文件交付方式将完全相同的密钥提供到 Velocity 插件数据目录 version-metadata.key 和 ViaProxy 本地文件。ViaProxy 的 JVM 配置 hzlvps.versionMetadata.keyFile 指向该文件；Spigot 的实验性配置 hzlvps.versionMetadata.fixtureOnly=true。不可复用认证密钥，不要把密钥、内部配置或私有连接日志公开。默认关闭。
- 未通过全部安全及全版本验收前，不应部署至对外服务器。实验 JAR 与校验文件见 artifacts/*/0012-C6P；两个 observer JAR 仅用于测试，不是部署插件。

## MC-TG-MSN 下游接口

互联项目位于 SkyskiTown/Skyski-Suite-Next 的 apps/msn/integrations/tgbridge-spigot。本阶段没有修改它。后续在获得用户确认后，可通过现有 Spigot 玩家快照接入 PlaceholderAPI，在 Bukkit 服务端线程解析后将不可变的展示字符串交给 Telegram/MSN 发送逻辑。不要在异步发送线程进行不必要的 Bukkit API 查询。

真实解析调用（只用于示例）：

    PlaceholderAPI.setPlaceholders(player, "%hzlvps_client_version%")
    PlaceholderAPI.setPlaceholders(player, "%hzlvps_client_protocol%")

连接缺少证明或身份无法验证时应当保留 unknown 或按配置隐藏。不要从客户端自报文本猜测版本。保持原 TG/MSN 消息、账户身份及隐私策略不变。
