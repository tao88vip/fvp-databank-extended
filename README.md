# fvp-databank-extended

《樱花，萌放。》DATA BANK 扩展工具与可复现 profile。

当前状态：`v23 FINAL`

> 本仓库只发布补丁构建器、验证器、profile 元数据和第三方源码引用。
> 不包含游戏本体、完整 `Sakura.hcb`、完整 `graph.bin`、`patch.dat`、
> 字体、图片、语音或存档。构建时必须由用户提供自己合法持有的游戏文件。

## 支持的 profile

| Profile | 基底 | 普通 Bank | 普通存档容量 | 状态 |
|---|---|---:|---:|---|
| `sakura-moyu-databank108-v23` | 萌译民汉版 | 98 | 784 | 已验收 |
| Steam DataBank108 v1 | Steam v1.18.2 | 98 | 784 | 已验收 |

原版普通容量为 360。两个 profile 均净增加 424 个普通存档位，增幅 117.78%。

## 定版功能

- 普通 Bank：`1..45、47..74、84..108`
- 五列高度：`20、20、20、21、17`
- AUTO SAVE：`s361..s368`
- 普通存档上限：`s864`
- 使用从原素材提取的字形生成普通、悬停、选中三态图集
- 不修改游戏启动器
- 仅替换 `graph.bin` 中的 `slf_prt_sheet`

两个 profile 的主产物都只包含 Data Bank 扩展。

萌译民汉版与 `NovaJack-debug/fvp-text-jump` 兼容。该补丁不是本项目的必需组件，
但欢迎用户同时安装；Data Bank 会保留 `s600..s663` 并跳过 Bank 75–83，避免
占用履历回跳槽。

仓库同时提供可选的组合构建脚本，用于验证两个补丁一起安装的结果。

## 非通用补丁

FVP 各作品的 Bank 行列数、AUTO SAVE、图集和脚本地址并不统一。本仓库中的
profile 只适用于对应版本和指定 HCB SHA-256，不能直接用于其他 FVP 游戏。

## 构建

1. 安装 Python 3.9+ 和 Rust。
2. 准备对应版本的原版 HCB 和 graph。
3. 先核对 `profiles/sakura-moyu/*.json` 中的 SHA-256。
4. 按 [构建说明](docs/building.md) 提取图集、生成扩展图集、封装 graph，并构建/验证 HCB。

## 与 fvp-text-jump 同时安装

推荐安装顺序：

1. 安装本项目的民汉 Data Bank 扩展。
2. 使用兼容的 `fvp-text-jump` 合并流程，或使用仓库提供的
   `tools/python/combine_textjump.py` 构建组合版。

组合版只用于验证和高级安装；主发布包不包含 `fvp-text-jump` 的代码。

仓库不会自动下载或分发游戏文件。

## 回滚

安装前必须备份：

```text
Sakura.hcb
graph.bin
```

只恢复到与 profile 基底哈希完全匹配的版本。不要把萌译民汉版的 HCB 地址直接
用于 Steam 版，反向同理。

## 第三方代码与许可

- `third_party/fvp-text-jump/` 来自 `NovaJack-debug/fvp-text-jump`，MIT License。
- `tools/nvsg_pack/` 来自 `xmoezzz/rfvp` 的 `nvsg_pack` crate，MPL-2.0。

详见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

## 项目许可证

本项目原创代码采用 MIT License，见 [LICENSE](LICENSE)。

`third_party/fvp-text-jump` 继续使用 MIT；`tools/nvsg_pack` 与
`third_party/rfvp` 继续使用 MPL-2.0。详见 [LICENSING.md](LICENSING.md)。
