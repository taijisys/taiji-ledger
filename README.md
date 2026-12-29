# 太极账本 · Taiji Ledger

> 一台通用记账引擎 ＋ 一套观察语法。
> 把守恒读成复式记账，把时间读成账期，把演化读成螺旋。

**祛魅声明（请先读这行）**：本项目受太极文化启发，与玄学无关。仓库里没有占卜、没有吉凶，每一条主张都可以运行验证。太极在这里的位置和复式记账一样——一个是叙事的启发，一个是机制的启发。

## 30秒版本

- **内核**：单文件Python（仅标准库，零第三方依赖）。append-only账本：没有修改、没有删除，错了只能追加红字更正单，历史永久保留。
- **执法**：9项执法点长在写入路径上，非法单据构造上造不出来——账不平的单据存不进去，不是事后发现，是根本录不进。每次运行判读十项全绿。
- **演示**：7幕63格企业全生命周期演示（含真实超预算拦截）＋五尺度结构类比演示（物理/化学/生物/天文/企业，同一语法五次实例化）。
- **验证**：每次运行输出4条SHA256重放指纹（四把钥匙），任何改动逐位比对——变了就红灯。

## 快速开始

```bash
python kernel/taiji_ledger.py     # 直跑自证：打印四把钥匙＋判读行
python -m pytest kernel/tests -v  # 可选：装 pytest 后跑包装测试
```

演示：浏览器直接打开 `demos/enterprise.html`（企业全生命周期，7幕63格）；五尺度体验件见 `demos/physics.html`、`chemistry.html`、`biology.html`、`astronomy.html`。

Windows 用户注意：控制台默认 GBK 编码，直跑前先执行

- PowerShell: `$env:PYTHONIOENCODING="utf-8"`
- CMD: `set PYTHONIOENCODING=utf-8`

Linux / macOS 默认 UTF-8，无需设置。

## 四条铁律（写进构造，不靠自觉）

**账必平**——变前=变后写死在骨头里，不平的单据构造不出来；

**错可正**——历史不可涂改，纠错=追加反向红字单，原单永久保留；

**期可封**——封了的期间任何人补不了账，大周期封账前小周期必须全封；

**退有序**——关停走标准四步（停流→清残→封账→散组织），归档后永久只读。

## 四把钥匙（账本内容的指纹）

| 钥匙 | 指纹（前16位） | 管辖走线 |
|---|---|---|
| 一 | 5a4c3f5ef4bd5993 | 内核（10笔配对凭证） |
| 二 | c335c712a43dee6e | 级联（记账→停流→红冲→四步） |
| 三 | e5a32f311a74bedc | 关系账本（记账＋分解三规格） |
| 四 | 8bef99fb0aa53a0f | 完整级联带在途（死锁解除走线） |

指纹是**账本内容的身份证，不是代码的身份证**：内容动一个字，指纹就变样；升级、交付、任何改动，指纹逐位比对——与封版一致即核验无误。

演示为**体验件**，不产出指纹；指纹核验一律以 `kernel/taiji_ledger.py` 直跑输出为准。

## 验证凭证

| 凭证 | 结果 |
|---|---|
| 本地 Windows 直跑（Python 3.12.10） | 四把钥匙逐位一致，判读十项全绿 |
| 在线环境直跑（toolshu.com/python3） | 四把钥匙逐位一致，判读全绿 |
| 跨环境指纹比对 | 逐位一致 |
| pytest 包装测试 | 1 passed |
| 内核文件 SHA-256 | 838536CE2A7ADC580096560C9C11BD16FD7998B798D5E55705C4CF7260058258 |

指纹只取决于账本内容，与操作系统、Python 版本、运行环境无关。所有 ✅ 为作者自评，未经同行评审。

## 文档（本仓库）

| 文件 | 内容 |
|---|---|
| CREDIBILITY.md | 成色声明、验证体系、AI 参与声明——**全仓库最重要的一份** |
| CONTRIBUTING.md | 贡献方式（代码 / 文档 / 批评三类） |
| AGENTS.md | AI 代理协作规则 |
| CHANGELOG.md | 版本变更记录 |

导论、业务说明、技术说明、数学篇等长文，**计划于 v0.2 起提供**。

## 成色声明（摘要）

**所有✅标记均为作者自评，未经同行评审。** 数学部分经AI双重校验，未做形式化证明。五尺度为结构类比，不构成科学结论。全文见 CREDIBILITY.md——那是全仓库最重要的一份文件。

## 贡献

三类贡献都算正式：**代码**（测试先行、指纹验收）、**文档**（术语入表、成色带注）、**批评**（开issue用“差评入账”模板，批评登记进feedback ledger，公开可查）。见 CONTRIBUTING.md。

## 许可

代码与演示：Apache-2.0 ｜ 文档：CC BY-SA 4.0。AI 参与声明见 CREDIBILITY.md §8；commit 历史即证据链。

---

作者：太极探险家（GitHub [@taijisys](https://github.com/taijisys)）｜首发：2026-12-29 ｜ v0.1

### English quick version

Taiji Ledger is an append-only general-purpose accounting engine in a single Python file (stdlib only). Every business action is a conservation event (before = after); invalid entries are rejected at construction time, not found later. Four iron laws (balance / correction-by-append / period sealing / ordered retirement) are enforced on the write path, and every run emits four SHA256 replay fingerprints ("keys") for bit-by-bit verification.

Quick start: `python kernel/taiji_ledger.py` (prints the four keys); optional tests: `python -m pytest kernel/tests -v`.

Inspired by Taiji philosophy and double-entry bookkeeping — no mysticism, every claim is runnable.

Status: all ✅ marks are self-assessed, not peer-reviewed.

License: Apache-2.0 (code) / CC BY-SA 4.0 (docs).
