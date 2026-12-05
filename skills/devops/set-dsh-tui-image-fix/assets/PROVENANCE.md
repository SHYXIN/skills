# 补丁资产来源

`assets/lib/types/**` 是 [ccch1mneyyy/dsh-TUI](https://github.com/ccch1mneyyy/dsh-TUI)（MIT，Copyright (c) 2026, chimney；全文见 `LICENSE-dsh-TUI`）在版本 **0.20.2** 上应用下面这次修复后的 TypeScript 编译产物。

| 项 | 值 |
| --- | --- |
| 修复分支 | <https://github.com/SHYXIN/dsh-TUI/tree/fix/skill-command-images> |
| 提交 | `fix(channel): carry composer images through skill gestures` |
| 上游缺陷 | <https://github.com/ccch1mneyyy/dsh-TUI/issues/2174> |
| 源码补丁 | <https://gist.github.com/SHYXIN/aab1ee21ac25a22dece12c458cbcf2d9> |

生成方式：在上述分支上跑仓库自带的 `pnpm compile`（即 `tsc -p tsconfig.json`，输出目录 `lib/types`），再把下面 4 个文件原样复制进本技能。**没有二次改写**，所以哈希可逐字核对。

| 文件（相对 `assets/lib/types/`） | 字节 | SHA-256 |
| --- | --- | --- |
| `i18n.js` | 334240 | `1E8DC2889F9791BDF298A9D4F2C022184EBC8FCCD73F92755D6997FFAF638FE9` |
| `dsh-adapter/channel/skill-catalog.js` | 13359 | `5839D9DFE78FF84C384B2629E6B93A5E7A9B6DB4C4FC3EAC135FA0AA097DE3D0` |
| `dsh-adapter/channel/composer-images.js` | 20416 | `62542933405079122B40ED3B1A4F2BD04601C5A569C28E345DE657A388497577` |
| `dsh-adapter/channel/extensions.js` | 43803 | `B10261114C720ECEC52E5D279995F86B04ABF87AA0E47F3341BFE64BF5FDD7B9` |

这些文件只在**本机**用于替换已安装的 dsh-tui profile 副本；随本技能分发时附带上游 MIT 许可与版权声明（`LICENSE-dsh-TUI`）。`apply.ps1` 会在覆盖前逐文件备份，`rollback.ps1` 按备份清单还原。

上游发布自带修复的版本后，本目录连同技能本体都可以直接删除。
