# FVP Data Bank Extended

**本项目由 AI（DeepSeek API）生成，并非人工逐行编写的传统开源项目。**

AI 生成内容可能存在遗漏、错误或未覆盖的兼容性问题。项目所有者负责需求确认、实机测试和发布决策，
但这不等同于完整的人工代码审计。安装前请备份原始游戏文件，并自行评估使用风险。

这是一个面向 FVP 视觉小说的 DATA BANK 扩展项目。当前已完成《樱花，萌放。》
萌译民汉版与 Steam 版适配。

项目名称特意使用 `fvp-` 前缀，而没有绑定单一游戏名，为后续扩展更多 FVP 作品保留空间。
不过 FVP 各作品的 Bank 布局、图集、特殊槽和 HCB 地址并不通用，因此每次适配仍需要
独立的 profile、实机测试和兼容边界。

适配工作会优先考虑原版存档容量较紧张、实际扩容收益较明显的作品，并根据需求逐步推进。

项目只包含补丁构建器、验证器、地址 profile 和第三方源码。游戏本体、完整 HCB、
graph、图片、字体、语音和存档均不随仓库发布。

## 当前状态

| 作品 | Profile | 状态 |
|---|---|---|
| 樱花，萌放。萌译民汉版 | `sakura-moyu-databank108-v23` | 已完成并验收 |
| 樱花，萌放。Steam v1.18.2 | Steam DataBank108 v1 | 已完成并验收 |
| 五彩斑斓系列 | 尚未建立 | 规划中，尚未动工 |
| 星空的记忆系列 | 暂不建立 | 现有容量较充足，暂无开发计划 |
| 星辰恋曲的白色永恒系列 | 暂不建立 | 现有容量较充足，暂无开发计划 |

当前版本：

```text
fvp-databank-extended v23 FINAL
```

预构建安装包已发布：
[GitHub Releases · v23](https://github.com/tao88vip/fvp-databank-extended/releases/tag/v23)。

已完成的《樱花，萌放。》两个 profile 均为 98 个普通 Bank、784 个普通存档位。
相对原版增加 424 个普通存档位，增幅 117.78%。

## 樱花萌放已完成内容

- 普通 Bank 从 45 个扩展到 98 个。
- 每个 Bank 保持 8 个普通存档位。
- 普通存档位从 360 个扩展到 784 个，最大可用槽为 `s864`。
- AUTO SAVE 保持 `s361..s368`。
- 使用原素材字形拼合新增数字，不引入外部字体。
- 普通、悬停、选中三种按钮状态均按原版风格生成。
- 五列按钮按真实 Bank 编号重新排列。
- 不修改游戏启动器。
- 只替换 `graph.bin` 中的 `slf_prt_sheet`，保留其余条目。

当前五列布局：

```text
1..20
21..40
41..45、47..61
62..74、84..91
92..108
```

后续作品会沿用“通用工具 + 单作 profile”的结构，但不会继承樱花萌放的按钮数量或地址。

### 暂不列入近期路线

星空的记忆系列和星辰恋曲的白色永恒系列在容量评估中已经表现出较充足的原生普通存档位，
现阶段没有明显的扩容需求，因此暂不安排对应的 Data Bank profile。

这一判断属于开发优先级安排，并不表示这些作品无法适配；如果后续出现明确的存档容量需求，
仍可按相同 profile 方式单独评估。

## 与 FVP 文本回跳补丁兼容

主补丁**不内置** [NovaJack-debug/fvp-text-jump](https://github.com/NovaJack-debug/fvp-text-jump)。
这里兼容的是该项目的《樱花，萌放。》HCB 实现，即 `hcb` 分支及 1.06 稳定版。

Data Bank 会保留：

```text
s600..s663
```

并跳过 Bank 75–83，因此可以与 `fvp-text-jump` 同时安装。仓库提供可选的组合构建脚本，
供需要“Data Bank + 履历回跳”的用户验证合并结果。

截至 2026-12-13，`hcb` 分支仍在 `build_sakura.py` 中使用 `RING = 64`、`BASE = 600`，
与仓库内用于组合构建的源码一致。该分支取消了固定数量的说法不成立。

`fvp-text-jump` 主分支自 1.10 起改用引擎层快照存储，不再依赖固定的 64 个 HCB 临时槽；
1.11 又增加了《星辰恋曲的白色永恒 FHD》本篇与 Finale 适配。这些变化面向另外七作，
不包含《樱花，萌放。》的引擎层适配，也不改变本项目的 `s600..s663` 预留。

《樱花，萌放。》的 `Sakura-1440p-patch` 自 1.23 起也改为内存快照与
`rewind-history/` 持久化，不再逐句写入这 64 个槽。但其 RFVP 存档管理器仍识别
`s600..s663` 为旧回跳槽，并保留 `RWH1`、`RWH2` 历史块的读取兼容。为了避免旧版本、
旧存档及未来实现变化造成不可见冲突，本项目仍将这段编号作为保留区，不提供对应 Bank。

单独安装 text jump 仍按该项目的说明进行。

## 安装前须知

- 关闭游戏后再修改文件。
- 备份原始 `Sakura.hcb` 和 `graph.bin`。
- 先核对游戏版本和 HCB SHA-256。
- 萌译版与 Steam 版的 HCB 地址不同，不能混用。
- 不要把本补丁用于其他 FVP 游戏。
- 不要在 Issue 中上传完整 HCB、graph、图片、字体或存档。

可以从 [v23 Release](https://github.com/tao88vip/fvp-databank-extended/releases/tag/v23)
下载包含补丁文件、profile、安装器和哈希清单的成品包。也可以按
[构建说明](docs/building.md) 从自己持有的游戏文件构建；源码中的安装与卸载脚本可以直接使用。

## 安装与卸载

构建出 `Sakura.hcb` 和 `graph.bin` 后，可使用 PowerShell 7 安装：

```powershell
pwsh ./tools/install/Install-DataBankExtended.ps1 `
  -Profile steam `
  -GameDir "<游戏目录>" `
  -PatchedHcb "<构建出的 Sakura.hcb>" `
  -PatchedGraph "<构建出的 graph.bin>"
```

萌译民汉版与 `fvp-text-jump` 的合并变体：

```powershell
pwsh ./tools/install/Install-DataBankExtended.ps1 `
  -Profile moeli -WithTextJump `
  -GameDir "<游戏目录>" `
  -PatchedHcb "<合并后的 Sakura.hcb>" `
  -PatchedGraph "<构建出的 graph.bin>"
```

卸载：

```powershell
pwsh ./tools/install/Uninstall-DataBankExtended.ps1 -GameDir "<游戏目录>"
```

安装器会在游戏目录内创建：

```text
.fvp-databank-extended/backup-v23/
.fvp-databank-extended/install.json
```

原始 HCB/graph 会先复制成独立备份，再替换活动文件。若活动文件原本是硬链接，
安装器只移动测试目录中的链接，不会修改它所指向的正式游戏文件。

卸载前会核对当前安装哈希；文件已被其他程序修改时默认拒绝覆盖。

## 支持的基底

### 萌译民汉版

```text
Sakura.hcb
946877DD0ED8FBF318BA5C73D20AFD46B9DCDC200AA7E8EDC610C437CC1C789B
```

### Steam v1.18.2

```text
Sakura.hcb
920B3EE1A360781F3B7F0F478444C69E64DD4D598ED748E4785F5AC27531257D
```

### 两个版本共用的 graph

```text
graph.bin
555824B24F42F385298F07F4B5D3A6A2101B1FC2C4CEF420F42417BD47C129AE
```

## 为什么不提供 Bank 46 和 75–83

- Bank 46 是原游戏的 AUTO SAVE 特殊页面。
- Bank 75–83 会进入《樱花，萌放。》HCB 文本回跳补丁使用的 `s600..s663` 范围。
- 跳过这些 Bank 后，Data Bank 扩展与 AUTO SAVE、履历回跳可以共存。

## 从源码构建

环境要求：

- Python 3.9+
- Rust stable
- 用户自己合法持有的游戏文件

完整流程见 [docs/building.md](docs/building.md) 和 [docs/architecture.md](docs/architecture.md)。

## 兼容范围

本项目的 Bank 数量、按钮布局、AUTO SAVE 页面和图集 UV 都是根据具体游戏版本定制的，
不是一套可以直接套用到所有 FVP 游戏的通用存档扩容器。当前只有《樱花，萌放。》两个
profile 经过实机验收；五彩斑斓系列仍需独立分析和开发。

详细限制与后续计划见 [docs/compatibility.md](docs/compatibility.md) 和
[docs/roadmap.md](docs/roadmap.md)。

## 开发与反馈

- HCB 构建器：`tools/python/build_moeli.py`、`tools/python/build_steam.py`
- HCB 验证器：`tools/python/verify_moeli.py`、`tools/python/verify_steam.py`
- 图集与 NVSG：`tools/nvsg_pack/`
- graph 替换与验证：`tools/python/replace_archive_entry.py`、`tools/python/verify_archive_replacement.py`
- 兼容 profile：`profiles/sakura-moyu/`

提交兼容性报告时，请提供游戏版本、汉化版本、启动入口、HCB 的 SHA-256 和复现步骤。
请勿上传商业游戏资源或个人存档。

## 贡献者

人类贡献者、AI 贡献者、实机验收范围和第三方上游来源统一记录在
[CONTRIBUTORS.md](CONTRIBUTORS.md)。

## 致谢

- [NovaJack-debug/fvp-text-jump](https://github.com/NovaJack-debug/fvp-text-jump)：履历回跳兼容范围与可选组合流程。
- [xmoezzz/rfvp](https://github.com/xmoezzz/rfvp)：FVP HCB/NVSG 工具与格式参考。

## 许可证

本项目原创代码采用 MIT + NO CLAUDE License (MITNC-1.0)，详见 [LICENSE](LICENSE)。

`third_party/fvp-text-jump` 使用 MIT；`tools/nvsg_pack` 与 `third_party/rfvp`
继续使用 MPL-2.0。详见 [LICENSING.md](LICENSING.md)。
