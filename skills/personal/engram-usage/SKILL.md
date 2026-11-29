---
name: engram-usage
description: engram 记忆库日常使用手册。当要往 engram 存结论/决策/踩坑、判断一条信息值不值得存成记忆、或需要查重/合并/时间线等高级操作时使用。装机/升级/接入走 /set-engram；分库与触发纪律见 ~/.agents/AGENTS.md（缺失则提示用户先跑 /set-engram 写入）。
---

# engram 日常使用

## 存前两步

1. `engram search "<主题词>" --all` 查重——同主题已有记录就改写已有条目，别存双份（conflicts 机制能事后检出，但那是对账，不是流程）。
2. 选 type：`project` 工作区事实 · `reference` 外部事实、路径、凭据位置 · `feedback` 踩坑与纪律。

## 一条好记忆的样子

检验标准：**半年后的另一个 agent 只读这一条，就能行动。** 三件套——事实（数字/路径/版本写具体）、边界（何时成立/不成立）、为什么。

- 好例：「Windows 系统代理对 curl 不生效」——「系统代理 ProxyServer=127.0.0.1:7897 是 WinINET 层；curl/Node 只认环境变量。抓取失败先注入 HTTPS_PROXY 重跑一次，再下结论。」
- 坏例：「今天网络不好」——「curl 一直超时，重试几次才成功。」（无事实无边界，半年后零价值；对话经过不是记忆）

值得存的：结论（X 必须 Y 因为 Z）、用户定过的纪律、非默认配置、重复代价高的教训。
不值得存的：对话经过、未验证的猜测、`--help` 或看文件一查就有的信息（环境自己会说话，别缓存它）。

## 高级命令（只列带经验的，其余 `engram --help` 自查）

```powershell
engram conflicts list                        # 事后查重对账；双份记忆在这里现形
engram projects consolidate --all --dry-run  # 项目名起乱时的合并：先预览再真做
engram timeline <obs_id>                     # 看某条记忆入库前后的上下文
engram delete <obs_id>                       # 软删；--hard 才真删
engram tui                                   # 人肉翻库（search 搜不到的口语内容靠它）
```

search 偏关键词：查询词用**记忆标题里出现过的词**，命中率最高；口语描述搜不到不算库坏了。

本手册的分库与触发纪律由 `/set-engram` 装机时幂等写入 `~/.agents/AGENTS.md`；文件里没有这段（新机只装了 skill 还没装机）→ 提示用户先跑 `/set-engram` 补上。

