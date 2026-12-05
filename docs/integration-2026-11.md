# 2026-11 上游与 fork 合并记录

目标版本：澜音 LyricWave 1.0.0-beta.9（129）。保留安装包身份、固定签名与既有配置键。

## 已合并

- 上游 `Zennmn/AM-plus-plus` 至 `388164c`（1.6.9）：Miuix 设置导航、平板分类与页面转场、歌词列表和编辑器整理。分享、HDR、播放诊断及 AI 活动/缓存操作已接回新界面。
- 本仓库至 `09c0d26`：版本 API、附件反代、下载页、完整附件 CDN 缓存及站点发现信息的最新改动。
- `Havenmab/AM-plus-plus`：选择移植 `a7a68a88`、`35fdebcc`、`2073e4e2`。新增公共镜像回退、可选自建源、AM-Lyrics 索引磁盘缓存与条件刷新；自动读取、手动导入和更新统一使用镜像地址。
- 镜像迁移保留澜音的歌词源顺序、原生歌词优先、逐字校验、手动编辑保护和 AI 缓存匹配条件。缓存刷新在后台按访问触发，不在创建播放器时预取；运行时关闭时释放后台线程。

## 检查范围与排除项

检查了另外 14 个公开 fork 的默认分支及现存功能分支。`loocul`、`MiseCan`、`dingxionghui`、`a23bc`、`UltraAce258`、`tcrrry`、`huang6668`、`FrancoGiudans`、`ITManCHINA`、`cdzwb1017` 的旧主分支均在上游历史内；没有重复覆盖当前实现。

- 按用户要求，**不合入 wakin721 的 USB 独占音频**，不新增其驱动、权限、服务或 PCM 输出链路。
- Kifranei 的独立分支主要针对 1609/1611 的旧玻璃菜单和旧适配。没有用它们覆盖目前已核验的 1614 profile 或玻璃实现。
- Nonnika 的独立通知/岛屿界面、其他 fork 的旧编辑器替代实现没有直接叠加到新设置导航。
- Havenmab 的整套地区重写、多平台在线补全及原生发音 overlay 不在本次移植内：其源选择模型和本分支可配置顺序、AI 缓存及精确宿主契约不同。没有整仓覆盖这些接口。

## 本次问题状态

- 分享封面：按分享曲目 ID 查询 Apple 公开封面，原地区为空时以相同 ID 查询美区；传入网易云原生 `GeneralResource.setCover`。查询完成前等待；失败时明确提示无封面。仍需实体设备验证朋友圈接收结果。
- 播放卡住：补全 DRM、音频渲染器、原生运行时与远程错误的分类、异常类名链和原生整数错误码；取消旧恢复任务。用户最终描述为“播放一段时间后当前曲目偶发持续加载，拖动仅响一下或无声，切歌恢复”。根因与声音恢复尚未在实体设备确认，没有将其宣称为已修复。
- 检测更新：在设置首页和高级设置手动查询公开版本 API，并读取该发布的构建元数据；按整数 versionCode 比较，禁止从 tag 猜测版本先后。提供附件反代、GitHub 原始下载与发布页。

## beta.10 后续更新

- 默认启用前台自动检测（成功 6 小时、失败 15 分钟间隔），可关闭；保留手动检测与磁盘缓存。
- 内建下载页使用最多 4 段下载，严格校验 Range；不支持或分段失败时改为单流。支持进度、取消、旋转保留和用户主动选择 GitHub 原始来源。完整 SHA-256、实际 APK 包名/版本/固定证书均通过才出现安装按钮。
- 补齐 Apple Music 7.0.0 / 1614 原生 `DrmLicenseKeyException.getErrorCode()` 诊断。已核对原生 `DrmRequest.canRetry()`：原生已有最多 3 次许可证重试，`-84` 另等 lease 更新；不叠加无条件 DRM 重试或重写许可证。错误状态绑定同一个原生播放器/播放项，并显示发生时间，避免另一播放器的 READY 覆盖失败状态。此项是诊断补全，用户的偶发无声根因和恢复仍未确认。
- USB 独占功能继续排除。

### beta.10 验证

- 本地全部 1312 项 Gradle 测试通过，无失败/跳过；应用与相关库 Lint、Debug/Release 构建、架构/profile/玻璃参考检查、Python 策略测试与工作流语法检查通过。
- 下载页实际按钮测试覆盖点击前不下载、内建下载后才显示安装、错误附件 ID 拒绝和取消关闭；分段测试覆盖 206 拼接、忽略 Range 的 200、分段失败单流降级、截断、哈希失败、取消和非法重定向。
- 线上 API 与构建清单验证后，4 段下载公开 beta.8 APK（10489535 字节），完整 SHA-256 为 `733c0f2fe4ddefeea2b7b7ec687b069ed82498659092948fa9d603bd9b102948`；apksigner 核对固定证书 `4ec2f441139585083e476b596a503db7e6c459ec1ca1d9bcf59d815b6981da53`。这不等同于已在真机安装 beta.10 或修复声音。
- 网站 16 项测试、62 篇文档链接/锚点检查及生产构建通过。真机 LSPosed、安装确认和偶发无声仍待验收。

## beta.11：针对 E-25 的线程修复

用户补充的错误为 `T1:DrmException / E-25`。已对 Apple Music 7.0.0（1614）原生代码核验：`SVAudioRendererV2.createRendererException` 将 `-25` 映射为 `SVErrorCode.ErrorInvalidKDExchange`，这是无效密钥交换阶段，不能据此推断唯一底层原因；`DrmException.getComponentErrorCode()` 提供进一步整数原因码。

`PlayerDrmManager.updateLicenseKeyListeners` 直接调用监听器，续期请求可从 DRM 工作线程触发；`SVAudioRendererV2.onKeyRefreshed` 会读写与解码、位置重置、释放共用的渲染器状态，并直接调用 native codec。已修复这一线程安全缺口：将原生回调的同一参数对象投递到该渲染器 onEnabled 创建的 Handler，原生方法在自己的 looper 中执行一次；位置重置/切换播放源/释放后作废旧回调，另一个渲染器的回调独立处理。既不改许可证数据，也不请求额外许可证、不重建队列、不强制播放或跳歌。投递失败保留原生行为，目标契约不匹配则不启用此修复。仅在已核验的 1614 profile 登记目标符号，未向其他版本推定兼容。

新增组件码诊断 `E-25 / C…`，将原生订阅过期、缺少订阅密钥或撤销内容的组件错误归入授权失败，不触发网络 reprepare。界面单独标记“DRM 密钥交换”和“原生密钥刷新线程修复已启用”。安装后需强停重开 Apple Music，让 Hook 生效。这项改动修复了已核实的并发风险，用户偶发无声是否由它引起、声音是否恢复仍需真机验证，不能以测试通过宣布 DRM 已完全修复。

上一提交的云端 `42489870484` 在 APK 压缩打包阶段出现 `OutOfMemoryError: Java heap space`。CI 改为最多 2 个 worker、3 GiB Gradle 堆，保留所有检查及固定签名流程；没有通过更换签名或跳过检查处理构建失败。

验证补充：已从真实 1614 APK 的 DEX 对新增 5 个方法和 1 个字段做精确描述符核验，并验证错误 Handler 类型会被拒绝。完整历史 profile 验证脚本报告 705 项检查、278 项失败，涉及原有混淆符号/资源契约；新增 renderer refresh 部分没有失败。本次没有把整个宿主 profile 宣称为通过，也没有为消除失败去覆盖其余功能的既有适配。真机验收与用户版本确认仍待完成。

beta.11 本地最终检查：1323 项 Gradle 测试通过，无失败/跳过；应用及库 Lint、Debug/Release 构建、架构、profile 数据、玻璃参考检查、27 项 Python 策略测试与工作流语法检查通过。9 项 renderer refresh 定向测试覆盖正确线程/同一对象/单次执行、seek/切源/重建失效、不同渲染器隔离、关闭设置、投递失败与错误契约。APK 内核对版本 `1.0.0-beta.11` / 131 及新增 target/契约均存在。网站生产构建及 62 篇文档链接检查通过。以上不替代真机长时间播放验收。

## 1.7.0 正式版发布与验证

验收：本机版本 >= 云端时只显示已是最新；新版本有专有结构化说明；分享可选 cn 且 ID/查询不变；宿主内分享/下载无需打开模块页；下载可选最高 128 线程、后台通知、取消和完整签名验证；默认脱敏反馈可关闭并私有上传；浏览器主按钮下载 .apk，校验文件分开展示。

每日维护已在当前聊天恢复为北京时间每天 03:00，从 2026-11-09 开始，并新增私有反馈检查。首次三天大功能周期仍以 11 月 9 日为第一天；本次人工修复不冒充计划日交付。私有 Blob 与管理员环境配置已部署，接收与鉴权读取均已通过线上验证。真机 DRM 长播、朋友圈最终封面和厂商焦点通知仍待验证。正式交付证据见下。

本地验证：1335 项 Gradle 单元测试全部通过；架构、精确 profile 数据、玻璃参考检查及 29 项 Python 发布策略测试通过。网站 25 项接口测试、类型、Lint、生产构建、62 篇文档链接和 20 项浏览器测试通过；1 项按配置仅截图导出的测试未启用。浏览器覆盖 .apk 建议文件名，Android 16 测试覆盖标准实时进度请求。Release Lint、Debug/Release 打包、云端 CI、私有反馈服务及正式发布均已完成验证。

### 正式发布核验（北京时间 2026-11-09，人工修复）

- 发布源码：[820772cf7776231fd4525032509b6f1057465c9a](https://github.com/Laoch832/LyricWave/commit/820772cf7776231fd4525032509b6f1057465c9a)；版本 `1.7.0` / `132`。
- [完整 CI](https://github.com/Laoch832/LyricWave/actions/runs/42499194277)、[网站 CI](https://github.com/Laoch832/LyricWave/actions/runs/42499194298)、[正式发布工作流](https://github.com/Laoch832/LyricWave/actions/runs/42499900159) 均成功，包含完整测试、Lint、构建与固定签名；首次提交的依赖安全更新任务发现旧版间接 Zod，已用 scoped override 修复，最终 npm audit 为 0 个漏洞。
- [GitHub Release v1.7.0](https://github.com/Laoch832/LyricWave/releases/tag/v1.7.0)：作者 Laoch832 / 173591322，`draft=false`、`prerelease=false`，GitHub latest 指向本版。标签与 target_commitish 均是上述完整 SHA。APK、SHA256SUMS.txt、SIGNATURE.txt、build-metadata.json、client-update.json 五个附件齐全。
- 实际线上 APK `11854246` 字节，用客户端同一实现请求 128 线程，实际 128 个连接完整下载，分段未降级；完整哈希 `412afaca3aa0cdafd3b6bec7d14cc7e1d4dc3249d5e7768ab01f39107f317f38`，与发布清单一致。apksigner 验证 v2/v3 签名通过，证书仍是 `4ec2f441139585083e476b596a503db7e6c459ec1ca1d9bcf59d815b6981da53`；实际包名和版本与清单一致。连接数不是对用户网络速度的保证。
- 客户端真实查询验证：本机 code 131 为 NEWER，132/133 均 upToDate=true、updateAvailable=false；专用接口已返回本版摘要与 10 项结构化变化。`client-update.json` 与同一发布的构建元数据、源发布说明逐字段匹配。发布后有约 60 秒数据源缓存窗口，不把请求失败标成最新。
- 线上新 APK 的带文件名下载路径 HEAD 返回 `application/vnd.android.package-archive`，普通 filename 和 UTF-8 filename* 均为 `LyricWave-1.7.0.apk`。网页主按钮仅放 APK，JSON/证书清单单独收起。
- Vercel 部署 `dpl_1kBTt87vstN9wdENesPMps4muCJs` READY，git SHA 与发布源码一致。反馈实测 POST 202 与匹配批次确认、重复发送不重复存储、Bearer 私有读取 200、匿名读取 401；依赖修复后再次读取与重发均成功。唯一人工验证记录异常类名是 `dev.amenhancer.feedback.VerificationProbe`，不是用户故障，后续维护应忽略。凭据和原始日志不入库。
- 每日 03:00 任务仍在当前聊天，计划从 2026-11-09 开始，加入私有反馈检查；本次人工修复不抵扣计划日的小任务或三天周期任务。沿用已合并上游基线 `388164c`、Apple Music 7.0.0 / 1614 的既有核验范围，本次未声称发现或适配新宿主版本。
- 尚未完成真机验收：DRM 偶发无声长期复现、朋友圈最终封面、厂商焦点通知样式、系统安装确认。上述单元测试、浏览器与服务器实测不能替代这些结果。

发布后的文档提交触发网站回归测试，发现正式发布说明的 Markdown 一级标题在下载页嵌入后产生第二个 h1；修复仅在网站将发布说明标题降为卡片内 h3–h6，保留页面唯一 h1 和发布卡片 h2，没有放宽浏览器测试。APK 与已核验的 v1.7.0 发布保持不变，此网站修复单独部署。

## 2026-11-09 日维护（周期第 1 天）

计划日期按北京时间计，首次三天交付日仍为 2026-11-11。本次延续用户反馈：优先修复分享等待，并调查新 DRM 会话故障。主线修复不包含未完成的大功能，USB 独占音频继续排除，不注入微信。

### 基线与验收

- 起点 main 为 204669e2ddb2da09efa816e05bb1abfba64af04b；仓库无未提交用户修改、无未合并 PR、无本仓库 Issues。上一次最终 Android/网站 CI 均通过（42500693959 / 42500693926）；更早失败已由后续提交修复，没有重复修复或重建 1.7.0。
- 修复验收：Apple Music 内嵌板不再用宿主身份发送签名保护广播；受限模块中继投递到同一网易云请求；模块页面不被启动；接收端签名权限不放宽，非授权 UID 被拒绝；网易云原生面板真正恢复前不报告打开。
- 小功能验收：显示剩余秒数，可停止等待；无远端回调也在 30 秒独立截止；恢复分享按钮和地区编辑，迟到结果不能覆盖停止/超时状态。新增复制脱敏诊断，并保留根异常栈帧；复制不含消息、凭据、文件名和内部发送标记。
- 已覆盖真实发送板、受限 Provider、广播接收回调、挂起接收器、迟到成功与本地计时的 Robolectric 流程；这不等同于实体设备上的最终分享成功。

### 上游提交与发布

2026-11-09 复查上游 [388164c74de63d05495d91f8a83164fb4772ca31](https://github.com/Zennmn/AM-plus-plus/commit/388164c74de63d05495d91f8a83164fb4772ca31)（main 1.6.9 / 119），本仓库已含完整历史，差集为空。公开语义版本 Release 仍为 [v1.6.8](https://github.com/Zennmn/AM-plus-plus/releases/tag/v1.6.8)（2026-11-01），另有 embedded 附件发布。没有新增适用提交需要移植，未盲目覆盖本地功能，也未向上游写入。

### Apple Music 更新检查

- [Google Play 官方](https://play.google.com/store/apps/details?id=com.apple.android.music&hl=en_US&gl=US)可访问，显示更新日期 2026-10-29，但当前公开页面没有可核实的版本号和 versionCode，不能据此认定没有新版本。
- [Apple 官方 Android 使用说明](https://support.apple.com/en-us/101645)可访问，但不是版本发行记录。
- [APKMirror 交叉来源](https://www.apkmirror.com/apk/apple/apple-music/)列表当前显示正式版 7.0.0，上传日 2026-10-30；列表还有 7.0.0-beta，同日上传。beta 详情页请求 403，无法确认最新 beta 的 versionCode，不视为“没有更新”。
- 本地既有真实安装包与精确 profile 已确认的正式版仍为 7.0.0 / 1614。已有 beta profile 为 1606、1607、1609、1613；其余正式 profile 为 6.5.0/1580、6.5.1/1583、6.5.2/1586、6.5.3/1599。本次未发现可确认的新版本契约，未新增支持声明；此前完整 1614 历史 profile 核验的 278 项失败仍保留待验证状态，未伪称全宿主兼容通过。

### 上游 Issue 首次存量梳理

检查两页共 131 条 Issue/PR 记录，排除 PR 后 21 个 Issue；阅读正文与全部现有讨论（按页面更新时间 2026-11-07 起作增量基线），包含新建、近期更新、已关闭问题。仅本地评估，没有留言、开单或改状态。以下“已含历史”不等同于本机复现已消失；本次新增提交来自用户分享反馈，不冒充上游 Issue 修复。

| 原始 Issue | 适用性、现有证据与状态 | 本次对应提交 |
| --- | --- | --- |
| [#127](https://github.com/Zennmn/AM-plus-plus/issues/127) | Gemini 400；思考参数格式建议已由 PR130/d61a258fa9f01d5005d8d5d32c499a070d9532d0 合入历史，当前源码具有 thinkingFormat；未重复修改 AI 请求，真实 Gemini 账户调用待验证。 | —（本次未实施） |
| [#128](https://github.com/Zennmn/AM-plus-plus/issues/128) | 固定列表随机播放建议；体验候选 P3，需明确列表/队列语义，不以播放恢复改动擅自重排队列。 | —（本次未实施） |
| [#126](https://github.com/Zennmn/AM-plus-plus/issues/126) | 横竖屏控制建议；候选 P2，需目标设备/布局验收，不新增无证据强制方向设置。 | —（本次未实施） |
| [#116](https://github.com/Zennmn/AM-plus-plus/issues/116) | 平板玻璃顶栏异常；PR118/36dd119950b001883d3e31e17586f545d404a7c1 的相关修复已含，但截图是否同一问题未确认；需真机 P2。 | —（本次未实施） |
| [#87](https://github.com/Zennmn/AM-plus-plus/issues/87) | 改包名支持；PR112/2b0add405d9343e330b93ce17025a557d5abd70b 已含。分享中继仍限官方签名与包名，不放宽安全边界；改包分享另待证据。 | —（本次未实施） |
| [#111](https://github.com/Zennmn/AM-plus-plus/issues/111) | 滑动切歌建议；候选 P3，需手势冲突及误操作验收，不与当前故障恢复混用。 | —（本次未实施） |
| [#109](https://github.com/Zennmn/AM-plus-plus/issues/109) | 旧 Backdrop ABI/资源类型崩溃报告；高优先级 P1 待取得实际旧插件二进制和对应堆栈。当前源码没有声称已补齐该旧重载，不能仅凭上游反馈判为本仓库已复现。 | —（本次未实施） |
| [#73](https://github.com/Zennmn/AM-plus-plus/issues/73) | Android 10 嵌入版请求；本仓库模块 minSdk26，当前官方 7.0.0 分发要求 Android11，旧宿主 profile 与改包分发须分别验证，未承诺新嵌入安装包。 | —（本次未实施） |
| [#95](https://github.com/Zennmn/AM-plus-plus/issues/95) | 更多玻璃效果建议；候选 P3，已有玻璃功能与具体目标需先排重，无新改动。 | —（本次未实施） |
| [#94](https://github.com/Zennmn/AM-plus-plus/issues/94) | 播放时删曲崩溃/队列错位；讨论归因为原生但未在本仓库证实，保留 P1 真机复现；不将上游结论直接认定为本仓库原因。 | —（本次未实施） |
| [#89](https://github.com/Zennmn/AM-plus-plus/issues/89) | 媒体卡片无法打开；讨论提及原生1609修复，PR93/4144e5cd6aabb3b6837d742dbe0346184912f01a 适配历史已含；厂商通知点击仍待真机。 | —（本次未实施） |
| [#69](https://github.com/Zennmn/AM-plus-plus/issues/69) | 歌词模糊；PR97/32c9d09e1fb70d879068204ae66f61891f1baf99 的相关重构已含，当前故障未复现；不重复重构。 | —（本次未实施） |
| [#85](https://github.com/Zennmn/AM-plus-plus/issues/85) | 已关闭的 root 检测请求；不作为 DRM 根因证据，不移植绕过检测方案。 | —（本次未实施） |
| [#45](https://github.com/Zennmn/AM-plus-plus/issues/45) | 已关闭 USB 建议；按用户明确要求排除。 | —（本次未实施） |
| [#80](https://github.com/Zennmn/AM-plus-plus/issues/80) | 1607 注入；PR96/b0f71e284eaf229629511da25e37d4d581176855 等适配已含精确 profile；具体旧环境注入待证据。 | —（本次未实施） |
| [#75](https://github.com/Zennmn/AM-plus-plus/issues/75) | 7.0 beta 玻璃底栏；对应多版适配历史已含，仍需确切版本/布局验证，不向未知版本推定兼容。 | —（本次未实施） |
| [#63](https://github.com/Zennmn/AM-plus-plus/issues/63) | 已关闭的高亮位置问题；相关上游修复在现有玻璃历史内，未改固定参考源；视觉真机复查待验证。 | —（本次未实施） |
| [#58](https://github.com/Zennmn/AM-plus-plus/issues/58) | 已关闭的6.5.3适配请求；已登记6.5.3/1599精确profile，不重复开发，不能推定其他code。 | —（本次未实施） |
| [#54](https://github.com/Zennmn/AM-plus-plus/issues/54) | TTML 发音/空格兼容建议；现有解析与歌词修复部分相关，样例和真机覆盖不足，保留 P2 复现，未宣称全面解决。 | —（本次未实施） |
| [#38](https://github.com/Zennmn/AM-plus-plus/issues/38) | 上传歌曲无歌词/重载问题；PR117/e753541504a3e266a1552b81929f9f665ee5d796 的重载修复已含；原本无歌词的注入仍需单独样例验证。 | —（本次未实施） |
| [#14](https://github.com/Zennmn/AM-plus-plus/issues/14) | 已关闭的空泛 Bug Report；缺少可复现资料，不生成猜测修复。 | —（本次未实施） |

### 私有反馈与最新截图

最初于 UTC 2026-11-08 18:56 检查当日及前一日两页，按 ID 去重共 9 条，排除 1 条 VerificationProbe 后为 8 条匿名诊断（模块/播放各4条），均无整数错误详情和异常类链，不把它们直接当作 DRM 根因。

UTC 2026-11-09 再次读取凭据时，原项目 prj_vJB9MDcDxOdVawTowZOMHsWxbAAy、环境变量和旧部署均返回404；指定原团队及默认范围查询项目为空，CLI无可用登录，当前工具也无浏览器控制入口。公网两域反馈GET仍返回401，说明服务仍有鉴权，不能把无法读取当作没有收到。用户截图证实同名项目仍在原团队，已提供团队重新授权入口，等待用户恢复连接；未将日志改公开、未泄露凭据。恢复后必须检查 UTC11-09/11-08全部分页、按ID去重并记录匿名基线。

用户补充北京时间22:50附近的新播放故障截图：7.0.0，state=1，ExoPlaybackException → DrmSession$DrmSessionException → RuntimeException。此链只能确认 DRM 会话错误，缺少最底层栈与组件码，不能认定为旧 E-25、内核问题或本次已修复。用户提到自定义内核，建议对照停用模块的原版播放及原厂内核环境；没有实际对照结果则保留待验证，不增加无条件许可证重试或更改播放队列。

### 三天大功能：可恢复的分享草稿

- Day1（11-09）：独立开发分支 [codex/share-drafts-20261109](https://github.com/Laoch832/LyricWave/tree/codex/share-drafts-20261109)，基础提交 e782001bab80e331704c325479189f12c5cbdba4；实现私有草稿的纯核心编解码、24小时到期、链接/封面来源校验和手动编辑保留，4项新测试通过，[开发分支CI](https://github.com/Laoch832/LyricWave/actions/runs/42638042038)成功。该分支不含自动发送指令，未合并或随今日正式版发布。
- Day2（11-10）：原子保存、配置变化/进程重建后的恢复提示、用户主动恢复和清除；保证迟到元数据不覆盖编辑，错误/到期草稿安全丢弃。
- Day3（11-11）：交付完整草稿保存→恢复→编辑→原生分享流程，覆盖旋转/进程重建/取消/清除和过期；额外交付，不抵扣当日两项小任务。若缺真机则如实保留最终原生验收限制。

### 本地与正式交付进度

本地1340项测试全部通过，无失败或跳过；要求的应用/库Lint、Debug与Release构建、架构/profile/玻璃检查、29项Python策略测试和工作流语法检查通过。分享定向覆盖受限Provider发送、非授权UID拒绝、冷启动等待、独立截止、停止和迟到结果；诊断覆盖根栈保留、复制字段白名单与敏感内容排除。同SHA云端CI、固定签名与正式Release核验已完成，证据见下。最初本地全测遇到临时磁盘不足，清理的是已安装工具的下载压缩包及可重建缓存，未删除用户代码或更换签名；已重新执行完整检查。实体设备的原生面板、朋友圈接收、DRM长播仍未完成。

### 1.7.1 正式交付核验

- 源码提交 [8b823eeee9c7ad0d55d11a885981533ec179f9f3](https://github.com/Laoch832/LyricWave/commit/8b823eeee9c7ad0d55d11a885981533ec179f9f3)，版本1.7.1 / 133。
- [主线完整CI](https://github.com/Laoch832/LyricWave/actions/runs/42640940492)、[网站CI](https://github.com/Laoch832/LyricWave/actions/runs/42640940183)均成功；随后运行[正式发布工作流](https://github.com/Laoch832/LyricWave/actions/runs/42642493303)，所有检查、固定签名与发布步骤成功。
- [正式Release v1.7.1](https://github.com/Laoch832/LyricWave/releases/tag/v1.7.1)作者Laoch832（173591322），draft=false、prerelease=false，latest指向本版；标签解析后的commit与target_commitish均为上述源码SHA。APK、SHA256SUMS.txt、SIGNATURE.txt、build-metadata.json、client-update.json五个附件齐全。
- 经网站带文件名路径完整下载实际APK，11854246字节，SHA-256为 `c7e82c4becd782867352a83e57d47c7e271adacc597ee9233ad4f5a2eee92ec0`，与同次签名构建清单及SHA256SUMS一致。apksigner验证v2/v3签名通过，证书仍为 `4ec2f441139585083e476b596a503db7e6c459ec1ca1d9bcf59d815b6981da53`；实际包名dev.amenhancer.module、versionName1.7.1、versionCode133均匹配。
- 下载响应为application/vnd.android.package-archive，filename和filename*都是LyricWave-1.7.1.apk。实际DEX包含share_request/share_prepare，未包含隔离开发的ShareDraftCodec。发布client-update.json逐字段匹配本次构建元数据和本版本release-notes/1.7.1.json，未重复历史发布说明。
- 线上客户端实现实测：本机132为NEWER且可下载；133为CURRENT、134为AHEAD，二者均upToDate=true且不可降级下载；专用配置返回本版4项变化。
- UTC2026-11-09发布后再次验证Vercel凭据读取，仍返回项目404；该时段新的云端DRM报告未读取成功，没有伪称查收或根因定位完成。用户已说明项目没有迁移，后续需要恢复连接访问，再读取UTC当日/前一日并按记录ID去重；此前一次性授权入口有10分钟有效期，不在仓库保存授权链接或密钥。
- 未完成：真机验证网易云最终原生面板与朋友圈卡片、DRM偶发无声长期复现、内核对照。诊断导出与根栈保留不能当作DRM已修复。

## 2026-11-10 日维护（周期第 2 天）

计划日期按北京时间计，本次检查开始于 UTC 2026-11-09 19:02。起点 main 为 6e3f1763623651e85437e3ee3c39a0074cc0e41a；工作区无用户未提交修改、本仓库无未合并 PR 或 Issues，上一轮 Android/网站 CI 均成功。复用前日已发布的分享中继、停止等待、脱敏诊断工作，不重复开发；不合入 USB、不注入微信。

### 增量来源检查

- 上游 main 仍为 [388164c74de63d05495d91f8a83164fb4772ca31](https://github.com/Zennmn/AM-plus-plus/commit/388164c74de63d05495d91f8a83164fb4772ca31)，与本仓库已包含历史的差集为空；正式语义版本 Release 仍为 [v1.6.8](https://github.com/Zennmn/AM-plus-plus/releases/tag/v1.6.8)。没有新增适用提交需要移植，保留全部来源历史与本仓库功能。
- 在前日 21 个存量 Issue 的基础上检查全部新建/更新/关闭记录，新增 [#133](https://github.com/Zennmn/AM-plus-plus/issues/133)，增量基线推进至其 updated_at=2026-11-09T15:49:45Z；已读正文，无现有评论或关联修复。报告为小米 Pad 7S Pro / HyperOS 4.0.0.14 Beta、embedded 1024，复杂歌词/模糊/对唱和快速歌曲下展开歌词卡顿，作者手机未复现。与本仓库平板玻璃体验有关，列为 P2 待验证，而非本仓库已确认缺陷；需要对照相同歌曲、歌词效果开关和设备的帧耗时/GPU 证据，不能仅根据屏幕面积猜测而修改着色器。后续每日打磨和大功能候选保留此项；本次无对应修复提交，也未向上游写入。
- Apple Music 检查时间 UTC 2026-11-09T19:04:53Z：[Google Play 官方](https://play.google.com/store/apps/details?id=com.apple.android.music&hl=en_US&gl=US)仍显示 2026-10-29 更新，公开页无可核实版本号/code；[官方 beta 渠道](https://play.google.com/apps/testing/com.apple.android.music)要求 Google 登录，最新 beta 未核实。[APKMirror 交叉列表](https://www.apkmirror.com/apk/apple/apple-music/)仍显示 7.0.0 与 7.0.0-beta（上传 2026-10-30）。与上次已确认结果无新增可核实版本：本地实包正式版 7.0.0/1614，既有 beta profiles 1606/1607/1609/1613；不把受限查询当成没有更新，不新增支持声明，原有待验证契约保持待验证。
- 私有反馈：再次按原团队读取指定项目/环境变量仍返回 404，没有取得管理员凭据，未读取本轮云端报告。此前公网 GET 为 401，不能当作没有故障；最后成功读取仍为 UTC11-08 的基线。用户已承诺恢复连接权限，恢复后先回补 UTC11-08 至当日的全部分页、按 record ID 去重，再恢复当日/前日增量。仅维护匿名分类与证据，原始日志和凭据不入库。

### 当日修复与小功能：可靠反馈及上传回执

修复验收：当保留的旧日志超过服务器 30 天接收范围，或日志时间异常超前超过一天时，不再让它们占据每批前20条并导致整批拒绝；新日志可发送，旧日志不删除、不误标已发送，界面明确显示暂缓上传的数量。服务器范围之外的记录仍受现有本地 200 条/512KiB 容量策略管理，设备时间与服务器不一致时仍可能被拒绝，不能保证任意错误系统时钟都可上传。

小功能验收：仅在 HTTP202 且 accepted=true、batchId 完全匹配时生成持久回执；显示最近确认时间，用户可主动复制批次号、确认时间、记录数和发送端模块版本，便于指定报告排查。时间是设备本地确认时间，记录本身保留各自采集版本；回执不含日志正文或凭据。失败或错误批次确认不生成新回执、不清空待发记录、不覆盖旧回执。清空本地日志不会删除历史服务端记录。

已新增本地真实 HTTP 接收端回归：混合过期与新记录、边界时间、服务端拒绝旧记录、正确/错误批次确认、持久回执、本地旧日志保留和敏感内容排除。生产地址仍固定 HTTPS，不将测试接收端写入配置。完整检查还发现已有玻璃动画测试依赖墙钟与 Thread.sleep，负载下初始速度偶发为零；仅通过内部可替换采样时钟让测试与虚拟帧时间一致，保留所有速度/代际断言，生产默认墙钟和公开构造器不变。这不是上游 #133 的性能修复。

### 三天大功能 Day2：分享草稿持久化与主动恢复

继续在 [codex/share-drafts-20261109](https://github.com/Laoch832/LyricWave/tree/codex/share-drafts-20261109) 隔离开发，不混入今日 1.7.2。已实现私有原子保存、同一链接的恢复提示、用户主动保存/恢复/清除、空歌手和地区编辑保留、迟到元数据不覆盖恢复内容。文件操作跨控制器串行，关闭旧面板不影响新面板草稿；网络元数据和分享中继分离，慢查询不阻塞恢复后主动分享。到期、损坏和超限草稿安全丢弃，没有自动发送指令。

Day2 开发提交为 [7292c566c4e2492e2db961db1f5b6b3fa9d01e08](https://github.com/Laoch832/LyricWave/commit/7292c566c4e2492e2db961db1f5b6b3fa9d01e08)，包含前置 7f38a4eaa6d7e43201badbabbc815404d6bb5fbd、09125ce7aee76e02924156d6905b5987ab931c1d。本地4项新存储/真实分享 Activity 测试通过，覆盖重建存储、原子失败保留、到期/超限、两个并发控制器，以及保存/主动恢复/清除和迟到元数据；原有分享测试及 core:jvmTest 通过。[同一 SHA 的完整开发分支 CI](https://github.com/Laoch832/LyricWave/actions/runs/42683543760)成功（开发分支按策略不签名、不发布），完整生命周期和原生终点继续留给 Day3 验收。

Day3（11-11）继续验收完整保存→恢复→编辑→原生中继流程，以及旋转/进程重建/清除不复活/取消/过期；仅在完成验证后合入，不抵扣当天两项小任务。当前没有设备，最终原生面板与朋友圈封面、DRM 长播/内核对照仍待真机，不能用草稿或诊断改进声称 DRM 已修复。

### 验证与发布进度

版本为 1.7.2 / 134，使用独立结构化说明 release-notes/1.7.2.json。本地1342项 Gradle 测试全部通过，无失败或跳过；应用及要求库 Lint、Release Lint、Debug/Release 构建通过，架构/profile/玻璃参考检查、29项 Python 发布策略测试和工作流语法检查通过。

源码提交 [7e22bea313900fed2231284fafa44ccb6628cbef](https://github.com/Laoch832/LyricWave/commit/7e22bea313900fed2231284fafa44ccb6628cbef) 已由 Laoch832 推送 main；[同 SHA 主线 CI](https://github.com/Laoch832/LyricWave/actions/runs/42683466136)（含固定签名）、[网站 CI](https://github.com/Laoch832/LyricWave/actions/runs/42683465974)和 Vercel 提交状态均成功。通过后才以个人账号触发 [正式发布工作流](https://github.com/Laoch832/LyricWave/actions/runs/42684516298)，其全量检查、签名与发布均成功。

### 1.7.2 正式交付核验

- [Release v1.7.2](https://github.com/Laoch832/LyricWave/releases/tag/v1.7.2)于 UTC2026-11-09T19:36:11Z 发布，作者 Laoch832 / 173591322，draft=false、prerelease=false；GitHub latest 指向本版，tag 解析后的 SHA 和 target_commitish 均为 7e22bea313900fed2231284fafa44ccb6628cbef。APK、SHA256SUMS.txt、SIGNATURE.txt、build-metadata.json、client-update.json五个附件齐全。
- 从网站带文件名路径完整下载实际 APK，11870630 字节，SHA-256=`0fcb7098711419703904ef2b34ad69e8130f4f3a5d56a6ccaab7e5b1e46b20d1`，与同次构建清单及 SHA256SUMS 一致。apksigner 验证签名通过，固定证书仍为 `4ec2f441139585083e476b596a503db7e6c459ec1ca1d9bcf59d815b6981da53`；实际包名 dev.amenhancer.module、versionName1.7.2、versionCode134 与元数据匹配，没有重建或更换签名。
- 下载响应为 application/vnd.android.package-archive，filename 和 filename* 都是 LyricWave-1.7.2.apk。实际发布 DEX 不含隔离分支 ShareDraftCodec/ShareDraftStore。client-update.json 逐字段匹配本次构建元数据及 release-notes/1.7.2.json 的2项变化，未复用历史功能长文。
- 使用客户端实际查询实现验证：本机133为NEWER且可下载，134为CURRENT、135为AHEAD；后两者均 upToDate=true、updateAvailable=false，不提供降级下载。发布后缓存刷新前新附件短暂404，刷新后完整下载与配置验证通过，未把失败当作已是最新。
- 公网两个反馈域 GET 再次确认401；原 Vercel 项目访问仍待恢复，新增 DRM 报告尚未查收。当前新反馈回执只证明批次接收，不证明错误已分析或修复。最终真机验收仍缺设备：DRM 长播和内核对照、网易云原生终点和朋友圈封面、厂商焦点通知。

## 2026-11-10 人工热修：下载服务与分享调用身份（1.7.3）

用户在1.7.2后报告内建下载显示 service、分享出现版本相关提示，并提供2条记录的成功回执。回执不等同于已读取日志：本轮重新按指定团队/项目/环境变量读取管理员凭据仍为404，未取得凭据、未读取这2条报告；原始回执编号和日志不入库。准确分享错误编号与网易云版本仍待补充，不能把所有“版本不匹配”都归于同一原因，也未放开未验证的网易云版本。

确认一个跨应用共用缺陷：UpdateControlProvider 的 Binder 调用线程保留了 Apple Music 来电身份，却使用模块包名创建 PendingIntent、查询模块通知状态；这类系统服务按 UID/包名校验，会拒绝身份不一致的操作。旧测试使用同 UID，遗漏了跨 UID 边界。修复捕获原始 caller UID，用其校验官方包名和 Apple 固定签名，清除来电身份后以模块身份执行事务，所有正常/异常路径最终恢复身份；未授权 UID 和伪造签名仍被拒绝。没有放宽 Provider 或网易云签名权限。

验收与回归证据：新增模拟 Binder 来电及系统 UID/包名校验的测试，使用本地 Apple Music 7.0.0/1614 实包提取的公开证书（不是私钥）。回退身份修正时，测试明确失败于 SecurityException（Creator package does not belong to caller UID）；恢复修正后验证下载/通知/分享票据、陌生 UID 拒绝、错误证书拒绝、异常恢复。此模型回归证明原逻辑缺陷，不冒充手机内核的 Binder 或最终朋友圈结果。

直接体验改进的验收：

- 下载：只显示一组线程选择，新增近期实时速度与预计剩余秒数；停滞4秒、进度回退或时钟倒退后丢弃旧估计，不把连接数当作速度。服务异常显示可操作提示并记录脱敏异常链，不再只写 service；成功轮询不掩盖失败命令。服务不可达时用户可主动进入同一程序的备用内建下载页，携带线程选择，仍验证官方附件、版本、哈希和固定证书；不自动跳转、不调用外置下载器。
- 更新：优先读取系统实际安装版本，包可见性限制时尝试模块状态，再回退加载版本；缓存也重新比较安装 code。模块 APK 已升级、宿主尚加载旧代码时，不能重复要求下载同版，并提示强停重开 Apple Music。未验证的版本配置保持 UNKNOWN，不伪造更新判断。
- 分享：保留传入的合法封面；已有有效歌名或用户手动填写后，不强制等待封面网络查询。元数据与中继分别执行，慢查询不能挡住用户主动分享，迟到内容不能覆盖已开始的分享。用户仍可等待封面补全；未自动选择微信或发布。

版本1.7.3 /135，专用说明为 release-notes/1.7.3.json。本地1354项 Gradle 测试全部通过，无失败或跳过；完整要求 Lint、Debug/Release 构建通过。修正了 Compose 的版本展示订阅，保留 Lint 规则；同步修订旧测试中“有歌名也必须等待封面”的旧断言，保留封面失败提示与内容保护断言，新增了阻塞查询时真实分享中继回归。源架构/profile/玻璃参考、29项 Python 策略测试与工作流语法检查通过。同 SHA CI、签名与正式发布核验待完成后补充证据。本次人工热修不改变三天周期；分享草稿 Day2 的未完成代码仍隔离在原开发分支，Day3 合并前须先整合本次独立的中继/元数据修复。DRM 仍未确认修复，没有真机，不声称内核或许可证问题已定位。

用户另报告 Apple Music 播放页从后台恢复时歌词重载、多次返回手势才返回，并要求下一首音频/DRM 预加载和模块承担更多加载工作。已只读检查1614真实安装包的 PlayerActivity、PlayerLyricsViewFragment、PlayerLyricsViewModel、ExoMediaPlayer 与 PlaybackQueueMediaSource：恢复时原生重新发布媒体元数据；原生歌词会校验当前原始曲目 ID 与语言，再决定加载。下一首索引可由 getNextItemIndex 按原生随机/循环规则读取；队列媒体源的 prepareMediaSourceUpstream 会创建原生子源、持有同一个 DrmManager，并修改源持有表和 itemPositionProvider，不能把“调一次私有方法”当作已完成许可证预取或无副作用。当前未修改播放器返回或许可证逻辑；预加载架构仍待有界原型、契约/线程/取消/释放验证与真机证据。已请求用户关闭启动页预热后作对照，排查预创建页面是否影响返回，不能先认定原因。相关调查不混作本次已修复项目，也不更改三天草稿功能周期。

发布前复查补齐“详情页保持打开、模块APK已在外部安装”的边界：弹窗订阅实际安装版本，实时重新比较，已是最新时收起旧说明和下载按钮；下载服务返回 already_current 时也不再显示重试入口。首个发布运行42716153628在创建Release之前主动取消（查询确认v1.7.3不存在），该取消不算通过或交付；修订后重新完成验证、主线CI和正式发布，不覆盖任何既有Release。

预加载调查保留在 [codex/native-prefetch-contract-20261110](https://github.com/Laoch832/LyricWave/tree/codex/native-prefetch-contract-20261110)，提交 [e1197f85533eece6ad95a9b927a8fee05162bc54](https://github.com/Laoch832/LyricWave/commit/e1197f85533eece6ad95a9b927a8fee05162bc54)，[完整开发分支CI](https://github.com/Laoch832/LyricWave/actions/runs/42716238572)成功（按分支策略不签名、不发布）。已交付候选接口 DEX/访问标志验证脚本、精确7.0.0/1614只读 NativeNextItemReader1614 和3项线程/随机顺序/当前身份测试；31项 Python 测试及真实APK清单核对通过。读取器无运行时注册点，未接入预取；音频、DRM 请求、媒体源准备和返回处理没有改动，不能宣称已支持提前取许可证。后续接入前须整合 main 的详情页修订，并完成播放器线程、队列变化、资源交接/释放及真机延迟/错误率验证；完整架构边界与验收条件见该分支同文件。播放页重载和多次返回的对照问题仍待用户结果，尚未修复。

### 1.7.3 正式交付核验

- 最终发布源码为 [0ff60e334baa811f3778179e8a8eef727887ebad](https://github.com/Laoch832/LyricWave/commit/0ff60e334baa811f3778179e8a8eef727887ebad)，包含身份修正86bf9f7e372201134c2cc3af2114a23e6fac7775及最后的详情页实时状态修订；本地1354项测试全部通过。修订后应用单测、core:jvmTest、Debug/Release Lint 与构建再次通过，未通过放宽 Lint 或删除验证交付。
- [最终源码完整CI](https://github.com/Laoch832/LyricWave/actions/runs/42717377654)（含固定签名）、[网站CI](https://github.com/Laoch832/LyricWave/actions/runs/42717377380)和Vercel状态成功后，才重新触发 [正式发布工作流](https://github.com/Laoch832/LyricWave/actions/runs/42718260972)；该流程全部检查、签名、个人身份验证与发布均成功。前一次取消运行不计作通过。
- [正式Release v1.7.3](https://github.com/Laoch832/LyricWave/releases/tag/v1.7.3)于UTC2026-11-09T23:13:02Z发布，作者Laoch832（173591322），draft=false、prerelease=false，GitHub latest指向本版；tag解析和target_commitish均为最终源码0ff60e334baa811f3778179e8a8eef727887ebad。APK、SHA256SUMS.txt、SIGNATURE.txt、build-metadata.json、client-update.json五个附件齐全，专有说明为本版4项变化。
- 线上完整APK为11870630字节，SHA-256=`709280f4d31149b3f89efdfedcceb4055051002c582a1670e171bcdf332d0508`，与同次构建元数据、SHA256SUMS一致。apksigner验证签名通过，固定证书仍为 `4ec2f441139585083e476b596a503db7e6c459ec1ca1d9bcf59d815b6981da53`；实际包名dev.amenhancer.module、versionName1.7.3、versionCode135均匹配，没有更换密钥。
- 网站带文件名路径返回application/vnd.android.package-archive，filename与filename*都是LyricWave-1.7.3.apk。实际DEX包含新控制字段、速度采样器和通用更新标题；不含分享草稿或NativeNextItemReader1614等隔离代码。client-update.json逐字段匹配构建元数据及本版本release-notes/1.7.3.json。
- 用客户端实际查询代码实测：134为NEWER且可下载，135为CURRENT、136为AHEAD，后两者均upToDate=true、updateAvailable=false。发布缓存刷新前新附件短暂404，刷新后实际下载和协议验证全部通过，未把请求失败当最新。
- 用户安装后需强停重开Apple Music与网易云以加载新模块；同签名可覆盖安装，无需卸载或清空缓存。没有连接用户手机：最终网易云面板/封面、内建服务在该设备上的启动、播放器返回/恢复、DRM长播和内核对照均不能由单测或签名核验代替。私有反馈管理员读取仍被Vercel项目404阻塞，新批次尚未读取；音频与DRM预加载尚未实现或启用。

## 2026-11-10 用户会话交付（1.7.4）：分享恢复与可用的预加载实验

本轮按用户要求合并为一个正式版本。优先处理截图 N9 与“实验必须有真实开关和运行路径”，不把回执、探针或内部整理计为体验功能。验收标准：确认编辑后能不依赖分享 Provider 启动模块拥有的网易云原生分享路径；停止/超时/迟到回调不再发起发送；下一首实验可在设置开启，真实调用原生资源请求，切歌时减少一次重复请求，关闭/换队列清理且不取消已有原生消费者。没有真机时不得将这些模型测试声称为用户手机已成功或 DRM 已修复。

### 基线、上游和反馈

- 工作基线 ad44a4ce90c065c7541a2d626f377f719abcae31，起始 origin/main 相同；本仓库未合并 PR 和 Issues 均为空，复用本文件及已隔离的预取调查、分享草稿工作，没有另开 PR。
- UTC11-10复查 [上游388164c74de63d05495d91f8a83164fb4772ca31](https://github.com/Zennmn/AM-plus-plus/commit/388164c74de63d05495d91f8a83164fb4772ca31)，该历史已在本分支；上游正式Release仍[v1.6.8](https://github.com/Zennmn/AM-plus-plus/releases/tag/v1.6.8)。本轮未发现需要合入的新提交/Release，不覆盖本仓库功能，不合入USB独占音频。
- 按 updated_at 检查上游全部状态的近期30条（含关联PR）及 [Issue#133](https://github.com/Zennmn/AM-plus-plus/issues/133)正文与评论（当前无评论）：小米7S Pro嵌入版打开歌词卡顿、多声部长行滚动掉帧，11-09T15:49:45Z更新，未有关联修复提交。与本仓库大屏渲染范围相关，但并非已确认的本仓库回归；无同型号设备和帧数据，保留待复现，作为后续平板性能候选，不直接抄结论或改渲染参数。其他存量按前文登记继续；仅阅读，未向上游写入。
- [Google Play正式页](https://play.google.com/store/apps/details?id=com.apple.android.music)更新日期2026-10-29，公开页未提供versionCode；[APKMirror](https://www.apkmirror.com/apk/apple/apple-music/)和发行记录仍可交叉核实7.0.0 /1614（发行记录10-30），本地官方签名实包也为该精确版本，较上次已确认版本无变化。测试资格页面重定向账号登录，最新beta未独立核实，不能称无更新。本轮未扩大宿主支持范围。
- Vercel指定项目查询仍404，未获得管理员凭据，UTC当天/前一天的私有反馈均未检查；不能当成没有新故障。没有输出凭据、提交原始日志或更改Blob私有权限。

### 具体实现与边界

- 分享：保留 Apple Music 内的单次编辑面板，确认后显式 startActivityForResult 至模块 Handoff Activity；使用 Android 提供的 callingPackage 与官方Apple证书校验，不信任 referrer/自报包名。模块显示进度，不再要求重填；模块身份启动网易云并继续原有有界广播/实际前台面板确认。Provider不可见不再触发N9；本地UI不再错误断言“匹配版本”。歌名、歌手、原链接/cn和封面沿用已确认字段，不重复联网；不 Hook 微信、不自动发布。保留停止和30秒共享截止，双向框架ResultReceiver能力握手防止取消后的迟到自动跳转。系统/OEM对跨应用启动的提示仍由系统决定。
- 实验入口：设置→实验性功能→下一首资源预加载，默认关闭，配置schema21在设置/宿主共用，实时开关；只允许精确7.0.0/1614。UI显示内容无关状态，不输出歌单ID、资源URL或许可证。
- 实际预取：原生播放线程读取真实队列，应用线程只读核对真实当前/下一首与播放状态，异步回原生播放线程。结合官方PlayerLoadControl的50秒缓冲窗口，在剩余60秒内只提前一次原生PlaybackAssetRequestManager请求；10秒超时、结果最多90秒、仅内存存储同一个原生MediaAssetInfo，使用前重新执行原生接受策略且一次性移交。原生已在准备下一首时不重复请求；不改变播放队列、位置、playWhenReady、URL或账号/DRM状态。
- 清理：队列变化、暂停、网络限制、关闭和原生源释放时只移除模块回调；同一原生请求已有播放器消费者时保留，不取消当前播放。晚回调凭代次忽略，失败不写入当前媒体源错误表。接口异常停止该worker并回退。
- 这是真实播放资源预请求，不是空源prepareSource或只读探针；也未声称提前取到DRM许可证或缓存音频。检查实包确认PlaybackAssetMediaSource.prepareSource只发布时间线，故未采用该无实际网络收益路径。真实下一首读取复用了 e1197f85533eece6ad95a9b927a8fee05162bc54 分支调查结论；没有把候选探针作为产品功能合并。
- 真实接口验证脚本 scripts/verify-native-asset-preload.py 对完整实包校验清单、完整方法描述符和访问标志；精确profile记录APK SHA-256 49e83b64fccff79310c7dff174e02228dd0455a3d87df4d9655d1e4f8cd2e351及deviceValidated=false。原生签名仍是官方Apple证书；没有提交APK或反编译实现。
- 分享模型测试显式替换 Robolectric 默认 ShadowResultReceiver（其send直接调用onReceiveResult，不能转发Parcel接收端）为Android真实send；独立框架Parcel回环测试通过后，再验证分享双向握手、取消和迟到路径。该模拟不等于真实Binder跨UID、OEM启动限制或最终朋友圈面板验收。

### 三天周期与仍待验证

本计划日期为2026-11-10（Day2），11-11仍为首次大功能交付日。可恢复分享草稿继续在 codex/share-drafts-20261109 隔离，未完成的恢复流程没有随本版发布；本轮紧急分享/预加载工作不改名抵扣该大功能，未完成部分将在后续维护继续。DRM会话错误、自定义内核因果关系、播放页多次返回及后台恢复歌词重载仍未确认修复；等待真机对照/可访问云端日志，不添加许可证强制重试或跳歌“恢复”。


用户在本轮发布前补充新图标与桌面激活检测需求，继续合并到尚未发布的同一1.7.4，不另发半成品版本。新增同APK的MAIN/LAUNCHER Activity，不创建第二个包或更换签名；原样采用提供的图标JPEG，并通过Android自适应/圆形图标资源显示，不重新设计图标。桌面页采用KSU式大状态卡和信息卡布局，支持系统明暗模式、刷新、打开Apple Music以及回前台重新检测。

激活证据使用既有固定版本libxposed service 102.0.0官方API，新增运行时打包其服务桥；不查root二进制、不执行su，也不把安装或仅勾选作用域视为激活。读取框架服务、作用域和getRunningTargets，按当前用户的宿主UID、主进程、有效PID、UP_TO_DATE状态和getLoadedVersionCode匹配当前模块版本；旧加载提示强停重开，服务断开立即失效，读失败/超时保留未核实。框架元数据不证明各项私有功能兼容或DRM已修复。读取放在有界后台线程，5秒UI截止与代次隔离迟到结果，页面隐藏后取消订阅/轮询，前台静默刷新不闪烁、不反复播报相同状态。没有改写作用域、自动重载模块或上传激活信息。后续验证证据与正式交付链接在本条末尾补充。

桌面验证启用真实Android资源/合并Manifest，原有测试Application保持android.app.Application，避免测试启动生产反馈或框架服务。更新原先“没有LAUNCHER”和“service仅compileOnly”的旧结构断言以反映用户明确新增桌面检测要求；仍检查只有一个状态页入口、设置继续内嵌、模块API仅compileOnly、固定service版本及禁止旧Xposed/微信注入。首次完整测试遇到临时磁盘不足，清理的是旧integration worktree的可重建模块build输出，保留源码、插件样例fixture和私有数据；失败结果不计作通过，之后重跑完整测试。

用户随后提供HyperIsland与BakaSU截图，明确仅学习布局与设计，禁止照搬其他功能。本页调整为大标题、紧凑激活横条、版本/运行状态分组图标信息行、底部悬浮双操作胶囊；只保留澜音检测、刷新和打开宿主，不增加root、超级用户、模块管理、内核信息或空白导航页。底部操作随系统栏避让，并按实际高度为滚动内容留出空间，支持大字与明暗主题。此前包含新桌面功能的1384项完整测试、Lint和Debug/Release构建已通过；本次布局调整后再次执行相应验证。

### 本轮交付验证（最终源码待推送）

最终参考图布局调整后，本地1384项完整Gradle测试全部通过（失败0、跳过0），应用/库所需Lint、Debug与Release构建均成功；31项Python测试、架构/profile/玻璃检查、工作流语法及真实1614安装包预取契约校验通过。桌面功能额外覆盖真实合并Manifest的启动入口、AdaptiveIconDrawable资源、官方SDK所报告的版本/用户隔离、断连、超时、迟到结果、刷新与打开宿主；原生图形测试已审阅中文深色预览。预览使用模拟框架数据及Debug构建，仅证明布局与模型流程，不冒充用户手机激活或真实播放/朋友圈成功。分享、预加载与新桌面入口在同一个1.7.4 /136中交付，专用结构化说明含本版6项变化。云端完整CI、固定签名和正式Release核验完成后补充链接；未完成发布前不把签名Artifact当作正式交付。


### 1.7.4 正式交付核验（2026-11-11 UTC 补齐）

最终源码 [5274ec072b9a1c67841cc81016887e7564d4561a](https://github.com/Laoch832/LyricWave/commit/5274ec072b9a1c67841cc81016887e7564d4561a) 已进入 main；[完整主线 CI](https://github.com/Laoch832/LyricWave/actions/runs/42850082776)、[网站 CI](https://github.com/Laoch832/LyricWave/actions/runs/42850082689) 均成功。此前中断时仅完成 CI，未发布，不能算交付；本日以已核验的 Laoch832 /173591322 个人账号执行[正式发布工作流43034277412](https://github.com/Laoch832/LyricWave/actions/runs/43034277412)，源码、Android验证、固定签名、个人账号发布四个job全部成功。

[正式 Release v1.7.4](https://github.com/Laoch832/LyricWave/releases/tag/v1.7.4) 作者 Laoch832，draft=false、prerelease=false，latest 指向本版；标签及 target_commitish 精确指向上述完整源码 SHA。五个附件 APK、SHA256SUMS.txt、SIGNATURE.txt、build-metadata.json、client-update.json 齐全，均实际通过网站下载接口下载比对。APK 11965344 字节，SHA-256 066af6068872af6792588a3d4c6e8d967dd0e0c25b9d92bb6f2a1f3cb47bdadc；apksigner 验证 v2 签名成功，证书仍为固定 4ec2f441139585083e476b596a503db7e6c459ec1ca1d9bcf59d815b6981da53。aapt 核对 dev.amenhancer.module /1.7.4 /136 和桌面入口；实际APK含用户提供原图、分享中继、下一首资源预取与官方service桥，不含隔离草稿实现。APK响应MIME与filename、filename*均正确。客户端真实线上配置验证：安装code135提示更新；136、137均已是最新，不重复下载；专用说明六项与同次构建元数据一致。发布初期网站缓存短暂404，之后实际重取全部附件成功，未将失败请求计作通过。

真机音频、跨UID分享及桌面激活仍待用户设备验收；本版不声称DRM无声修复。用户11-11新授权的“前向20–30秒PCM缓冲 + 下一首再回原曲 + 失败后当前曲临时缓存重试”在 codex/drm-buffer-20261111 单独开发，尚未进入本正式版；旧禁止跳歌规则仅对此有界、用户主动开启的实验提出例外，不扩大到其他恢复路径。


## 2026-11-11（Day3）维护：1.7.5 连续播放缓冲实验

工作基线为 main 的 cdac6acf9d1fc03ac720b27d2e519da7b9bfddfb；先完成上文 1.7.4 的实际正式发布核验，再沿用 codex/drm-buffer-20261111 的既有工作，没有重复 PR、覆盖其他工作区修改或合入 USB/微信代码。本轮用户明确指定 DRM 方案，验收标准和架构见 [连续播放缓冲](native-playback-buffer.md)。新增体验功能是可实际开启的前向 PCM 缓冲及有界原生 next/back 恢复；修复重点为运行中接续原生未完成写入、终止时停止旧音频与避免第二输出，不将日志或测试计为新功能。

### 更新、反馈与周期

- [真实上游 SHA 388164c74de63d05495d91f8a83164fb4772ca31](https://github.com/Zennmn/AM-plus-plus/commit/388164c74de63d05495d91f8a83164fb4772ca31) 和 [Release v1.6.8](https://github.com/Zennmn/AM-plus-plus/releases/tag/v1.6.8) 未变，历史已包含，无新增可合并提交。本仓库未合并 PR、开放 Issues 查询均为空，复用既往维护记录。
- 对上次基线 2026-11-10 起按 updated_at/state=all 增量检查上游 Issues，起始检查新增讨论为 [#133 评论6770386616](https://github.com/Zennmn/AM-plus-plus/issues/133#issuecomment-6770386616) 与 [6770436907](https://github.com/Zennmn/AM-plus-plus/issues/133#issuecomment-6770436907)：从不同原生页面进入歌词时的性能差异及快速声部滚动卡顿，仍无确认修复提交。缺少同设备帧数据，状态继续待复现，候选为播放器页面性能优化；未将上游推测当成本仓库缺陷，也未向上游写入。
- [官方 Google Play](https://play.google.com/store/apps/details?id=com.apple.android.music) 可访问，更新日期 2026-10-29，公开页不提供版本/code；[APKMirror 发行列表](https://www.apkmirror.com/apk/apple/apple-music/) 当前最高正式条目仍 7.0.0，本地官方证书实包为 7.0.0 /1614，较上次确认无变化。beta 资格页重定向登录，最新 beta 未核实；不称没有更新。没有扩大完整宿主支持范围。
- 指定 Vercel 项目 prj_vJB9MDcDxOdVawTowZOMHsWxbAAy 复查仍返回404，公网私有反馈 GET 返回401；无法安全取得管理员凭据，UTC11-10/11-11 私有反馈、分页和去重均未检查。不能当作零故障；没有输出凭据、提交原始用户日志或改变私有 Blob。需恢复连接账号对该项目的读取权限。
- 本日为三天周期 Day3，原计划可恢复分享草稿仍在 codex/share-drafts-20261109 隔离，未完成端到端恢复，首次大功能交付逾期。用户优先的 DRM 实验不冒称该分享功能已交付；后续继续未完成流程，不以运行次数重置周期。

### 实现与兼容性

配置 schema22 的 experimental_buffered_drm_recovery_enabled 在 core 统一编解码与设置写白名单，默认关闭；界面真实状态连接原生 AudioSink 代理。前向环形内存 FIFO 目标30秒/最多32MiB，物理时钟和原曲 store ID 与队列 occurrence ID 分开使用。授权、视频、交叉淡入淡出、多输出及无不同下一首时不自动恢复。每次最多两次原曲请求、22秒总上限、120秒冷却；只在原曲第二次确认 DRM 且源 IDLE、非离线歌曲时调用其临时流缓存删除。暂停/拖动/换队列优先，失败先停止保留输出，不追加无跟踪自动播放。原生仍独占许可证及解码，不改链接/凭据，不清账号或离线下载。

从精确官方签名 7.0.0/1614 APK 单独核对新接口；APK SHA-256 为 49e83b64fccff79310c7dff174e02228dd0455a3d87df4d9655d1e4f8cd2e351，Apple 证书 88ba590ec2e1ea33c4458daf59489faee2cef297a9b4071e18cf82ef531100aa。不提交 APK 或反编译实现。重要限制：整份既有宿主 profile 的实包校验在 1.7.4 基线已有697项中270项旧 UI/混淆符号不匹配；本轮新能力采用独立精确契约校验，不把旧270项失败掩盖成整个宿主验证通过，也不据此声称整机适配成功，后续需单独审计既有 UI 定位。

网站 CI 从 ubuntu-latest 固定为 ubuntu-24.04：旧文档提交对应网站运行43036810147两次都在安装浏览器依赖阶段遇到26.04/resolute系统源DNS失败，原运行仍计失败；保留浏览器系统依赖安装和全部网页检查，用本轮新 SHA 验证修订。

本轮验证及正式交付链接在完成后补齐；没有设备，DRM长播与真实无声恢复、听音连续性、分享最终面板/封面及自定义内核因果仍待验收。

维护过程中再次增量检查到 UTC11-11T16:54–16:56 的三个新评论，已读取正文及全部讨论：[#69/6801938712](https://github.com/Zennmn/AM-plus-plus/issues/69#issuecomment-6801938712) 作者称此前歌词模糊重构已解决静态歌词模糊创作者清单，本仓库已有 CreditsRowIdentity 和 LyricCreditsRowsStructuralRegressionTest，保留真机待验证，不重复改实现；[#38/6801931337](https://github.com/Zennmn/AM-plus-plus/issues/38#issuecomment-6801931337) 作者称此前注入重构已修复自行上传歌曲，缺少本仓库同曲目复现，记录为线索，不直接宣布修复；[#54/6801901623](https://github.com/Zennmn/AM-plus-plus/issues/54#issuecomment-6801901623) 中文界面发音显示将在下一版本更新，目前没有对应新提交/PR可审查。本仓库已有 expandAppleLyricsPronunciationLanguages 与 TTML 格式转换，先作为行为对照候选，等待可审查提交和中文/第三方歌词实测，不移入尚未公开代码。再次核实上游 HEAD 仍388164c7，以上均不作为本轮新增修复交付。

本地完整验证通过：1433项Gradle单元测试（失败0、错误0、跳过0），所需应用/库 Lint、Debug与Release构建均成功；33项Python测试、架构边界、9个精确profile数据、玻璃来源与固定actionlint检查通过。新能力73个方法及23个字段对实际官方APK的完整描述符/访问标志校验通过。临时清理的仅为一小时前可重建的Gradle构建缓存，未删除用户数据或改签名。完整验证后仅校准开关说明文字，避免把恢复中关闭与正常排空的不同流程混为一谈，随后按最终源码再次验证。具体测试包含24项模拟宿主音频代理测试、前向FIFO/时钟/EOF与有界恢复策略测试；均不代替实体设备音频验收。

最终收尾新增“原生正在切换且 canSeek 暂不可用时用户拖动”的位置遮蔽：取消恢复直接使用用户请求位置（包括向后拖动），同时设置原曲 window/position，避免普通宿主 seek 在准备阶段被忽略后落回旧进度。新增 core 与真实代理模型回归用例。前一次仅说明文字的增量构建为纳入此修复而主动中止，不计作最终通过；重新执行完整检查。

最终修订完整复跑成功：1435项单元测试（失败/错误/跳过均0）、所有上述必需Lint、Debug/Release构建通过，33项Python测试及架构/profile检查再次通过。后续只补充该最终源码的云端CI、签名和正式Release核验，不将中止的增量检查计作通过。

首次推送 a9273fc26505e7e718515e98d75ff07e7d86b5bd 的 Vercel 状态失败，部署 dpl_8zkmnVnjfq1yP5Pkae5cntyhSVeS；连接即使显式使用 cancarl 团队 ID 仍不能读取该项目/部署日志（404，搜索 lyric 为空）。未将此状态算作通过。本地对最终网站源执行同一构建，复现了新增 docs/native-playback-buffer.md 未登记内容映射的确定性失败；补齐功能指南分组及中英文标题，重跑网站检查后推送修正。本版尚未发布或创建标签，不增加另一个版本，也不覆盖任何既有 Release；首个 SHA 的待定/随后取消运行不算最终通过。

网站补映射后生产构建、25项单元测试、Lint、类型和64篇文档链接检查通过。浏览器发现原有 sitemap 用例硬编码68条，新增双语文档后实际70条，其他19项通过，1项原有可选截图用例未启用。将用例改为逐条核对内容清单与六个入口的完整官方URL集合并拒绝重复，而非删除检查或只放宽数量；随后复跑全套浏览器流程。

网页修正后完整浏览器复跑成功：20项必要用例通过，失败0；原有 UPDATE_SCREENSHOTS 选配截图采集用例仍未启用（1项跳过，不计为已验证用例）。生产构建、25项网页单元测试、Lint、类型及64篇文档链接检查均通过。Android 源码未再变动，最终1435项及全量Lint/双变体构建的证据仍适用；修订后的完整提交必须另等云端CI和固定签名通过，再发布。


### 本轮最终云端状态：源码完成，1.7.5 正式交付被 GitHub 启动异常阻塞

本次仍按11-11计划 Day3 登记，跨北京时间午夜继续执行没有重置周期。最终功能源码为 [a9273fc26505e7e718515e98d75ff07e7d86b5bd](https://github.com/Laoch832/LyricWave/commit/a9273fc26505e7e718515e98d75ff07e7d86b5bd)，网站修正后的完整候选为 [fb0472a5a9e71d030cec81dfee8a1244fb650f60](https://github.com/Laoch832/LyricWave/commit/fb0472a5a9e71d030cec81dfee8a1244fb650f60)，均以已验证的 Laoch832 /173591322 /User 个人账号推入 main，没有强推。后续仅补充维护记录，不是第二个功能版本。

- 源码自动触发的 [Android CI 43096400237](https://github.com/Laoch832/LyricWave/actions/runs/43096400237) 和 [网站CI 43096400218](https://github.com/Laoch832/LyricWave/actions/runs/43096400218) 持续queued且jobs为空；旧 a9273fc2 运行已被修订替代，不计作通过。尝试取消旧运行及force-cancel均收到409“Cannot cancel a workflow run that has not been queued yet”，没有声称取消成功或修改其他项目。
- 对同一完整 fb0472a5 候选执行一次明确 publish=false 的手动Android验证及手动网站验证：[Android 43097190556](https://github.com/Laoch832/LyricWave/actions/runs/43097190556)、[网站43097193940](https://github.com/Laoch832/LyricWave/actions/runs/43097193940)。两者均在生成任何job前以startup_failure结束，页面Annotation为“An unexpected error has occurred and we've been automatically notified”，没有可读取的测试/构建job日志。首次错误请求ID分别为2d26cbab-de10-11f1-8846-004b7b167d9a、67c7e8d4-de10-11f1-8732-d6b47e522a75。
- 按页面建议分别重新运行一次，等到两项再次completed/startup_failure、jobs仍为空，未把触发重试当完成。重试后请求ID为9C3F:D611C:2E58ED5:939AF38:6AF4D346、D874:14ECFB:1482A34:411C275:6AF4D357。Android build.yml与已成功1.7.4的版本完全一致，固定actionlint通过；GitHub公共状态页当时仍显示All Systems Operational，不能据此掩盖本仓库的具体失败，也没有无依据改动有效的签名流程或减少检查。
- 网站修正后的 [Vercel部署ALQfFGvuNfiu24H5myFDp82gezTm](https://vercel.com/cancarls-projects/lyric-wave/ALQfFGvuNfiu24H5myFDp82gezTm) 对完整fb0472a5提交报告success；公网新增缓冲说明及版本API实测200。该部署成功不等于GitHub网站CI通过。Vercel连接仍无法读取指定项目/部署日志及管理员环境变量；私有反馈UTC11-10/11-11未检查，不是零故障。
- 1435项Android/JVM测试、必需Lint与双变体构建、33项Python、新96项原生接口实包契约校验均为本地成功证据；网站生产构建、25项网页单测、类型/Lint/64篇文档链接和20项必要浏览器流程也在本地通过。它们不能代替云端检查、固定签名及真机播放验收。
- 截至UTC2026-11-11T20:47，1.7.5 /137未发布、没有v1.7.5标签、没有本版固定签名APK或可核验发布附件。没有创建预发布、覆盖既有Release、提取或重建密钥。GitHub最新正式版仍为 [v1.7.4](https://github.com/Laoch832/LyricWave/releases/tag/v1.7.4)：作者Laoch832，draft=false、prerelease=false，目标5274ec072b9a1c67841cc81016887e7564d4561a；它不包含本轮PCM缓冲功能。

下次维护先读取此记录及最新CI，恢复GitHub启动服务后，直接继续现有1.7.5候选的完整检查、固定签名和个人账号正式发布，不重复开发此缓冲功能、不仅因本次未发版而再制造新版本、不把待定或startup_failure算通过；如从新增维护记录后的main发布，必须核验该完整提交的新CI与签名来源，再创建对应v1.7.5正式Release并实际下载五个附件核对SHA/固定证书/latest/作者/draft=false/prerelease=false。原定可恢复分享草稿仍未交付，保留原开发分支；播放真机验收和私有反馈权限仍是独立未完成事项。

## 2026-11-15（Day7）维护：下载进度可靠性与后台通知候选（隔离分支）

计划日期按北京时间计：2026-11-09 为 Day1，11-15 为 Day7（第三个三日周期的 Day1），下一交付窗口为 11-17。起点 main 为 [9f6a8dd2bc4e654da23e586f6d3a014802167031](https://github.com/Laoch832/LyricWave/commit/9f6a8dd2bc4e654da23e586f6d3a014802167031)；GitHub 已核实当前操作者 Laoch832 /173591322，仓库具 push 权限，main 没有未合并 PR/Issue。未覆盖既有 1.7.5 /137 缓冲实现，不重复发布。原计划的可恢复分享草稿仍保留在 codex/share-drafts-20261109（Day2 代码 7292c566c4e2492e2db961db1f5b6b3fa9d01e08），没有完成端到端流程或进入正式版；本轮 Day7–9 首选接续该逾期大功能，不能以小改动冒称完成。

### 上游与宿主版本基线（仅阅读，不自动写上游）

- 上游 [Zennmn/AM-plus-plus@ad7b2475d98fbcba1d6c5e991c3dc290de6a1592](https://github.com/Zennmn/AM-plus-plus/commit/ad7b2475d98fbcba1d6c5e991c3dc290de6a1592)（提交日期 11-14）相对本仓库已登记的 [388164c74de63d05495d91f8a83164fb4772ca31](https://github.com/Zennmn/AM-plus-plus/commit/388164c74de63d05495d91f8a83164fb4772ca31) 多 26 个祖先提交（通过 388164c...ad7b2475 的 GitHub 比较接口核实）；#131/#132 的 Miuix 设置与平板界面更新已在此前历史，不能重复计入。本轮主要新增：#135 的 LLM 歌词发音/转写与独立轨道缓存；[#136](https://github.com/Zennmn/AM-plus-plus/pull/136)、[#137](https://github.com/Zennmn/AM-plus-plus/pull/137) 的插件设置子页、宿主驱动滚动/返回；[#138](https://github.com/Zennmn/AM-plus-plus/pull/138) 的 1614 发音/标点对齐，对应提交 [a02f5ada898d068c79acab5eeffaf6322f905b79](https://github.com/Zennmn/AM-plus-plus/commit/a02f5ada898d068c79acab5eeffaf6322f905b79)。插件设置及歌词模型已与 LyricWave 自有分享、缓存和宿主能力集存在重叠；未经精确契约比对及全量测试不得整仓同步。本日无直接 cherry-pick；保留上述原始 SHA/PR 作为筛选基线。上游最新语义正式 [v1.6.8](https://github.com/Zennmn/AM-plus-plus/releases/tag/v1.6.8)（10-31/11-01）未出现新正式 Release。
- 对 [Issues 全状态近期记录](https://github.com/Zennmn/AM-plus-plus/issues?q=sort%3Aupdated-desc) 检查：新增 [#134](https://github.com/Zennmn/AM-plus-plus/issues/134)（11-12 创建、11-13 更新）报告自定义歌词在自然切歌时偶尔残留到下一曲，作者称已知，但本仓库尚无同曲目/同版本重现，P1 待验证，优先检查 source identity/会话失效；[#139](https://github.com/Zennmn/AM-plus-plus/issues/139)（11-14）请求“等当前曲播放完再停止”的睡眠定时行为，P2 体验候选，须与宿主原生睡眠定时及队列进度契约核对；[#140](https://github.com/Zennmn/AM-plus-plus/issues/140)（11-14）硬件独占请求按用户要求排除，不移入 USB 驱动。旧 [#133](https://github.com/Zennmn/AM-plus-plus/issues/133) 平板掉帧和 [#69](https://github.com/Zennmn/AM-plus-plus/issues/69)/[#38](https://github.com/Zennmn/AM-plus-plus/issues/38)/[#54](https://github.com/Zennmn/AM-plus-plus/issues/54) 仍维持原来的待验证/已覆盖历史状态；没有给上游评论、开 Issue/PR 或改状态。当前审阅基线最新 issue updated_at=2026-11-14T18:08:40Z（#140）。
- [Google Play 官方页](https://play.google.com/store/apps/details?id=com.apple.android.music&gl=us) 本次可公开确认的最近更新日期仍为 2026-10-29，但未展示 versionCode；[APKMirror 发行记录](https://www.apkmirror.com/apk/apple/apple-music/) 与 [APKPure 版本记录](https://apkpure.net/apple-music-app/com.apple.android.music/versions) 交叉核对公开正式版 7.0.0 /1614（2026-10-30）。本仓库已包含 7.0.0-1614.json 及 beta 1606、1607、1609、1613；无新的正式版需要新增 profile。本次未持 beta 测试资格进入封闭 Google Play beta，不能把受限查询当作“无更新”，也未宣称真机兼容新版本。

### 当日修复、小功能和验收

- 修复（下载体验可靠性）：一次任务结束后开启不同大小的下一版本下载，即使新任务累计字节没有回退，也必须清除旧速度与 ETA，待新的完整采样窗口再计算；任务从已知大小变为未知大小后亦不得展示虚构剩余时间。改动和回归位于 `core/.../UpdateTransferRate.kt` 与 `UpdateTransferRateTest.kt`，提交 [bc1ec418](https://github.com/Laoch832/LyricWave/commit/bc1ec41875c9d4960e7f81b8e8a65009ad06a446)、[cdda3c78](https://github.com/Laoch832/LyricWave/commit/cdda3c78df04f5fd0a944c83fc35f3c08cb96fe0)。
- 新小功能（可观察体验）：在模块所属后台下载前台通知的副文本显示由真实已接收字节与经过时间采样计算的 KB/s 和剩余秒数；CHECKING、失败、未形成可靠速度样本时不展示估计。保留既有通知的取消操作、原生下载身份和签名验证。改动与 Robolectric 测试位于 `app/.../UpdateDownloadService.kt` 和 `BackgroundDownloadTest.kt`，提交 [b441c8a2](https://github.com/Laoch832/LyricWave/commit/b441c8a28253eb8726020be75c3eda93146dfca9)、[fb9b56b5](https://github.com/Laoch832/LyricWave/commit/fb9b56b5b332f7028f3f197ad9d04d258a5373ee)。
- 为避免 CI 不可用时将未验证 Android 改动混进正式版，两项均暂存在 [codex/maintenance-20261115](https://github.com/Laoch832/LyricWave/tree/codex/maintenance-20261115)，**未合入 main、未增加 1.7.5 版本号、未发布**。独立 Kotlin/JVM 最小回归验证了新增跨任务大小切换条件：旧逻辑在断言失败、新逻辑编译并通过；不等于仓库 Gradle 全套测试。新增 Robolectric 用例尚待 CI/Android 构建执行，通知实际展示仍待真机。

### 阻塞、后续和发布状态

- 最新 main 的 [Android CI 43098250221](https://github.com/Laoch832/LyricWave/actions/runs/43098250221) 和 [网站 CI 43098250148](https://github.com/Laoch832/LyricWave/actions/runs/43098250148) 自 11-11 一直 queued、尚未创建 job；此前手动工作流均 startup_failure（见上一条）。**没有**对应完整 SHA 的成功云端单测/Lint/构建/固定签名结果，不能推送 v1.7.5 标签或声称正式交付。仍须在恢复 GitHub Actions 后先为已有 1.7.5 取得同 SHA 完整成功并按既有正式发布流程验证，而非重做 PCM 实验。
- 指定 Vercel 项目 prj_vJB9MDcDxOdVawTowZOMHsWxbAAy 和 FEEDBACK_ADMIN_TOKEN 环境变量通过当前连接均返回404，按项目名称查询也没有可访问结果；UTC2026-11-14/15 的私有反馈**未读取**，不能记作无报告。未输出密钥、未修改 Blob 私有权限或提交原始日志；须恢复原团队权限后补查所有分页并按 record ID 去重。
- 复用现有正式 [Release v1.7.4](https://github.com/Laoch832/LyricWave/releases/tag/v1.7.4)：作者 Laoch832，draft=false，prerelease=false，标签 SHA 为5274ec072b9a1c67841cc81016887e7564d4561a。**本日无新正式 Release**；没有新 APK/校验和/固定签名可核验。本地环境无法通过公开 Git 网络克隆完整仓库，且未连接实体设备；分支改动须继续接受 CI、Lint、构建和真机下载通知验收，才可合入正式发布。

### 本轮 CI 实际发现的通知崩溃与后续证据

- [第一次分支 Android CI 43681671281](https://github.com/Laoch832/LyricWave/actions/runs/43681671281) 的 Source checks 成功，但 `:app:testDebugUnitTest` 的新增通知回归测试 `BackgroundDownloadTest.kt:76` 因 `UnknownFormatConversionException` 失败（344 项测试，1 失败），其余云端步骤不能算通过。根因在实际 `UpdateDownloadService.notification()` 已有文本 `"$percent% · %.1f / %.1f MB · %d".format(...)`：插值后的百分号被 `String.format` 错误解析为格式指令。此前没有通知实绘的回归测试覆盖这个边界。
- [修复提交 b22a06802d3f3927649a088474cb4875c7b64379](https://github.com/Laoch832/LyricWave/commit/b22a06802d3f3927649a088474cb4875c7b64379) 分离字面百分比与余下数值格式化，保持实际下载量、线程数和通知流程不变。新增通知测试兼顾速度/ETA与真实通知正文调用，因而可以检查这项生产回归。失败的第一次 CI 仍如实保留，后续仅以新 SHA 完整结果为准。
- 同日额外复核 [APKMirror 7.0.0 Android 11+ 发行条目](https://www.apkmirror.com/apk/apple/apple-music/variant-%7B%22minapi_slug%22%3A%22minapi-30%22%7D/) 可见历史 beta 7.0.0-beta /1611（10-14 上传），**本仓库没有 1611 profile**，也不将此旧 beta 在无实包符号/接口核对的情况下标记支持。当前公开发行最高正式仍为 7.0.0 /1614，最高可见 beta 为 /1613；Google Play 受限的私测更新仍未独立核实。
- 延续原开发分支 [codex/share-drafts-20261109](https://github.com/Laoch832/LyricWave/tree/codex/share-drafts-20261109) 的已有五个实现提交，在基于当日最新 main 的 [codex/share-drafts-20261115-rebased](https://github.com/Laoch832/LyricWave/tree/codex/share-drafts-20261115-rebased) 复用原私有编解码、24小时超时、原子存储及测试，并只在新 `MomentsSharePanel` 中植入保存/恢复/清除，保留 main 当前的 `MomentsShareHandoff` 接收器、运行截止和跨应用调用身份。新增“恢复草稿不自动分享，用户明确点击后才进入网易云原生流程”Robolectric 组合回归。此项为 Day7 大功能开发进展，**不属于今日正式版**，最终流程及真机仍待验证。

### 2026-11-15：CI 完成后追加核验

- 本轮新增的两个研发分支的最终 GitHub Actions：① [下载修复与通知增强 43682500111](https://github.com/Laoch832/LyricWave/actions/runs/43682500111)，SHA `23912fa9126457cfa6f50a09ebb8343d6df07f66`，Source checks、`:core:jvmTest`、Android 单元测试、Lint、assembleDebug/Release **success**（673 Gradle tasks），签名和正式发布按分支策略 skipped；② [可恢复分享草稿 43682066592](https://github.com/Laoch832/LyricWave/actions/runs/43682066592)，SHA `fa4e864160e769d7626c17a9813ecb8f38c180fa`，源码检查/Android 单测/Lint/构建 **success**（673 Gradle tasks），签名和发布 skipped。两分支不等于已进入 main，两个功能仍需 Android 真机/网易云原生分享完整验收。
- [正式主线 Android CI 43682496331](https://github.com/Laoch832/LyricWave/actions/runs/43682496331) 与 [Website 43682496313](https://github.com/Laoch832/LyricWave/actions/runs/43682496313) 均于 2026-11-15 **success**，同一主线 SHA `a27d9c4c7bbbaf70959b39bbba80a8b139657be2`（本轮之前仅维护记录变更，保留原 1.7.5/137 正式候选源代码）。主线 Android 的 `Verify and sign APK` job **success**，在 [LyricWave-signed CI 构建产物](https://github.com/Laoch832/LyricWave/actions/runs/43682496331/artifacts/14149286787) 上传已验证固定签名的 `LyricWave-1.7.5.apk`。同源 unsigned ZIP digest=`bc4442baa7eca1996e4c87aac90a5455da0a5bd3acb45043380721ada33197df`，CI 签名校验所用证书 SHA-256=`4ec2f441139585083e476b596a503db7e6c459ec1ca1d9bcf59d815b6981da53`；以上为工作流证据，不把 ZIP digest 充当 APK 的哈希。
- 主线发布作业 `Publish as Laoch832` **skipped**，本次没有触发 `workflow_dispatch publish`，也没有生成 `v1.7.5` 标签或正式 GitHub Release；当前最新正式仍是 [v1.7.4](https://github.com/Laoch832/LyricWave/releases/tag/v1.7.4)，其 `draft=false`、`prerelease=false`。**1.7.5 仅完成测试与固定签名 CI，未达到“正式发布完成”**。当前连接的 GitHub 写入动作不含创建 Tag/Release 或 workflow_dispatch，不能合规触发个人账号发布；不得以 CI artifact 代替正式 Release。
- 本行是通过 GitHub 连接器追加的仅文档更改，因此上面主线 successful SHA 指追加前的完整代码+记录提交；追加后产生的新 SHA 还需重新检查 GitHub CI。已验证操作者 Laoch832/173591322，未对上游写入或修改正式签名凭据；Vercel 反馈项目权限仍 404，UTC 11-14/11-15 反馈尚未检查。

### 2026-11-15：当前聊天续办，整合可验收功能（计划日 Day7）

- 开始重新读取 AGENTS.md、CONTEXT.md、docs/ci-and-releases.md，基于 main `3d7f90d2ec3e0ce43d2ba77355568df1a2798c74`，保留此前提交及用户修改。复用下载分支 bc1ec418/cdda3c78/b441c8a2/fb9b56b5/b22a0680 与草稿分支 961244e2/d477c6e5/acb886de/551e977f/01f201b9/e29f8c5b/fa4e8641，使用 cherry-pick -x 保留来源；没有重复建 PR 或重新开发同一功能。1.7.5/137 曾通过签名 CI 但未发布，本次有新增实际功能，整合递增为 1.7.6/138；此前“CI 尚不可用”记录是历史状态，不能用于描述现在。
- 上游仍为 [ad7b2475d98fbcba1d6c5e991c3dc290de6a1592](https://github.com/Zennmn/AM-plus-plus/commit/ad7b2475d98fbcba1d6c5e991c3dc290de6a1592)，相对已纳入基线 388164c7 多 26 个祖先提交；正式 Release v1.6.8 未变。新增审阅 [PR #141](https://github.com/Zennmn/AM-plus-plus/pull/141)（head 5329045f926d9334f1bf2b2cb6dd9d5ddedf88dd）的在线歌词、手动覆盖和偏移/缓存改动，作者说明仅构建验证；与本仓库歌词源身份及缓存重叠，暂不合入。Issue/讨论增量基线推进至 2026-11-15T11:32:50Z；#134 自然切歌歌词残留仍待本仓库复现，#139 等曲终停止为体验候选，#140 USB 独占按用户要求排除。没有上游写入。
- 本次 [Google Play](https://play.google.com/store/apps/details?id=com.apple.android.music&gl=us) 返回 200，公开更新日期仍是 2026-10-29，未公开 versionCode；beta 入口重定向登录，未核实最新私测；APKMirror 本次 403，不能称查询无更新。已确认的正式宿主仍是官方签名 APK 7.0.0/1614，SHA256=49e83b64fccff79310c7dff174e02228dd0455a3d87df4d9655d1e4f8cd2e351。没有新增未经核对的支持版本。
- Vercel MCP 连接仍 404，但用户完成的官方 CLI 登录已核实原团队 Owner 与同一项目 ID；以 CLI 只读取指定 FEEDBACK_ADMIN_TOKEN 单项，凭据仅在权限 0600 临时文件/请求内存，读取后删除。私有 Blob 权限不变，未提交原始日志/用户内容。UTC 11-12/13/14/15 全部分页分别 1/2/3/1 页、18/34/44/19 批，共 531 个唯一记录，其中 4 个已读、527 个新增；按本地私有 record ID 检查点去重。此前 11-09 至 11-11 的 559 个唯一记录已检查，历史“反馈未检查”阻塞已解除。
- 匿名分类主要为模块 1.7.4、宿主 7.0.0/1614：DRM Native -20/component -42650 共 168、-25/-42671 共 51、DrmSessionException/RuntimeException 共 25；-20/-42668、-28/-42669、-26/0、DrmLicenseKeyException/-1 各 1。分享 result 102 共 70，表示拒绝而非超时，旧记录未含细分原因，不能断言全为某一根因。NoSuchMethodException 22、反射包装/IllegalArgumentException 2、IllegalStateException 1 仍待定位；不把无异常事件全算崩溃，不推断用户人数。未知原生码不重分类为账号问题，也不能据此断言自定义内核有错。

#### 本轮验收标准与实现

- 修复：真实官方 APK 的 AAC 使用 SVMediaCodecAudioRenderer，而旧缓冲仅连接 SVAudioRendererV2。现在两条原生 PCM 路径均可实时接入，采集原生 configure 参数，接续原先未完成的 ByteBuffer，避免重复 AAC 去首尾配置。暂时下一首可用不同 renderer，但其 sink 不允许写物理输出；原曲必须返回原输出。新增加的接口与访问标志已对官方 APK 核对，共 105 项精确方法/字段契约。旧全 profile 的 270 项历史 UI 符号不匹配并未因此修复，deviceValidated=false，不宣称整体宿主适配或真机通过。
- 修复：下载通知的百分号不再触发格式化异常；换文件/停滞后清除旧速度估计；多连接采样串行保护。小功能验收：通知按真实字节与单调时间显示 KB/s 和剩余秒数，无可靠样本不虚报 ETA，取消仍可用。
- 分享修复验收：Android 15+ 使用系统身份共享；结果调用关系缺失时仅接受系统初始调用者、安装 UID 与官方证书一致，拒绝自报包名/不可信来源。过期有效请求返回取消；拒绝仅附匿名枚举原因，方便后续定位 102，不上传链接、UID 或编辑内容。
- 大功能：延续 Day1 已选的可恢复分享编辑流程，原 Day3/Day6 未交付如实保留，不重新计时。当前 Day7（下一周期交付日 11-17）补齐同曲草稿保存、恢复、清除与 24 小时过期的端到端流程；恢复不发送，用户再次明确点击才进入网易云原生面板。它是可使用的用户功能，不把内部契约或日志改名充数。实体机长播、网易云到微信封面和 OEM 分享身份仍未验收。
- 最终测试、完整提交、CI 与正式 Release 核验将在下条追加；此处实现与本地测试进展不等于已发布。

- 整合本地验证：1458 项 JVM/Android 单元测试零失败（含 core:jvmTest、31 项实际 AudioSink/宿主事务测试、分享草稿与身份拒绝/过期回归）；app Debug/VitalRelease 以及 glass、host-applemusic、host-netease、plugin-api、plugin-runtime 的 Debug Lint 通过，Debug/Release APK 均构建成功。33 项 Python 测试、架构、profile 数据、glass 源码和固定版 actionlint 通过；官方 APK 的新增 105 项缓冲契约验证通过。这些是模拟/静态/构建证据，未替代真机验证。

#### 1.7.6 正式交付核验（2026-11-15 计划日续办）

- 功能提交：AAC/无损输出与兄弟解码器静音 [c48aa8b5](https://github.com/Laoch832/LyricWave/commit/c48aa8b5)、Android 15 分享身份 [de115c0f](https://github.com/Laoch832/LyricWave/commit/de115c0f)、多连接速度采样 [0e80a490](https://github.com/Laoch832/LyricWave/commit/0e80a490)。整合发布源码完整 SHA 为 [98de438b07cd09d54c5172ab69036999b8a25f48](https://github.com/Laoch832/LyricWave/commit/98de438b07cd09d54c5172ab69036999b8a25f48)。之前已验证的下载与草稿分支历史已进入 main，未采用 PR 交付。
- 推送前重新获取远端 main 并确认祖先关系，验证个人 Laoch832/173591322/User；未强推。上述完整 SHA 的 [Android CI 43753675898](https://github.com/Laoch832/LyricWave/actions/runs/43753675898) 源码检查、单测/Lint/两种构建、固定签名全部 success；[网站 CI 43753675884](https://github.com/Laoch832/LyricWave/actions/runs/43753675884) success，Vercel 部署检查 success。仅在这些结果完成后手动运行 publish=true。
- [正式发布流程 43754381088](https://github.com/Laoch832/LyricWave/actions/runs/43754381088) 对同一完整 SHA 重新完成 Source checks、Android tests/lint/builds、Verify and sign APK、Publish as Laoch832，四项均 success。已查询 [Release v1.7.6](https://github.com/Laoch832/LyricWave/releases/tag/v1.7.6)：作者 Laoch832/173591322，draft=false、prerelease=false，tag v1.7.6 解析到 98de438b07cd09d54c5172ab69036999b8a25f48，target_commitish 一致，GitHub latest 正式 Release 正是本次版本。
- 实际下载全部五个附件 LyricWave-1.7.6.apk、SHA256SUMS.txt、SIGNATURE.txt、build-metadata.json、client-update.json。APK 12014496 bytes，SHA256=`709e46c314879018c2c95aa1e9432000b095b00182fa15848361d9e56e58aedb`，与校验和及同次构建元数据一致；apksigner 确认 v2 签名有效，证书为既有固定指纹 `4ec2f441139585083e476b596a503db7e6c459ec1ca1d9bcf59d815b6981da53`。aapt2 确认包名 dev.amenhancer.module、versionName 1.7.6、versionCode 138 和桌面激活状态入口；检查实际 APK 含缓冲、草稿与身份验证实现，新图标资源未变。
- 网站附件路径实际返回 application/vnd.android.package-archive 与 Content-Disposition 的 filename 和 filename*=LyricWave-1.7.6.apk，未以 .bin 交付。发布后首次取附件遇到发布列表缓存旧值导致 404，缓存刷新后同一路径成功，未修改或覆盖 Release。[客户端更新 API](https://lyricwave.canz-monkey.cn/api/v1/client-update) 已返回 v1.7.6/138、正确完整提交、固定证书与 APK 哈希，摘要、六项改动和提示逐项匹配本版本配置；API 有意不公开 unsignedApk/unsignedSha256，核验按其公开七项权威字段对比。整数版本比较的低于/等于/高于路径有单元测试，当前或更高版本均显示最新，不提供降级。
- 补充反馈定位：22 条 NoSuchMethodException 的匿名栈集中在 AppleDataBindingMetadataHooks.refreshGenericRecyclerItems → AppleReflection.call，属于目录元数据刷新路径，待核对具体缺失契约，不当作本次 DRM 缓冲修复的已解决项。权限已恢复到可用 CLI 路径，不再要求用户重复登录。唯一尚缺的验收环境为实体 Android 手机：真实听音、DRM 长播、后台/蓝牙及网易云到微信卡片封面待测，不能用 1458 项测试宣称通过。
- Day7 的每日修复与通知速度/ETA已正式交付；逾期的可恢复分享草稿流程本次补交付，旧未完成日期不抹去。下一个三天自然日交付点为 11-17，后续维护应以真实反馈与当前可用流程继续选择，不能重复计算本轮功能。本段是发布后仅文档记账，不另增功能版本；随后文档提交的 CI 不改变 v1.7.6 已核实的源码 SHA 或附件。

### 2026-11-17（北京时间计划日 Day9；UTC 11-16 执行）：更新下载可靠性与续传开发

- 开始读取最新 AGENTS.md、CONTEXT.md、docs/ci-and-releases.md、目录指令和此前维护记录，重新获取 origin/main 与 upstream，基线 main 为 e9e61c486d2e8728fc8e5f49817652b3f6190b83。上一轮 v1.7.6 已正式发布，源码 98de438b、文档 e9e61c48 对应 Android/网站 CI 均成功；不重复计算昨天的缓冲、草稿或 ETA。当前没有未合并 fork PR，本仓库 Issues 已关闭，不能把查询受限记成不存在问题。
- 上游 main 仍为 [ad7b2475d98fbcba1d6c5e991c3dc290de6a1592](https://github.com/Zennmn/AM-plus-plus/commit/ad7b2475d98fbcba1d6c5e991c3dc290de6a1592)，相对已纳入基线 388164c7 的 26 个祖先提交尚需逐项契约审查；正式 Release 仍 v1.6.8。开放 [PR #141](https://github.com/Zennmn/AM-plus-plus/pull/141) head 更新至 9571d7c6ad82b2435578add8968e446cebfa9b82，阅读了更新说明和讨论：实时歌词来源、TTML 偏移/缓存与 LLM 请求改动仍与本仓库架构重叠，不因其仅构建/Lint 通过就直接移植。#134 歌词自然切歌残留、#139 曲终停止候选和已关闭 #136/#137/#138 的既有状态未变；USB #140 继续排除，无上游写入。
- 新 [Issue #142](https://github.com/Zennmn/AM-plus-plus/issues/142)（2026-11-16，增量审阅基线 updated_at=2026-11-16T15:37:42Z）报告 7.0.0/1614 设置注入时 pi.l 缺失，讨论确认来源为 Play、更多设备资料待补。核对本仓库同版本 profile 的 preferenceItems 也引用 pi.l，并解析本机已确认官方 APK 全部 DEX，确实未定义 Lpi/l;。这与此前登记的老 UI 契约不匹配相关，P1 待逐项适配及运行验证；属于静态确认的相同风险，不能声称所有设备必现或已修复。未通过替换所有混淆名、静默首个匹配等方式掩盖问题。
- [Google Play 官方页](https://play.google.com/store/apps/details?id=com.apple.android.music&gl=us) HTTP200，公开更新日期仍为 2026-10-29，未提供 versionCode；beta 入口要求 Google 登录，最新私测未核实。APKMirror 本次恢复 HTTP200，按 Apple 专属发行链接而非页面广告中的版本字符串核对，最新条目仍 [7.0.0](https://www.apkmirror.com/apk/apple/apple-music/apple-music-7-0-0-release/)，beta 仍为 7.0.0-beta；APKPure 本次403。已确认正式宿主仍 7.0.0/1614（历史来源日期 2026-10-30），未新增支持 profile、未声称受限渠道没有更新。
- 私有反馈通过已验证的 Vercel CLI 原团队/项目读取指定单项管理员凭据，权限0600、读取后删除，不输出凭据、不提交原始日志或用户内容，不改变 Blob 私有权限。UTC11-16 全1页20批、11-15 全2页23批，共94个唯一 record，40个已读、54个新增，按私有本地 record ID 检查点去重；下述分类是本次94条聚合，不推断独立用户人数。旧1.7.4有3条 DRM/RuntimeException，旧1.7.3有4条 NetworkConnectionDenied、各1条网络超时组合，旧1.7.4下载控制异常4条；1.7.6有1条反射包装/IllegalStateException，匿名栈指向 FragmentPhoneChromeBinding.selectNavigation 经宿主访问 getChildFragmentManager，列为页面生命周期 P1 待复现，不当作 DRM。主要分组未含异常不能推出整体没有错误，1.7.6样本不足以证明 DRM 已消失。

#### 当日修复与用户体验功能验收

- 修复：昨日实际发布验收出现新附件第一次404、索引刷新后成功。今天补充复现“缓存列表缺新 ID、最新公开列表含新 ID”，下载路由仅刷新一次本仓库公开列表；失败返回可重试503，不将未知 ID/错误文件名变成任意 URL 下载。128并发刷新在同一服务实例合并为一次请求，后续分段复用刷新后的列表，避免新增多线程请求风暴。
- 小功能：镜像遇到 IOException 或HTTP404/408/425/429/5xx，内建下载自动尝试一次 GitHub 原始来源，通知与面板显示实际来源；显式选原始来源不循环换源。原尝试必须关闭连接并清理部分文件才启动新来源，源间不混写；取消优先；校验和、不安全跳转、权限拒绝等不触发换源。仍核对同一 APK 的大小、哈希和安装签名，无外置下载器、无自动安装。
- 本轮大功能选定“中断下载续传”：目标在断网或模块进程重启后复用已验证分段，减少重下；验收需覆盖精确资产身份、分段哈希、损坏区块、取消/并发写入、进程重启和最终 APK/签名校验。实现隔离到 codex/download-resume-20261116，原交付日为 Day9（11-17），本轮仅完成原型，未达完整交付标准；不把原型算成正式功能，不抵扣上述每日两项。
- 验证进行中。网站新增缓存/并发路由回归已通过；首次 Android 全套在 Robolectric 原生库解压时瞬时耗尽磁盘，17项为临时目录创建/原生库载入失败，不能记作通过。将清理本次生成的依赖/构建缓存后重新完成整套验证，不更改测试断言或签名绕过失败。最终提交、CI、发布与原型证据在后续追加。

- 本地重跑已完整成功：1463 项 JVM/Android 单元测试零失败；app Debug/VitalRelease 与 glass、host-applemusic、host-netease、plugin-api、plugin-runtime 的 Debug Lint 全部通过，assembleDebug/Release 成功。33 项 Python 测试、架构、profile/glass 检查和 actionlint 通过。网站29项测试、ESLint、TypeScript、生产构建、64篇文档内部链接检查通过；浏览器20项通过、1项视觉截图按配置跳过。网站构建/浏览器结束后删除本轮生成的 node_modules/.next 释放空间再跑 Android，没有放宽断言或改签名。端到端服务回归实际调用下载器从镜像503转到GitHub，确认通知/跨进程状态标明来源，仍进入 APK 校验；无实体机，真实网络/OEM流程尚待验收。

- 发布前补充了“镜像已写入1024字节后抛 IOException”的真实下载器回归：原来源进度归零，官方来源重下完整文件，最终哈希/字节一致且目录不残留旧 part。新增用例后 core:jvmTest 475项通过；原1463项完整 Android 验证仍是上一提交的实际结果，新提交须等待对应云端整套检查，不能复用旧 SHA 结论。
- Day9 独立续传原型已提交 [b1b2f6905ea7330567c90bdb9d04336a196ec3f8](https://github.com/Laoch832/LyricWave/commit/b1b2f6905ea7330567c90bdb9d04336a196ec3f8)，分支 [codex/download-resume-20261116](https://github.com/Laoch832/LyricWave/tree/codex/download-resume-20261116)。基于最新功能主线 a6e38dc4 后运行 core:jvmTest 478项及架构检查通过，覆盖精确资产ID/大小/版本/整包哈希身份、区块逐个重哈希、损坏或未写完区块排除、重叠/越界/小数偏移拒绝和取消。检查点不保存下载URL、凭据或文件路径；尚未接入下载器、原子持久化和恢复UI，不在 main，不计为今日已交付功能，后续继续完成流程，不顺延原11-17交付日。

#### 计划日期纠正与 1.7.7 正式核验

- 本轮开始错误地以环境 UTC 日期11-16计为Day8，之后只读核对自动任务记录：日程明确为 Asia/Shanghai 每日03:00，last_run_time=2026-11-16T19:01:27Z，对应北京时间11-17，下一次为11-18T03:00+08:00。因此本轮应是计划日11-17/Day9；前面的开发进展属于本轮，标题已纠正。11-17本应额外交付续传大功能，实际只有隔离原型，**未交付、逾期**，不改成次日截止、不把两项日常改动冒充大功能。日程未被修改；任务较旧的已完成运行记录不代表本轮结果。上一夜1.7.6续办亦跨UTC/北京时间，三天计数今后须按任务计划的北京时间核对，不能直接取环境UTC日期。
- 续传原型分支 [CI 43939301852](https://github.com/Laoch832/LyricWave/actions/runs/43939301852) 对 b1b2f6905ea7330567c90bdb9d04336a196ec3f8 的源码、Android单测/Lint/构建全部 success；按分支策略不签名、不发布。后续需接入私有原子检查点、下载器分段复用、取消/进程重启后的明确恢复入口，验证多个来源与并发写入以及最终整包哈希/固定签名。该未完成流程继续隔离，实际1.7.7 APK不含 UpdateResumeCheckpoint，已从下载的DEX核对。
- 发行明细补查：[Apple Music正式7.0.0](https://www.apkmirror.com/apk/apple/apple-music/apple-music-7-0-0-release/) 1614，10-30；[beta明细](https://www.apkmirror.com/apk/apple/apple-music/apple-music-7-0-0-beta-release/) 1613（10-30）、1611（10-14）均HTTP200可见。1611为历史未适配版本，未据此新增支持；Google Play封闭私测仍未核实。设置#142进一步静态证据显示官方getPreferenceItems使用ji函数接口、PageContent使用z0.n，与现有pi/z0.m契约不同；还需整体核对原生行模型和构造器，不能仅替换包名就宣称适配成功。
- 功能提交 [a6e38dc43d71876827e5d7c02e86ab65a8dd2d6b](https://github.com/Laoch832/LyricWave/commit/a6e38dc43d71876827e5d7c02e86ab65a8dd2d6b)，最终发布源码 [705fb2a9cd7845d29b3e3c6bff572b618df1a37a](https://github.com/Laoch832/LyricWave/commit/705fb2a9cd7845d29b3e3c6bff572b618df1a37a)。本地最终XML共1464项JVM/Android测试零失败；[最终Android CI 43939459871](https://github.com/Laoch832/LyricWave/actions/runs/43939459871) 源码/整套测试/Lint/两种构建/固定签名 success，[网站CI 43939459966](https://github.com/Laoch832/LyricWave/actions/runs/43939459966) success，Vercel检查success。验证个人身份Laoch832/173591322/User且远端main仍为同一SHA后，才触发publish=true。
- [发布流程43940933157](https://github.com/Laoch832/LyricWave/actions/runs/43940933157) 对同一705fb2a9完整SHA的四项作业（源码、Android、固定签名、个人发布）均success。[Release v1.7.7](https://github.com/Laoch832/LyricWave/releases/tag/v1.7.7) 作者Laoch832/173591322，draft=false、prerelease=false；标签与target_commitish均指向705fb2a9cd7845d29b3e3c6bff572b618df1a37a，GitHub latest确认指向本次版本，无覆盖旧Release或更换密钥。
- 实际下载五个附件：LyricWave-1.7.7.apk、SHA256SUMS.txt、SIGNATURE.txt、build-metadata.json、client-update.json。APK=12014496 bytes，SHA256=`f68987eb2dd43098919e7cee18cfad9bd4f0ecad87d537d55e906870f76c0b3e`，与校验和及同次构建元数据一致；apksigner确认v2有效、固定证书仍为`4ec2f441139585083e476b596a503db7e6c459ec1ca1d9bcf59d815b6981da53`。aapt2确认dev.amenhancer.module、1.7.7/139及桌面入口；草稿、分享身份和新图标保留，续传原型未混入正式包。
- 发布刚结束时客户端API仍显示旧v1.7.6/138，在这个窗口中对新版本五个附件的首次实际下载全部成功，无昨日404；APK响应为application/vnd.android.package-archive，Content-Disposition同时含filename与filename*=LyricWave-1.7.7.apk。客户端API随后也已核对为v1.7.7/139，完整提交、APK哈希/证书、摘要、两项改动和提示均匹配本次附件；保留60秒客户端配置缓存，不把传播等待记成已更新。低于/等于/高于权威整数版本的比较路径有单元测试，等于或更高均显示最新。
- 每日修复与自动换源已正式交付；续传大功能未完成。真机DRM长播、真实网络/OEM下载及分享封面未验收；设置#142契约风险、1.7.6导航生命周期异常待进一步适配/复现。Vercel反馈读取与GitHub权限本轮无阻塞，无需用户重复登录。此后提交仅补充核验记录，不再新增功能版本；后续文档CI不改变本次Release已核实源码与附件。


### 2026-11-17（北京时间09:00计划；新每周三次规则）

- 本轮按任务保存的 Asia/Shanghai 计划日期记账，实际启动 UTC11-17T01:43，不沿用前一轮03:00的旧日程和三天周期。任务已改为周二/四/六09:00，每次两个完整功能、目标六个真实 bug；旧 Day9 续传原型未交付的记录保留，本轮延续完成，不重复计算1.7.7自动换源。
- 已读最新 AGENTS.md、CONTEXT.md、docs/ci-and-releases.md 与历史维护记录；origin/main 为399c255e1de8dcf5eda4d5bbf8ae29367769bf9c，v1.7.7已正式发布，无未合并fork PR，仓库Issues关闭。确认没有并发维护同一功能的任务，使用现有 drm-buffer 工作树建立 codex/integration-20261117，复用已存在的续传原型。
- **完整同步**：已包含上游基线388164c74de63d05495d91f8a83164fb4772ca31 → [ad7b2475d98fbcba1d6c5e991c3dc290de6a1592](https://github.com/Zennmn/AM-plus-plus/commit/ad7b2475d98fbcba1d6c5e991c3dc290de6a1592)，26个新增祖先提交全部通过真实 merge 纳入，merge提交3b7dac74，保留全部历史和来源。14处冲突逐项整合；未用整树覆盖或ours策略。范围包括[#135](https://github.com/Zennmn/AM-plus-plus/pull/135)双轨音译与缓存v4、[#136](https://github.com/Zennmn/AM-plus-plus/pull/136)插件设置子页、[#137](https://github.com/Zennmn/AM-plus-plus/pull/137)全屏原生插件页和[#138](https://github.com/Zennmn/AM-plus-plus/pull/138)发音/标点对齐。上游正式版仍v1.6.8，开放PR#141不属于main新增历史，继续审阅不冒充已合并功能。无上游写入。
- 同步后清理不适用部分：上游“仅原生歌词参与AI”的限制与本仓库已承诺的在线/导入来源冲突，修正为当前明确选中来源，保留来源hash、代次和手动抑制保护；保留澜音私有请求记录、缓存检查/删除、200首配额与验证后持久化规则，并移植到独立双槽v4，不退回不带来源检查的结果覆盖。设置导航保留HDR/AI记录入口，旧插件兼容路径保留。均有合成顺序、来源变化、缓存/页面/UI回归测试，未删除其他上游功能。本次同步历史不含需交付的USB独占实现；USB继续排除，不注入微信。
- 上游Issues增量基线以本轮读取列表的updated_at记录为准，重点复核[#142](https://github.com/Zennmn/AM-plus-plus/issues/142)设置pi.l缺失及#141讨论，复用此前#134切歌歌词残留/#139曲终停止的待验证记录；不能把报告直接算作本仓库已复现缺陷。#142已在官方7.0.0/1614 APK确认另一组ji接口和z0.n组合，补齐整套方法/构造器/字段契约，精确选择唯一完整变体，原variant保留，缺失/歧义只降级设置注入。官方APK SHA256=49e83b64fccff79310c7dff174e02228dd0455a3d87df4d9655d1e4f8cd2e351，Apple签名88ba590ec2e1ea33c4458daf59489faee2cef297a9b4071e18cf82ef531100aa；verify-native-settings.py静态验证通过，3项变体回归通过，仍非真机认证、不增加泛化版本支持。
- 私有反馈：CLI读取指定项目的单个管理员变量（0600临时文件，使用后删除），未输出密钥、未提交原始日志、未公开Blob。上次已覆盖UTC11-15/16，本轮补齐UTC11-16/17并逐页读取：16日2页26批，17日1页1批，共86条唯一record，42已读、44新增，以私有本地ID检查点去重。1.7.7/宿主7.0.0/1614有23条DRM native=-20/component=-42650/state1；旧1.7.6另有4条NoSuchMethodException及各1条下载/控制/导航包装异常，1.7.3有3条NetworkConnectionDenied。分类不等于用户人数。DRM仍存在，未宣称恢复实验已解决；导航生命周期错误和真实手势返回仍待复现。

#### 两个功能的验收和真实缺陷

1. **中断下载续传**：复用独立分支[b1b2f690](https://github.com/Laoch832/LyricWave/commit/b1b2f6905ea7330567c90bdb9d04336a196ec3f8)并保留merge历史6e50028d。验收：下载服务、内嵌面板、备用页均连接默认开启的真实续传开关；失败/新进程重试同一资产只请求未完成且未损坏分段；显示重新哈希通过的复用字节；共享暂存有单写者锁，输出目录隔离；换源、无Range降级、取消清理和整包/固定签名验证不丢失。核心9项端到端传输测试覆盖断点、损坏、跨版本、锁冲突、取消、无Range、全包复用、哈希失败和共享暂存/输出隔离；进程回收后选项恢复、原服务管线和通知继续由Robolectric验证。真实OEM网络/焦点通知待实体机。
2. **AI歌词翻译与音译双轨补全**：验收：独立开关、共享API配置、当前选中TTML独立生成/缓存两轨，原时轴/主副唱保留，两任务任意完成顺序都保留已接受的另一轨，来源切换取消旧结果；真实调用和cache hit分开记录，不保存歌词或请求正文。已完成真实客户端fake HTTP与双完成顺序、非法响应/其他来源拒绝、原时间/文本保留、既有缓存和AI页面按钮测试；原生解析和真实API质量待用户设备确认。
- 真实小bug目前确认**3项**：①上述#142精确设置接口变体缺失；②多连接迟到回调使通知/跨进程下载进度倒退，新增乱序回调复现并串行单调提交；③进程重建用旧Intent覆盖用户连接数/续传选择，新增保存/重建路径复现并只在首次启动播种。均以修复前条件和对应回归为证据。不把合并冲突、测试、文档拆成bug。DRM和导航手势缺少真机稳定复现，未为凑六项直接修改高风险播放路径。最终数量和发布状态待完整CI后追加。
- 本地阶段：core/app/host定向测试通过；35项Python测试、架构边界、9个精确profile/592targets、glass参考检查通过。完整测试/Lint/两种APK构建正在执行；此前备用输出目录与后台共享导致原隔离断言失败，已修复生产代码并保留原断言，重跑通过。此段是开发记录，尚不表示发布。

- 本轮重新查询[Google Play正式页](https://play.google.com/store/apps/details?id=com.apple.android.music&gl=us) HTTP200，公开更新日期仍2026-10-29、无versionCode；[测试入口](https://play.google.com/apps/testing/com.apple.android.music)转Google登录，最新封闭beta未核实。[APKMirror正式](https://www.apkmirror.com/apk/apple/apple-music/apple-music-7-0-0-release/)与[beta](https://www.apkmirror.com/apk/apple/apple-music/apple-music-7-0-0-beta-release/) HTTP200，正式仍7.0.0/1614（10-30），公开beta1613（10-30）、历史1611（10-14），与上一确认无差异。本轮只增加已知1614设置契约变体，不将发现发行记录等同全功能/真机支持。

- 上游Issue检查基线：#142 updated_at=2026-11-17T01:42:45Z，已读新增设备截图讨论；#141=11-16T06:13:19Z，#140=11-14T18:08:40Z，#139=11-14T14:25:40Z，#134=11-13T18:12:58Z。上游main最终复查仍ad7b2475，fork开放PR为空，远端main仍399c255e；不把未变化的候选重复开发。

- 第一轮完整本地验证成功（7m10s）：1487项JVM/Android单元测试零失败，app Debug/VitalRelease与glass、host-applemusic、host-netease、plugin-api、plugin-runtime Debug Lint全部通过，Debug/Release构建成功；35项Python、架构/profile/glass与固定版actionlint通过。无实体机，不将这些结果当作真实DRM/分享/OEM验收。逐字音译增加模型错误English标记的协议回归，后续结果另记；最终SHA仍须云端整套验证。

- 同步后补充第4个实际缺陷：音译协议允许model用english_units把汉字/假名原文标为英文，从而绕过拉丁输出检查并缓存成伪音译。新增失败用例在原实现确实返回含“鏡よ”的ja-Latn轨道（expected null失败）；修复为英文片段仍需逐字保留且不含非拉丁字母。另测逐字英文保留、错误英文内容/索引拒绝、主副唱分组及时轴；原始字节比较排除写入引用key所需的namespace声明，未放宽正文/时间断言。最终目标按4/6真实bug报告，未将两个新测试算两个bug。

- 最后新增协议修复后，core:jvmTest 495项、app:testDebugUnitTest 358项、host-applemusic:testDebugUnitTest 508项全部重跑成功（1m12s），含AiLyricsActivityUiTest；其余上一轮未变模块128项，最终本地XML合计1489项零失败。完整Lint/两种APK构建为上述第一轮成功结果；最终源码将等待云端同SHA重做整套检查和固定签名后才发布，不用旧构建替代。续传和双轨功能的自动化验收完成，真机项明确待验收；本轮真实bug实际4/6，缺少两个已确认且可安全验证的独立缺陷，不制造改动凑数。


#### 1.7.8 正式交付核验（新每周三次规则首轮）

- 版本1.7.8/140；完整发布源码 [f295a55281993e6453c73f29aa4d31ca585d41c6](https://github.com/Laoch832/LyricWave/commit/f295a55281993e6453c73f29aa4d31ca585d41c6)，包含上游完整merge3b7dac74、续传原型merge6e50028d及最终实现。推送前验证个人Laoch832/173591322/User，获取最新main并确认祖先关系，普通快进推送，无强推、无PR。上游同步后SHA仍ad7b2475，未移除其他合格功能；冲突修正和来源规则见本节前文。
- 最终源码本地再跑全部测试、全部要求的Lint及两种APK构建，4m39s成功，1489项零失败；35项Python和架构/profile/glass/actionlint均通过。[Android CI 44006171016](https://github.com/Laoch832/LyricWave/actions/runs/44006171016)对上述完整SHA的源码、整套测试/Lint/构建和固定签名全部success；[网站CI 44006171110](https://github.com/Laoch832/LyricWave/actions/runs/44006171110) success，包括29项网站测试、20项浏览器测试（1项视觉截图按既有配置跳过）及64篇文档内部链接；Vercel生产部署检查success。普通main的发布作业按设计跳过，不将其当作发布完成。
- 确认以上必要检查全部完成且远端main未变化后，手动publish=true。[正式发布流程44007200867](https://github.com/Laoch832/LyricWave/actions/runs/44007200867)对同一完整SHA再次完成Source checks、Android tests/lint/builds、Verify and sign APK、Publish as Laoch832，四作业全部success。[Release v1.7.8](https://github.com/Laoch832/LyricWave/releases/tag/v1.7.8)实际查询：作者Laoch832/173591322，draft=false、prerelease=false，tag和target_commitish均指向f295a55281993e6453c73f29aa4d31ca585d41c6，GitHub latest正式版指向本次版本，未覆盖旧Release。
- 实际下载全部5个附件LyricWave-1.7.8.apk、SHA256SUMS.txt、SIGNATURE.txt、build-metadata.json、client-update.json，逐项对照同次构建元数据。APK=12084128bytes，SHA256=`92d6fe72a9f3ddb955fa8c6e986c090bc49f5106050c3057bc970b9c78a58bdb`；apksigner确认v2签名有效、固定证书=`4ec2f441139585083e476b596a503db7e6c459ec1ca1d9bcf59d815b6981da53`，aapt2确认dev.amenhancer.module/1.7.8/140及桌面入口。下载APK的DEX确认含UpdateResumeCheckpoint、ResumableUpdateDownload、LlmTransliterationDocument和LlmLyricsTrackComposer；实际打包profile包含ji.a精确设置变体且deviceValidated=false，既有缓冲/预加载、分享草稿、调用身份校验和新图标保留。
- 网站新附件首次实取成功，APK MIME=application/vnd.android.package-archive，Content-Disposition同时含filename及filename*=LyricWave-1.7.8.apk，无.bin后缀；[客户端配置API](https://lyricwave.canz-monkey.cn/api/v1/client-update)已实取为稳定v1.7.8/140，完整提交、固定证书、APK哈希、摘要、7项分项变化及提示全部匹配本版结构化配置。版本整数比较低于/等于/高于路径由现有测试覆盖，等于或高于不提示降级。
- **本轮两个功能均已随正式版交付**：可操作的内建续传（默认开关、后台/备用入口、实测复用字节、锁与取消/降级/整包校验）及AI翻译/音译双轨补全（独立开关、真实客户端、独立缓存、串行合成与请求记录）。不是未接入的原型，不重复计算上一版自动换源。真实小bug完成4/6：#142设置变体、乱序通知倒退、进程重建覆盖选项、错误English标记绕过音译验证。检查范围已包含上游新旧Issues、44条新增反馈、下载/歌词/插件/宿主测试，尚无另外两个充分确认且可可靠验证的独立小bug，不降低验收或凑数。
- 未完成项：1.7.7的23条DRM native=-20/component=-42650仍未解决；导航生命周期/左滑返回、真实DRM长播、原生设置加载、音译质量和网易云到微信封面/OEM通知仍需实体设备验收。新设置变体只有静态和模拟验证，绝不标成全设备兼容成功。GitHub/Vercel权限可用，不需要用户重新登录。后续安装1.7.8后强停重开Apple Music，继续采集真实反馈；本条记录为发布后记账，后续文档CI不改变已核实的Release源码SHA及附件，不另发功能版本。


### 2026-11-18 手动热修：Apple Music 7.0.1/1622

- Vector 日志中的澜音启动记录确认 7.0.1/1622 缺少生产 profile。目录本地化、Compose 状态和旧设置定位也出现成员不匹配。原始日志保留在私有工作区。
- 隔离分支移植上游 [a3e6b3f5](https://github.com/Zennmn/AM-plus-plus/commit/a3e6b3f5cb7131560ccd6ef7b36e651492ad8b7e)，保留其作者与来源，延续澜音原有功能。本次仅移植宿主适配，其他上游更新留给计划维护。1622 的实验缓冲和下一首预加载仍缺本版专用契约。
- 经 [公开发行记录](https://apkpure.net/apple-music-app/com.apple.android.music/versions) 取得 11 月 17 日的 1622 分包。二进制 Manifest 确认完整版本元组。base SHA-256 为 a77aa0d1e2bd8e3087dc3afff95bb6a65f64ef457ccfccb79b2e33d03b35f676。apksigner 验证 v3/v3.1 签名，签名链首证书与已有 Apple 指纹一致。实际 XAPK 的 723 项符号核验零失败。
- 更新与分享入口继续核对系统提供的调用身份。对单签名 Apple Music 识别 Android 验证的签名轮换历史，对错误包名、陌生签名或多签名拒绝。新增 provider 跨进程轮换回归和精确版本门控回归。真机注入仍待验收。

### 2026-11-19 北京时间计划维护

- 基线 main 为 4a2d6ae7412ebbffcde2a0be1f1d58b8580f83f8。热修 [v1.7.9](https://github.com/Laoch832/LyricWave/releases/tag/v1.7.9) 已核对 5 个附件、固定证书、提交和客户端 API，draft=false、prerelease=false。本轮不重复计算 1622 注入热修。
- 从上次完整上游基线 ad7b2475d98fbcba1d6c5e991c3dc290de6a1592 同步至 [1159d90c](https://github.com/Zennmn/AM-plus-plus/commit/1159d90c7fd92d051ec5398b527c09be3eb33ba3)。真实 merge 纳入 14 个上游提交，涉及 [#141 实时歌词来源和偏移](https://github.com/Zennmn/AM-plus-plus/pull/141)、[#145 切歌缓存交付](https://github.com/Zennmn/AM-plus-plus/pull/145)、[#146 1622](https://github.com/Zennmn/AM-plus-plus/pull/146)、粤语 Jyutping、菜单动效及发布记录。上游正式版 v1.6.9。24 个冲突逐项整合。保留澜音镜像优先和 AM-Lyrics 索引缓存、手动/在线/原生 AI 资格、真实 API 记录和经校验的缓存写入。保留上游独立来源缓存、请求头摘要及运行状态。未启用 USB 独占，不注入微信。上游品牌版本值不用于本仓库发行，未向上游写入。
- Apple Music [Google Play](https://play.google.com/store/apps/details?id=com.apple.android.music&gl=us) 公开更新标记 11 月 15 日，不提供 versionCode。已签名分包及 [发行记录](https://apkpure.net/apple-music-app/com.apple.android.music/versions) 确认 7.0.1/1622，镜像登记 11 月 17 日，较昨晚无新确认元组。公开 beta 最后确认 7.0.0-beta/1613（10 月 30 日），本次未取得更新的 beta 证据，Play 测试入口需要登录。1622 实际分包 723 项核验通过，1614 设置变体继续通过静态核验。
- 上游问题检查基线为 11 月 19 日约 09:22 北京时间。已查 [#144 二级页空白](https://github.com/Zennmn/AM-plus-plus/issues/144)（最近更新 UTC 11-18 23:24），讨论提及请求参数但未取得本仓库复现，保留待验证。[#127 Gemini HTTP 400](https://github.com/Zennmn/AM-plus-plus/issues/127) 现有思考格式选择及合并后的请求头有测试，缺实际服务响应，暂不认定新缺陷。[#38 上传歌曲歌词](https://github.com/Zennmn/AM-plus-plus/issues/38) 上游已报恢复并关闭，真机仍待验证。[#134 切歌残留](https://github.com/Zennmn/AM-plus-plus/issues/134) 结合 #145 的首轮可用性检查处理，不能推断所有设备问题已消失。[#142](https://github.com/Zennmn/AM-plus-plus/issues/142) 下游已有精确契约，#147/#148 既有上游 PR 未重复创建。
- UTC 11-17 两页 27 批、11-18 一页 14 批、11-19 一页零批，全部读完。共 114 条去重记录，106 新读。匿名分组主要是 1.7.8/1614 的 17 条 DRM native=-20/component=-42668，1.7.7 的 9 条模块下载控制异常，1.7.9/1622 的 1 条 DRM native=-1 与 2 条第三方插件加载异常。早版本下载控制已有备用路径，暂无本版复现。DRM 未宣称修复，插件异常需对应插件版本和设备证据。凭据使用后删除，私有 Blob 和原始日志权限保持。
- 用户可见功能验收目标：播放页手选来源及切回自动时经过原生结果通道，失败保留歌词，切歌丢弃旧请求，成功时记住偏好。偏移按歌曲和来源分开持久化，基于原时轴反复调整，清理第三方缓存保留偏移和手动正文。实际挂载菜单仍需实体设备。
- 完整合并提交 976c5c73a297d1e9f3d98242fda5b8ae2c8ad999。两项实际缺陷：无歌词后续曲目的缓存准备与宿主请求竞态（#145，实机源证据和本地 availability 策略测试），以及镜像返回 HTTP 200 的无效正文时后备源无法继续（回归模拟先返回 HTML，随后有效 TTML，并维持单次预算）。本轮只计 2/6，其他反馈和上游问题欠独立复现，热修与合并整理不重复计数。
- 已运行核心、宿主和应用单元测试。真实播放控制测试验证后续曲目拒绝迟到结果、记住成功选项和失败降级、偏移按源分开、重复调整用原时间、清缓存保留偏移。AI 活动页含 Fake API 回归。局部失败包括合并编译修正及本地磁盘耗尽导致 Robolectric 临时文件错误，清理可重建旧产物后重跑应用测试成功。架构、10 profile/661 targets、glass、35 项 Python 和 actionlint 通过。Lint、构建、签名及正式发布以最终提交对应 CI 为准。

#### 1.7.10 正式交付核验

- 正式源码 [01ad1cdb](https://github.com/Laoch832/LyricWave/commit/01ad1cdbeaa048b5e7fd04ab5ab7ffdf598b4698)。北京时间 11 月 19 日计划执行。复核 [APKMirror 正式版](https://www.apkmirror.com/apk/apple/apple-music/apple-music-7-0-1-release/) 与 [公开 beta](https://www.apkmirror.com/apk/apple/apple-music/apple-music-7-0-0-beta-release/)，未发现较 1622 或 1613 新的对应渠道版本。
- 本地 core 492、app 360、host-applemusic 509 项通过。最终提交的 [Android CI](https://github.com/Laoch832/LyricWave/actions/runs/44438198905) 与 [网站 CI](https://github.com/Laoch832/LyricWave/actions/runs/44438198984) 成功，完整单测、Lint、两种 APK、固定签名和部署检查通过后启动 [正式发布流程](https://github.com/Laoch832/LyricWave/actions/runs/44439284211)。发布四阶段均成功，目标为同一完整 SHA。
- [v1.7.10](https://github.com/Laoch832/LyricWave/releases/tag/v1.7.10) 版本 142，发布者 Laoch832/173591322，draft=false、prerelease=false，标签与目标提交一致，GitHub 最新正式版指向本次。实际下载 5 个附件，APK 12239851 bytes，SHA256=f129f5d5fb7a0fcfa9c68278fb94bd5831245e7ac7de25f31dc33c19bcbd94f2。APK 签名及构建元数据匹配固定证书 4ec2f441139585083e476b596a503db7e6c459ec1ca1d9bcf59d815b6981da53。真实下载响应保留 .apk 文件名及 APK MIME，客户端 API 返回 1.7.10/142 及相同版本说明和包哈希。
- 两项功能均随签名正式包交付，实际 APK 含换源和偏移运行路径。覆盖安装后的真机歌词菜单、切歌播放、DRM 偶发无声、网易云分享封面仍待验收。无账号或凭据阻塞。此段为发布后记账，源码提交和 Release 附件保持已核验状态。

### 2026-11-21 09:00 北京时间计划维护

- 本仓库基线 [2571f3dc](https://github.com/Laoch832/LyricWave/commit/2571f3dc29ceb5bbfa47ac2617cd74b68b706d4a)，最新正式版为 v1.7.13。检查开放 PR 后将无关的 [#1](https://github.com/Laoch832/LyricWave/pull/1) 留在原分支。本仓库 Issues 关闭。
- 在隔离分支完成真实 merge [35a97659](https://github.com/Laoch832/LyricWave/commit/35a97659)，完整同步上游 [1159d90c…3afa932a](https://github.com/Zennmn/AM-plus-plus/compare/1159d90c7fd92d051ec5398b527c09be3eb33ba3...3afa932aaf27dacb03962d888042d8eb0b91e14d) 的 5 个提交（fcbfb5f9、4df0b295、f68fcc7e、dada1da0、3afa932a），涉及第三方歌词缓存管理、AI 缓存清空、歌名补全及歌曲 ID 回退。上游正式版仍为 v1.6.9。修复两处合并冲突，将新管理入口接入既有导航和 AI 歌词库，沿用自定义镜像、索引缓存和带防过期保护的写入流程。没有回退整项功能，范围内没有 USB 独占或微信注入。
- 上游 Issues 以 UTC 11 月 20 日 06:33 更新的 [#152](https://github.com/Zennmn/AM-plus-plus/issues/152) 为本次最新基线，玻璃反色待澜音设备复现。[#150](https://github.com/Zennmn/AM-plus-plus/issues/150) 报告者升级 1622 后恢复，澜音已有对应 profile。[#142](https://github.com/Zennmn/AM-plus-plus/issues/142) 的 1614 设置变体已在本仓库适配。[#144](https://github.com/Zennmn/AM-plus-plus/issues/144) 二级页空白和 [#127](https://github.com/Zennmn/AM-plus-plus/issues/127) Gemini 400 缺少新的本仓库证据，保留待验证。[#139](https://github.com/Zennmn/AM-plus-plus/issues/139) 作为体验建议记录，[#140](https://github.com/Zennmn/AM-plus-plus/issues/140) USB 独占不在交付范围。既有上游 PR #147、#148 无重复提交。
- Android Apple Music 正式版基线仍为带 Apple 签名的 7.0.1/1622，镜像登记于 11 月 17 日。公开 beta 基线仍为 7.0.0-beta/1613（10 月 30 日），Google Play 测试渠道当前最新版本未核实。参考 [Google Play](https://play.google.com/store/apps/details?id=com.apple.android.music&gl=us)、[正式发行记录](https://apkpure.net/apple-music-app/com.apple.android.music/versions)、[公开 beta](https://www.apkmirror.com/apk/apple/apple-music/apple-music-7-0-0-beta-release/)。
- 私有反馈补查 UTC 11 月 20 日两页 26 批和 11 月 21 日一页零批。主域名在本次环境返回代理 403，已用同一 Vercel 项目的源站完成鉴权及分页。257 条独立记录，237 条新读。调试版 1.7.13-debug/宿主 7.0.1/1622 有 166 条同组 DRM 错误（native=-20、component=-42668、state=1）；正式版 1.7.13 有 10 条资料库 Compose 的 NoSuchMethodException。旧版本下载控制异常未在本版复现。数量按记录计，凭据和原始反馈未入库。
- 两项用户功能的验收范围：①歌词管理内搜索、按来源筛选、排序和清理第三方缓存，支持单来源、单曲和全部清理，显示数量与大小。以自动化测试验证删除 AMLL 后保留同曲 Lunabeat、偏移及手动歌词。②AI 设置内显示占用并可确认清空翻译和音译缓存，统一歌词库随即刷新，在途旧任务无法回填，已导入歌词和调用记录保留。Core 测试覆盖多缓存实例与旧写入；App 测试覆盖设置入口及歌词管理。
- 确认的独立缺陷为 3 项。①按下清空时另一缓存实例持有的旧翻译或音译任务仍能写回；跨实例共用失效代次，回归测试覆盖旧写入和跨实例刷新。②7.0.1/1622 资料库 Compose 的 LiveData 别名 I 被兼容合同拒绝；核实签名宿主样本的成员，加回归验证精确版本合同。③更换来源或模型后发现旧 AI 缓存并删除，但歌词管理收到的 revision 不变；成功删除后递增 revision，分别以来源和模型变更测试。其余反馈及上游线索缺少可验证的复现，真机 DRM、分享封面和设置显示待验收。

#### 1.7.14 正式交付核验

- 正式源码为 [11fdc76df2ddea7d917db8477b36f7aab536cc5a](https://github.com/Laoch832/LyricWave/commit/11fdc76df2ddea7d917db8477b36f7aab536cc5a)。推送前核对远端祖先关系、未使用的版本号以及个人账号 Laoch832/173591322，普通快进写入 main。版本 1.7.14/146 的两项缓存功能与 3 项独立缺陷修复随包交付。其余线索欠可验证复现，未计入六项目标。
- 本地 core JVM 494 项、app 349 项、Apple Music 宿主 512 项、网易云宿主 8 项，全部通过。架构、10 个精确 profile/661 个成员、glass 参考和 35 项 Python 检查均通过。上述完整 SHA 的 [Android CI](https://github.com/Laoch832/LyricWave/actions/runs/44853171879)、[网站 CI](https://github.com/Laoch832/LyricWave/actions/runs/44853171910) 及 Vercel 检查通过。Android CI 完成全量测试、Lint、Debug/Release 构建与固定签名。随后由同一账号启动 [正式发布流程](https://github.com/Laoch832/LyricWave/actions/runs/44854141365)，相同 SHA 的四个作业全部通过。
- [GitHub Release v1.7.14](https://github.com/Laoch832/LyricWave/releases/tag/v1.7.14) 为 GitHub 最新正式版，发布者 Laoch832/173591322，draft=false、prerelease=false，标签和目标提交均为上述 SHA。实际下载 APK、SHA256SUMS.txt、SIGNATURE.txt、build-metadata.json、client-update.json，文件长度、源码、版本和摘要互相吻合。APK 12293099 bytes，SHA-256 为 `ae06691c6dc42cf7188b8db09cc63984fe2264caa01db37845b7d83503d65b17`。apksigner 核验 APK v2 签名和固定证书 `4ec2f441139585083e476b596a503db7e6c459ec1ca1d9bcf59d815b6981da53`，aapt2 核对包名、版本和桌面入口。签名 APK 内含第三方缓存页、AI 设置和统一缓存库。
- 同项目 [客户端更新源站](https://originlw.canz-monkey.cn/api/v1/client-update) 返回正式通道 1.7.14/146，源码、说明和 APK 与 Release 对应。实测下载返回 APK MIME 和 .apk 文件名。主域名受本次环境代理限制。未连接 Android 设备，实体设备上的偶发 DRM 无声、资料库显示、分享封面和设置显示留待验收。本段为发布后记账。

### 2026-11-24 09:00 北京时间计划维护

- 从澜音 main 的 a8d5cbb5 建立隔离分支。真实 merge [2033e0e9](https://github.com/Laoch832/LyricWave/commit/2033e0e9) 完整保留 [上游 3afa932a…8bdf6636](https://github.com/Zennmn/AM-plus-plus/compare/3afa932aaf27dacb03962d888042d8eb0b91e14d...8bdf663647dffbbd53c927e2ee9502e4d401028f) 的 10 个提交，包括 [#156](https://github.com/Zennmn/AM-plus-plus/pull/156) 和 [#159](https://github.com/Zennmn/AM-plus-plus/pull/159)。上游正式版 v1.7.1。版本号冲突保留澜音编号；无功能回退，无 USB 独占或微信注入变更。核对了澜音的 #1 草稿和已开的上游 #154，未动这些分支或向上游写入。
- [Google Play](https://play.google.com/store/apps/details?gl=us&id=com.apple.android.music) 公开更新时间为 11 月 19 日，页面未提供构建号。[发行记录](https://apkpure.net/apple-music-app/com.apple.android.music/versions) 显示 7.0.2/1624（11 月 20 日）和 7.0.3/1626（11 月 21 日）继 7.0.1/1622 发布。两实际分包版本元组吻合，base APK 的原 Apple v3/v3.1 签名和轮换指纹吻合。两个 profile 均对实际分包执行 723 项符号检查且零失败。base SHA-256 分别为 `c53c914f4d5ac91dda8b7faa6d65ebcd60b76c8774d0425ab91d856259dc42b5` 和 `d56b8cfbda542474e77bdc3d7f7a037714e143a27107123fda824ab352541518`。公开 [beta](https://www.apkmirror.com/apk/apple/apple-music/apple-music-7-0-0-beta-release/) 仍确认 7.0.0-beta/1613，[Play 测试入口](https://play.google.com/apps/testing/com.apple.android.music) 需登录，当前封闭测试版未核实。
- 增量 Issues 检查到 UTC 11 月 23 日 05:46 更新的 [#160](https://github.com/Zennmn/AM-plus-plus/issues/160)，横屏原生静态歌词字体依赖设备复现。[#157](https://github.com/Zennmn/AM-plus-plus/issues/157) 提供自定义逐字 TTML 及分行截图，当前缺真实 Apple Music 渲染证据，待验收。[#152](https://github.com/Zennmn/AM-plus-plus/issues/152) 上游以玻璃对比度改动处理。[#155](https://github.com/Zennmn/AM-plus-plus/issues/155) 和 [#158](https://github.com/Zennmn/AM-plus-plus/issues/158) 分别对应两版宿主适配。[#143](https://github.com/Zennmn/AM-plus-plus/issues/143) 关闭时给出独立插件建议，没有本模块缺陷证据。
- 私有反馈经同一 Vercel 项目源站鉴权，补查 UTC 11 月 21 至 24 日（24 日截至本次查询），每天一页，零批次、零新增唯一记录。仍保留此前 DRM 异常线索。本次没有设备复现，未调整 DRM 请求、缓存或播放控制。
- 两项交付验收：①精确识别 1624、1626，按各自 profile 供设置、歌词、布局等功能解析，对不支持的契约保持降级。两实际分包通过签名和全部符号检查，真机注入、播放与澜音独有的 1624/1626 前向缓冲和预加载能力仍未验证。②启用液态玻璃后，底栏、搜索和迷你播放器使用当前背景对比度选择前景色，关闭开关或退出会话恢复原颜色。覆盖设置存取和渲染接线，背景可读性和动画表现待真机验收。
- 确认的两个小缺陷：①有效拉丁音译误标为英文时整首丢弃，复用 [7edf5e9f](https://github.com/Laoch832/LyricWave/commit/7edf5e9ff86243604b5db1cad64e1f94328aa0e8) 并把混合语种/时轴回归接到既有测试。②第一次网易云分享报 N7 后，稍晚成功的封面请求结果被丢弃，重试一直无封面。发送快照保持不变，重试使用已补齐的同曲封面，并保留当前诊断和手填歌名。其余线索缺少复现，玻璃与宿主的同一功能适配不重复计入 6 个小缺陷。
- 集成后修正上游 [f1692b2d](https://github.com/Zennmn/AM-plus-plus/commit/f1692b2d0cd0789d219bdf71cd7d7d704dba2788) 的 Robolectric 直连 Maven 仓库覆盖项。[首轮 Android CI](https://github.com/Laoch832/LyricWave/actions/runs/45303310954) 在下载测试 Android SDK 时发生 I/O 错误，导致宿主 6 个测试类未能运行。恢复本仓库已验证的 Robolectric 默认解析路径，保留完整测试覆盖及其余上游改动，需同一新 SHA 重跑通过后发布。此项为构建兼容性修正。

#### 1.7.15 正式交付核验

- 正式源码 [1bd1b763e8890b76e0f45d06f622cef7175fd3eb](https://github.com/Laoch832/LyricWave/commit/1bd1b763e8890b76e0f45d06f622cef7175fd3eb)。以 Laoch832/173591322 普通快进推送 main，版本 1.7.15/147。两项功能和两个用户缺陷修复随包交付。
- 本地核心 495 项、应用 350 项、Apple Music 宿主 512 项、网易云宿主 8 项和 glass 49 项通过；移除 Robolectric 覆盖后重跑 Apple Music 宿主测试亦成功。架构、12 个精确 profile/799 个成员、glass 参考、35 项 Python 检查通过。同一发布 SHA 的 [Android CI](https://github.com/Laoch832/LyricWave/actions/runs/45303950800)、[网站 CI](https://github.com/Laoch832/LyricWave/actions/runs/45303950724) 和 Vercel 检查通过，含全量单测、Lint、两种 APK 构建及固定签名。随后启动的 [发布流程](https://github.com/Laoch832/LyricWave/actions/runs/45305028089) 对该 SHA 四个作业全部成功。
- [Release v1.7.15](https://github.com/Laoch832/LyricWave/releases/tag/v1.7.15) 为最新正式版，发布者 Laoch832/173591322，draft=false、prerelease=false，标签和目标提交均与上述 SHA 一致。下载签名 APK、SHA256SUMS.txt、SIGNATURE.txt、build-metadata.json、client-update.json 核对内容。APK 12362881 bytes，SHA-256 为 `ceb67a0f09b2a8d94a55afc71866508b6f1fa9d6346dfc723f7b62611770666e`，v2 签名有效，证书指纹为固定值 `4ec2f441139585083e476b596a503db7e6c459ec1ca1d9bcf59d815b6981da53`。APK 内检查 1624、1626 精确 profile 已被索引，玻璃对比度和迷你播放器着色代码已打包。
- [客户端更新源站](https://originlw.canz-monkey.cn/api/v1/client-update) 的 1.7.15/147、变更说明、附件与 Release 一致，下载返回实际 APK 文件名和 MIME。公共主域名在此环境被代理拦截。未连接 Android 真机，待验收包括实际注入、歌词换行、横屏字体、DRM 无声、玻璃显示和朋友圈卡片。本段为发布后记账。

### 2026-11-26 09:00 北京时间计划维护

- 澜音基线为 6363e27e，最新正式版 v1.7.15。从该基线开隔离分支，完整上游 [8bdf663647dffbbd53c927e2ee9502e4d401028f](https://github.com/Zennmn/AM-plus-plus/commit/8bdf663647dffbbd53c927e2ee9502e4d401028f) 已是澜音祖先，合并检查返回已是最新。无新增提交、冲突或回退，上游正式版仍 v1.7.1。见 [澜音 CI](https://github.com/Laoch832/LyricWave/actions/runs/45305426780)、[澜音草稿 #1](https://github.com/Laoch832/LyricWave/pull/1) 和 [上游既有 #154](https://github.com/Zennmn/AM-plus-plus/pull/154)，均未覆盖或重复提交。
- Issues 按上一轮 UTC 11 月 23 日 05:46 基线增量查询，除基线上的 [#160](https://github.com/Zennmn/AM-plus-plus/issues/160) 外没有更新记录。复查其横屏字体截图与讨论，暂无复现设备或新增证据。[#157](https://github.com/Zennmn/AM-plus-plus/issues/157) 的逐字歌词换行也继续待真机复现。上游无写入。
- [Android Apple Music 发行记录](https://apkpure.net/apple-music-app/com.apple.android.music/versions) 仍确认 7.0.3/1626，镜像登记 11 月 21 日，同上轮；对应 profile 已包含在澜音 1.7.15 并通过实际分包静态检查。[公开 beta](https://www.apkmirror.com/apk/apple/apple-music/apple-music-7-0-0-beta-release/) 上次确认版本为 7.0.0-beta/1613，[Google Play 测试](https://play.google.com/apps/testing/com.apple.android.music) 跳到登录，高于该基线的封闭测试版本未核实。
- 用相同 Vercel 项目源站补查 UTC 11 月 24 至 26 日，三天各一页，零批次、零新增唯一记录。未上传原始记录或变更私有存储。DRM 偶发无声保持上轮状态，等待真机证据。
- 两项功能及验收：①按精确链接保留最多 12 份分享草稿，每份独立保留 24 小时，兼容旧单份存档。测试覆盖相邻歌曲不覆盖、恢复、清除、有效期与上限、损坏保护以及还原后须经显式发送。②通知打开本模块独立安装页，按原资产 ID 恢复下载，只有用户确认并重新验包后才交给系统。覆盖完成通知入口、进程恢复、未知来源设置和篡改包拒绝，系统实际通知和安装待真机确认。
- 两项小缺陷：①备用下载页安装前再次校验时只对身份、版本和证书，未复核下载元数据 SHA-256；复用统一校验器并以变更文件复现。②分享文字里无效链接在有效 Apple Music 链接前面时整条消息被拒绝，回归验证跳过损坏候选。检查了更新、分享、上游反馈及宿主线索，其他项缺少独立可验证复现。本轮未启用 USB 独占或微信注入。

#### 1.7.16 正式交付核验

- 正式源码 [5d82a2b23c249d54ca7af83698bdffdfb55504fd](https://github.com/Laoch832/LyricWave/commit/5d82a2b23c249d54ca7af83698bdffdfb55504fd)，版本 1.7.16/148，以 Laoch832/173591322 快进推送 main。两项功能和两项用户缺陷修复随包交付。
- 最终源码的本地核心 496 项和应用分享、更新 32 项定向测试通过，架构、12 个精确 profile/799 个成员、glass 参考和 35 个 Python 检查通过。相同 SHA 的 [Android CI](https://github.com/Laoch832/LyricWave/actions/runs/45735844229) 通过全量单测、Lint、两种 APK 构建和固定签名，[网站 CI](https://github.com/Laoch832/LyricWave/actions/runs/45736012020) 及 Vercel 检查通过。[发布流程](https://github.com/Laoch832/LyricWave/actions/runs/45736544235) 首次因 Maven 获取 Robolectric Android 测试包 I/O 错误停止；同 SHA 完整重试后二次四个作业全部通过，签名和发布均使用第二次的产物。
- [Release v1.7.16](https://github.com/Laoch832/LyricWave/releases/tag/v1.7.16) 为最新正式版，作者 Laoch832/173591322，draft=false、prerelease=false，标签及目标提交均与上述 SHA 一致。下载签名 APK、SHA256SUMS.txt、SIGNATURE.txt、build-metadata.json、client-update.json 核验一致。APK 12362881 bytes，SHA-256 为 `dd1b9e0de4c50cbd27b8aa7237b02e160ea38e1526d59e91cd6635bd8e28a1b8`，APK v2 签名有效，证书为固定指纹 `4ec2f441139585083e476b596a503db7e6c459ec1ca1d9bcf59d815b6981da53`。实际 APK 包含独立安装页及草稿存储。
- [客户端更新源站](https://originlw.canz-monkey.cn/api/v1/client-update) 与 Release 的版本、变更说明、资产和哈希一致。没有可用 Android 真机，仍需验证系统通知进入安装页、实体安装确认及朋友圈最终卡片。既有 DRM、逐字歌词分行、横屏字体仍待复现。本段为发布后记账。

### 2026-11-28 09:00 北京时间计划维护

- 澜音基线 0641d234，最新正式版 v1.7.16。隔离分支以真实 merge [5382ba7f](https://github.com/Laoch832/LyricWave/commit/5382ba7f) 完整纳入 [8bdf6636…2d2f1679](https://github.com/Zennmn/AM-plus-plus/compare/8bdf663647dffbbd53c927e2ee9502e4d401028f...2d2f16796d60492df87205a02ad92aea2df08f49) 的五个提交，包含扫光衔接、原生合唱行入场及 TTML 指南。没有冲突、回退、USB 独占或微信注入。上游正式版仍 v1.7.1；检查了已通过的澜音 main CI、既有草稿 #1 和上游 #154，未修改或重复创建 PR。
- 从上一轮记录的 UTC 11 月 23 日 05:46 基线增量查询上游 open/closed Issues，仅见基线中的 [#160](https://github.com/Zennmn/AM-plus-plus/issues/160)，仍无设备复现。[#157](https://github.com/Zennmn/AM-plus-plus/issues/157) 报告自定义歌词每词分行，未取得播放器现场证据，不能用本次扫光交接修复替代该问题的验收。
- [Android Apple Music 发行记录](https://apkpure.net/apple-music-app/com.apple.android.music/versions) 正式版仍为 7.0.3/1626（11 月 21 日），同上轮。公开 beta 已确认基线还是 7.0.0-beta/1613，[Google Play 测试入口](https://play.google.com/apps/testing/com.apple.android.music) 需登录，当前封闭 beta 未核实。对原 Apple 签名且 base SHA-256 与 11 月 24 日样本一致的 1624、1626 分包重跑新契约，两版各 728 项通过。相邻合唱行和换行扫光仍需实体设备观察。
- 通过同 Vercel 项目的反馈源站补查 UTC 11 月 26–28 日，逐日验证各一页，截至查询共零批次、零新增唯一记录。原始记录和凭据未入库。DRM 偶发无声仍缺新的真机证据。
- 两项功能验收：①启用续传时可从内嵌面板或后台通知暂停，等待分段写入结束后显示暂停，重开恢复同一资产与来源；继续时只复用重新验证通过的分段。覆盖进程恢复、续传缺失分段和整包校验。②分享页可显式打开当前歌曲封面预览；只读取已校验的 Apple 图片地址，关闭时取消任务，失败后保留原生分享入口。覆盖实际按钮、预览渲染和不启动分享。
- 四项小缺陷：① [4859d32c](https://github.com/Zennmn/AM-plus-plus/commit/4859d32cae40dcdfb519284685669ab39284299b) 同一逐字歌词行换行动画刷新会重置渐变，需延续原位置。② [cebcf41e](https://github.com/Zennmn/AM-plus-plus/commit/cebcf41e277e5a5fad3ca3e933e0b355daf8c333) 两个声部起点太近时原生入场漏掉次行，增加精确契约并跑宿主测试。③前台下载被系统超时终止后控制状态可能停在检查或下载，测试确认返回可重试失败并清除旧控制票据。④不支持 Range 的源退化到单流并失败时原先会提前删除已校验分段，测试确认换回 Range 源仅下载缺失分段。其余候选缺可验证复现，保留待确认。前两项真机仍待验收。

#### 1.7.17 正式交付核验

- 正式源码 [1de28e166c26daf3b8d3131e4ad3fa3af30e678c](https://github.com/Laoch832/LyricWave/commit/1de28e166c26daf3b8d3131e4ad3fa3af30e678c)，版本 1.7.17/149，以 Laoch832/173591322 快进推送 main。暂停续传和分享封面预览随包交付，四个缺陷按上述证据记录。
- 最终源码的本地核心 498、应用定向 21、Apple Music 宿主 512 项测试通过。架构、12 个精确 profile/799 个目标、glass 参考和 35 项 Python 检查通过。相同 SHA 的 [Android CI](https://github.com/Laoch832/LyricWave/actions/runs/46093324250) 通过完整单测、Lint、Debug/Release APK 构建和固定签名，[网站 CI](https://github.com/Laoch832/LyricWave/actions/runs/46093324269) 和 Vercel 同样通过。[发布流程](https://github.com/Laoch832/LyricWave/actions/runs/46093945079) 首次因下载 Robolectric SDK I/O 错误终止；同 SHA 完整重试后四个作业成功，签名和发布使用同次构建。
- [Release v1.7.17](https://github.com/Laoch832/LyricWave/releases/tag/v1.7.17) 为最新正式版，作者 Laoch832/173591322，draft=false、prerelease=false，标签及目标提交为上述 SHA。全部五个附件下载通过，APK 12379265 bytes，SHA-256 为 `4baaf2c2df6ad6f1409b8afc47dcbade3de72540ba3265d02f05cf8cc763178f`，APK v2 签名有效，证书为固定指纹 `4ec2f441139585083e476b596a503db7e6c459ec1ca1d9bcf59d815b6981da53`。包内确认封面预览代码和新版宿主 profile，更新源站返回同一资产、版本和哈希。
- 真机仍需验收通知操作、网易云和朋友圈最终卡片、横屏与逐字歌词动画以及 DRM 偶发无声。此段为发布后记账。

### 2026-12-01 09:00 北京时间计划维护

- 从澜音 main 的 `af111a6a` 建立隔离分支。同步前后均为 [上游 2d2f1679](https://github.com/Zennmn/AM-plus-plus/commit/2d2f16796d60492df87205a02ad92aea2df08f49)，完整历史已包含，合并检查无新增提交、冲突或回退。[上游正式版 v1.7.1](https://github.com/Zennmn/AM-plus-plus/releases/tag/v1.7.1)。上游 [#163](https://github.com/Zennmn/AM-plus-plus/pull/163) 待验证且尚未合并。澜音草稿 #1 和上游 #154 未改动。
- 从上次 UTC 11 月 23 日 05:46 的 Issues 基线继续核对。[#162](https://github.com/Zennmn/AM-plus-plus/issues/162) 的平板横屏、[#160](https://github.com/Zennmn/AM-plus-plus/issues/160) 的静态歌词字号和 [#157](https://github.com/Zennmn/AM-plus-plus/issues/157) 已补 TTML 资料的逐字分行均待真机。[#89](https://github.com/Zennmn/AM-plus-plus/issues/89) 关闭讨论指向宿主 1609 修复，本仓库通知路径仍缺现场复现。
- [Android Apple Music 发行记录](https://apkpure.net/apple-music-app/com.apple.android.music/versions) 仍确认 7.0.3/1626（11 月 21 日），与上次一致。[公开 beta](https://www.apkmirror.com/apk/apple/apple-music/apple-music-7-0-0-beta-release/) 上次确认 7.0.0-beta/1613，[Google Play 测试入口](https://play.google.com/apps/testing/com.apple.android.music) 需要登录，封闭 beta 最新版未核实。使用与 11 月 24 日已验签 base SHA-256 一致的 1624 和 1626 样本，修正后的 profile 每版通过 730 项检查。
- 私有反馈经同项目源站完成鉴权。UTC 11 月 28 日三页 56 批、29 日两页 33 批、30 日三页 46 批、12 月 1 日截至查询一页两批。跨页去重后 920 条。1.7.17/1626 有 63 条资料库绑定 NoSuchMethodException、49 条 DexKit UnsatisfiedLinkError、47 条播放 state=2 IOException、3 条 state=1 DRM 会话异常及一条匹配队列 ConcurrentModificationException。1.7.15/1626 另有 13 条 native=-25、component=-42671、state=1。DexKit、播放和 DRM 需要设备及进一步诊断。公开主域在执行环境返回代理 403。
- 两项功能验收：①下载面板或通知暂停后的通知可继续同版本同来源下载，进程重建后仍能恢复请求，分段、整包和证书校验照常，过期票据失效。②分享预览加载完成后可通过系统文件选择器保存 PNG，取消或失败后仍可继续分享，不自动发送。
- 确认四项独立缺陷：① 1624/1626 刷新别名原指向带参数的静态方法，改为实际打脏标记并调度重绑定的无参实例方法，由两版 APK 契约校验。② 排序、领取和完成可能并发读写同一 ISRC 匹配队列，串行化队列状态并验证并发领取不重复。③ 旧下载通知的 PendingIntent 会被新传输复用，按活动票据区分并验证过期动作隔离。④ 打开另一版本下载面板时可能被先前的暂停或完成状态阻挡，按资产 ID 判定是否保留状态，并覆盖同资产和不同资产。检查了用户反馈、更新和分享流程及上游线索，其余项缺少独立复现证据。
- 针对此前两轮 Android CI 的 Robolectric 测试 SDK 下载 I/O 失败，预取固定版本并核对 Maven Central SHA-256 后供测试离线使用。构建可靠性变更未计入用户缺陷数量。
- 首轮封面测试确认 PNG 写入后，Robolectric 的普通 Activity 队列仍留有已经从结果队列读取的系统选择器。测试分别核对两个队列，随后确认未启动任何分享 Activity。发布等待这一更正提交的完整检查。
- [首轮 Android CI](https://github.com/Laoch832/LyricWave/actions/runs/46554355064) 在测试 SDK 预取收到 Maven Central HTTP 429。加入 Maven Central 镜像和备用地址，所有来源继续核对同一组固定 SHA-256。
- [第二轮 Android CI](https://github.com/Laoch832/LyricWave/actions/runs/46554753967) 成功预取 SDK，完整应用测试发现旧 HLE 结构断言仍检查被替换的无锁列表名。结构测试改为验证新队列的容量限制、动态优先级、分配和归还调用，保留宿主并发行为测试。

#### 1.7.18 正式交付核验

- 正式源码 [79a17e7103abf7a305e9e33b414ab2cffc57be8f](https://github.com/Laoch832/LyricWave/commit/79a17e7103abf7a305e9e33b414ab2cffc57be8f)，版本 1.7.18/150，以 Laoch832/173591322 快进推送 main。通知续传、封面保存两项完整流程及四个确认的用户缺陷随包交付。
- 本地核心 498、应用 360、Apple Music 宿主 513 项单测通过。架构检查、12 个精确配置/799 个目标、每版实际宿主 APK 730 项、35 项发布前 Python 检查和工作流语法通过。精确发布 SHA 的 [Android CI](https://github.com/Laoch832/LyricWave/actions/runs/46555529048)、[网站 CI](https://github.com/Laoch832/LyricWave/actions/runs/46555544062) 和 Vercel 成功，含全量测试、Lint、Debug/Release APK 构建及固定签名。
- 同一 SHA 的 [发布工作流](https://github.com/Laoch832/LyricWave/actions/runs/46556487517) 完成全部构建和固定签名。发布作业验证下载的签名归档 SHA-256 为 `2061fd24fb167ffad16af7a6a3d3b690a20f7ad850732cae461691d85f4c5e53`，随后成功创建草稿并上传全部五个附件。立刻查询时 GitHub 尚未返回新草稿，作业以 StopIteration 结束。草稿可见后，用同一已核验个人账号下载全部附件，确认 GitHub 记录的五个 SHA-256、APK 固定签名和构建元数据，再对原草稿执行公开发布。发布后重新下载的附件与草稿逐字节一致。执行环境无法直接下载 Actions 归档，构建来源依据同次签名及发布作业的归档摘要核验、构建元数据和实包签名。发布脚本增加有界等待和草稿状态、作者、目标提交核验，保留既有版本拒绝覆盖策略。36 项 Python 检查和工作流语法通过。
- [Release v1.7.18](https://github.com/Laoch832/LyricWave/releases/tag/v1.7.18) 为最新正式版，作者 Laoch832/173591322，`draft=false`、`prerelease=false`，标签和目标提交为上述 SHA。APK 12379265 bytes，SHA-256 为 `14f4d41fa620112f7efde947fba6a92c1eb0c38cca0bb2e4e81956b251263ed4`，v2/v3 签名有效，证书 SHA-256 为固定值 `4ec2f441139585083e476b596a503db7e6c459ec1ca1d9bcf59d815b6981da53`。应用 ID、版本、证书、更新清单和 .apk 下载标头均吻合，[客户端更新源站](https://originlw.canz-monkey.cn/api/v1/client-update) 返回同一资产及哈希。
- 未连接真机。实际通知操作、系统文件选择器、Apple Music 资料库画面、DexKit、DRM 偶发无声、网易云及朋友圈最终卡片继续待验收。

### 2026-12-03 09:00 北京时间计划维护

- 从澜音 `42dc4e9a` 建立隔离集成分支。完整纳入上游 [2d2f1679…e5ed1a70](https://github.com/Zennmn/AM-plus-plus/compare/2d2f16796d60492df87205a02ad92aea2df08f49...e5ed1a7057bf568fbe320fdb675fa1706a162788) 的 31 个提交。主要为 [#163](https://github.com/Zennmn/AM-plus-plus/pull/163) LyricKt、播放器时钟、官方及自定义歌词交付、TTML 注解、排版和换行。上游正式版仍 [v1.7.1](https://github.com/Zennmn/AM-plus-plus/releases/tag/v1.7.1)，另有 [lyrics.1](https://github.com/Zennmn/AM-plus-plus/releases/tag/v1.7.1-lyrics.1) 与 [lyrics.2](https://github.com/Zennmn/AM-plus-plus/releases/tag/v1.7.1-lyrics.2) 两个预发布。上游 #165/#166 未合并，澜音 #1 仍为既有草稿。
- 解决 12 处路径冲突，保留澜音的 HDR、灵动岛、TTML 选词与 AI 缓存、更新、分享、原生歌词 profile 以及 lib 依赖边界。上游在正式宿主默认启用 LyricKt 并删除原生效果契约，澜音改为显式开启并保留原生路径，组件或文档入口初始化失败时撤销注册后走原生。上游 Gradle 直取 SDK 的方式替换为澜音既有的固定 SHA-256 镜像缓存，保留新模块测试并加入独立 Lint。
- 增量核对 UTC 12 月 1 日起的 Issues。[#164](https://github.com/Zennmn/AM-plus-plus/issues/164) 报告小米商店同号 1626 的设置入口不可用，上游建议使用 Google Play。已读附带日志，缺小米实际签名样本和真机，本仓库适用性未证实。[#162](https://github.com/Zennmn/AM-plus-plus/issues/162) 作者确认 DPI 建议收到，尚未明确横屏复测结果。[#157](https://github.com/Zennmn/AM-plus-plus/issues/157) 与 [上游保留 TTML 显式换行](https://github.com/Zennmn/AM-plus-plus/commit/a45e1baf) 涉及不同输入条件，原报告暂留待真机。#160 的横屏字体仍待验收。
- [公开发行记录](https://apkpure.net/apple-music-app/com.apple.android.music/versions) 仍确认 7.0.3/1626（11 月 21 日），与上次一致，对应精确 profile 已登记。公开 beta 基线 7.0.0-beta/1613（10 月 30 日），[Google Play 测试渠道](https://play.google.com/apps/testing/com.apple.android.music) 当前最新私测未核实。
- 私有反馈通过同 Vercel 项目源站鉴权补查。UTC 12 月 1 日 3 页 44 批、12 月 2 日 3 页 48 批、12 月 3 日截至查询 1 页 1 批。共 306 条去重，293 条首次读到。1.7.18/1626 中 19 条 DexKit UnsatisfiedLinkError（歌词 18、模块 1），DRM 有 10 条 native=-20、component=-42668、state=1 和 8 条 native=-1、state=1，均缺设备复现。旧 1.7.17/1626 的资料库 NoSuchMethodException 仍有上报，1.7.18 本次无同组。原始反馈和凭据未入库。
- 两项功能验收。①设置页开启 LyricKt，重开 7.0 正式宿主后显示原始或自定义 TTML，切歌隔离旧文档，关闭开关或预检失败后恢复原生。核对独立组件单测及四份实际宿主静态契约，真机流程待验收。②从封面直接打开系统分享，向接收端提供 PNG 和临时只读 URI。取消后可继续预览、保存或分享歌曲链接。
- 两项已确认缺陷。①反馈堆栈定位旧底栏点击到脱离的 Fragment。验证旧视图的可用性，宿主短暂拒绝切页时保留会话并刷新真实菜单状态。②保存封面时关闭文件选择器会丢失原预览，修复后保留原预览并可重试。其余 DRM、DexKit、横屏与商店变体缺少可验证复现。
- Apple 签名分包 1614/1622/1624/1626 分别通过 869/862/764/764 项静态契约检查，保留原生回退角色一起检查。旧同号 1614 APK 相对该 profile 有 249 项不匹配，另一个实际签名分包通过；同一版本号和签名不足以验证分包内容一致。小米渠道等同号变体继续待样本，组件初始化以契约为准。
- 网站工具链另确认并修补两项依赖缺陷。将 `cross-spawn` 固定到 7.1.2，将既有作用域覆盖的 `minimatch` 升到 11.0.10，分别处理 Windows 启动批处理的参数问题及匹配器的转义和复杂度问题。独立列为两项网站维护修复，Android 真机缺陷仍为上述两项。私有 Dependabot 告警详情 API 返回 403，无法将它与本次公开审计逐项对应。[cross-spawn](https://github.com/advisories/GHSA-ghv9-86vm-4v8m) · [minimatch 转义](https://github.com/advisories/GHSA-c859-jr93-m5j4) · [minimatch 编译时间](https://github.com/advisories/GHSA-cf2h-pxjq-68xw)
- 隔离构建发现两项 LyricKt Lint 错误。保留 RecyclerView 原生布局调用和追踪，将父类调用放回实际回调。平衡换行使用 Android SDK 对应的 LineBreaker 常量。没有降低 Lint 级别。

### 2026-12-05 09:00 北京时间计划维护

- 延续 12 月 3 日未发布的集成分支 `ee729255`，当时澜音 main 仍为 `42dc4e9a`，最新正式版为 v1.7.18。本轮在隔离分支合入 [上游 e5ed1a70…ae54cd52](https://github.com/Zennmn/AM-plus-plus/compare/e5ed1a7057bf568fbe320fdb675fa1706a162788...ae54cd52183582ae64a01fae172c74ae3be2687b) 的四个提交，连同前轮保留全部 35 个上游提交。上游正式版仍 v1.7.1，最新预发布仍 v1.7.1-lyrics.2。仍未合并的 #154/#165/#166/#168 和澜音草稿 #1 保持原状。
- 增量检查 UTC 12 月 3 日起的上游 issue 和 PR 讨论。[#167](https://github.com/Zennmn/AM-plus-plus/issues/167) 报告 Apple Music 更新，维护者表示还在考虑玻璃组件，讨论未给出宿主版本号或样本。[#168](https://github.com/Zennmn/AM-plus-plus/pull/168) 的玻璃重做仍是未合并 PR；#157、#160、#162、#164 仍待实际重现或渠道样本。未在上游写入。
- [公开发行记录](https://apkpure.net/apple-music-app/com.apple.android.music/versions) 可确认的正式版仍为 7.0.3/1626（11 月 21 日，已有 profile）。[Play 测试入口](https://play.google.com/apps/testing/com.apple.android.music) 重定向登录，公开 beta 基线仍是 7.0.0-beta/1613（10 月 30 日）。#167 所指版本、构建号及渠道未核实，无可验证 APK 供新适配。
- 私有反馈同项目源站鉴权成功。UTC 12 月 3、4、5 日各一页，分别 13、6、0 批，共去重 54 条，新增 50 条。1.7.18/1626 有两条播放页元数据回调访问已销毁视图的 InvocationTargetException / IllegalStateException，以及一条 native=-1、state=1 的 DRM 许可证异常。1.7.16/1626 继续出现 8 条 NoSuchMethodException 和 4 条 DexKit UnsatisfiedLinkError。仅保存匿名汇总。
- 交付继续采用前轮两项尚未发布的功能。LyricKt 开关连接精确配置、生命周期和原生回退，验收为官方歌词、自定义 TTML、切歌及关闭恢复。系统封面分享验收为 PNG、临时只读 URI、取消后继续预览。Android 真机上的实际挂载、系统接收和网易云面板需验证。
- 本轮五项可复现缺陷。①自动查词期间有官方歌词却空白，保留官方显示及待定来源的 AI/缓存暂停。②查询命中、失败或取消后缺少唤醒，用补全会话及结果桥测试核对完成通知。③过宽音译溢出和双声部换行对齐错误，复用合并提交中的布局回归测试。④自然换句且目标离屏时瞬移，复用视图回归测试验证连续动画。⑤已销毁播放页的元数据回调仍在排队，核对新回调、只对明确的视图生命周期异常淘汰旧回调。保留前轮底栏竞态、取消保存封面及网站工具链修补；其余新反馈缺少足够证据。
- 上游自动查词改动与澜音的手动歌词优先级、原生回退和 AI 来源状态冲突，合并时保留手动配置，仅在 LyricKt 直供确实需要等待时延迟发布，并使官方歌词在自动查词期间可见。原生歌词、缓存格式和分享中继保持兼容。
- [隔离 CI](https://github.com/Laoch832/LyricWave/actions/runs/47461477418) 在独立插件样例编译前无法解析 Kotlin serialization 2.4.10。核对 Maven Central 与镜像中的官方 POM 后仅对序列化相关坐标加入该镜像，保留依赖版本，随后重跑测试。Google Play 公开页显示 11 月 20 日更新但不显示构建号，[小米商店](https://app.mi.com/details?id=com.apple.android.music) 显示 7.0.3、11 月 27 日更新但不显示构建号。
- [首轮 main 网站 CI](https://github.com/Laoch832/LyricWave/actions/runs/47462940836) 发现上游文档整合遗漏两处现有锚点，影响中英文导航。已恢复玻璃场景和原生字体说明锚点，并纠正 LyricKt 启用方式及原生优化默认值。主域反馈接口也完成鉴权复查，仍为三页、19 批、54 条去重记录。

#### 1.7.19 正式交付核验

- [正式源码 5eaab52f6f4fe92ee6aa7d54b74a6986f6a2a934](https://github.com/Laoch832/LyricWave/commit/5eaab52f6f4fe92ee6aa7d54b74a6986f6a2a934) 以 Laoch832/173591322 快进推送 main，版本 1.7.19/151，首次发布 LyricKt 歌词组件和封面系统分享。五项本轮缺陷及前轮积累的底栏、取消保存与网站依赖修补随包交付。没有找到第六项有独立可复现证据的缺陷。
- [前次 main Android CI](https://github.com/Laoch832/LyricWave/actions/runs/47463185063) 在解析 Kotlin Multiplatform 插件时遇到 Maven Central HTTP 429。将同组 Kotlin 插件、BOM 和运行时依赖纳入同一官方 Central 镜像范围，保留其他依赖的来源和版本。最终提交的 [Android CI](https://github.com/Laoch832/LyricWave/actions/runs/47463500295) 通过全量单测、Lint、Debug/Release 构建和固定签名，同 SHA 的 [网站 CI](https://github.com/Laoch832/LyricWave/actions/runs/47463546668) 与 Vercel 状态通过。另通过本地核心、宿主、歌词及分享定向测试，架构、精确配置、工作流语法和 36 项 Python 检查。
- [正式发布工作流](https://github.com/Laoch832/LyricWave/actions/runs/47464518927) 的四个作业均成功，签名归档上传、发布作业下载及 GitHub Artifact API 的 SHA-256 均为 `f1f89eb5f76469735830b02b145610dd52024f00e7733b9866a842656277e578`。此环境无法直接下载 Actions 归档，来源由同次工作流的归档摘要、构建元数据及公开 APK 签名交叉核对。
- [Release v1.7.19](https://github.com/Laoch832/LyricWave/releases/tag/v1.7.19) 已设为最新正式版，作者 Laoch832/173591322，`draft=false`、`prerelease=false`，标签及目标提交均指向上述 SHA。签名 APK、SHA256SUMS.txt、SIGNATURE.txt、build-metadata.json、client-update.json 五项附件已实际下载，并与 GitHub 逐项记录的摘要吻合。APK 为 12674177 bytes，SHA-256 为 `7e788e6a9a0c1734d5587244f4acb20a8cb8f0902737139932a9e4f7c27ceb2d`，签名有效，证书 SHA-256 为原固定值 `4ec2f441139585083e476b596a503db7e6c459ec1ca1d9bcf59d815b6981da53`。
- [客户端更新源站](https://originlw.canz-monkey.cn/api/v1/client-update) 核对了正式版本、源码、更新说明、资产名和 SHA-256，APK 实包也确认模块身份、版本和两项功能代码。无 Android 真机，LyricKt 挂载与回退、系统分享接收端、网易云面板、DRM 偶发无声和宿主渠道差异仍待真机验收。本段为发布后记账。
