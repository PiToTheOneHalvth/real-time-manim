> [English](10-LLMs-Txt-Strategy) · **简体中文** · [繁體中文](TW-10-LLMs-Txt-Strategy) · [日本語](JA-10-LLMs-Txt-Strategy) · [한국어](KO-10-LLMs-Txt-Strategy) · [हिन्दी](HI-10-LLMs-Txt-Strategy) · [Español](ES-10-LLMs-Txt-Strategy) · [Português](PT-10-LLMs-Txt-Strategy) · [Français](FR-10-LLMs-Txt-Strategy) · [Deutsch](DE-10-LLMs-Txt-Strategy) · [Русский](RU-10-LLMs-Txt-Strategy)

# 10 llms.txt 的策略

`llms.txt` 是 agent 拿到仓库（或只装了包）又没有任何提示时会先读的文件。它共 122 行、五个部分：摘要、**Start here**、**Rules that change your code**、**Index**、**Reporting issues**。写它只对着一个标准：**只读这个文件的 agent，写出来的代码应该已经和什么都没读的不同。**

## 摘要

一个引用块、一句话六个事实：RTM 是什么、加速了什么、输出默认 1920×1080@60 且可配置、没有 CLI、必须先 `import real_time_manim`、机器需要什么。每个从句都是因为「不写就有 agent 搞错」才存在——平台列表写成「Windows 10+、macOS（MoltenVK）、Linux（X11，XWayland 也算）」是因为只写「Linux」会让 agent 跳过 Xvfb；格式那句是因为旧的「固定 1920×1080@60」会让 agent 无视 `MLWindow(w, h, fps=)`。

## Start here

三条路径，按「读者正在做什么」排序，不按文件树：

1. 机器渲不出来 → `setup.md`；
2. 「给我做个视频」→ `runbook.md`（为什么它那几个数字是那样，见 `filmcraft.md`）；
3. 其余一切 → agent README。

这是索引里唯一允许重复指向同一个目的地的位置，因为「拍片」正是先读 API 会读错顺序的那件事。其它页面只出现一次。

## Rules that change your code

七条，每条都是「漏了就要重渲一次」的事实：

| 规则 | 为什么在这里 |
| --- | --- |
| 输出格式归场景所有 | `MLWindow(w, h, fps=)` 说了算，录制器只有被明确告知才覆盖。以前 agent 提了尺寸却看着默认值生效 |
| 不会静默改写 | 未测试的合法组合给一行 warning，离谱值抛点名规则的 `OutputFormatError`——错误的尺寸是看得见的，而不是玄学 |
| ManimCE 习惯会坏 | 只写最要紧的六条，完整表格在 agent README 里一跳可达 |
| 数学不必装 LaTeX | `MathTex`/`Typst` 只要 `typst` wheel；`Tex` 仍要 LaTeX——缺后端是报错，不是回退 |
| 运动用滑条审，不要用 MP4 | 运动问题的默认产物是 `FramePreview(controls="slider")`；MP4 回答的是另一个问题 |
| 短视频别调参 | `jobs` 要 8 秒才划算；真正影响结果的是 mesh vs painter、图片 vs 文字 |
| 只有 1080p60 是逐字节校验的 | md5 基线是发版闸门；其它尺寸由矩阵验证，不做承诺 |

这一节的取舍标准：**十秒内能从代码推出来的事实不写；会浪费一次渲染的才写。**

## Index

三组——**Start here**（按任务顺序读的页）、**API reference**（每个领域一页）、**Repository and external docs**（手册、格式契约、这个 wiki）——再加上 `llms-full.txt`：整份 agent wiki 拼接成一个文件，给「只能取一个文件」的工具。

这份清单由 `tests/test_agent_docs.py` 机械地对两条性质做检查：

* `RTM-Wiki/agent/*.md` **每一页**都在清单里，也都在 `llms-full.txt` 里；
* 清单里的每个相对链接都能解析——死链比没有索引更糟，因为 agent 会退回去猜。

## Reporting issues

agent 撞墙时不该自己发明绕法，而仓库本来就有五个 issue 模板。这一节给出映射——崩溃 → `bug_report`，页面过期 → `documentation`（更好的是直接 PR，wiki 就在仓库里），缺功能 → `feature_request`/`suggestion`，用法问题 → `help`——附上模板选择器，并把不能让步的那条放在一个七行场景旁边：**把场景删到它仍然失败为止**。模板自己写着「没有最小复现的 issue 可能被关」，所以索引也这么写。

它还替作者要一个 star，只有一段，并且明确写成「给用户的话，不是任务」：*提一次、最好在成片之后、永远不作为完成工作的条件*。场景还坏着就开口要 star，比不提更伤项目。

## 怎么保证它一直是真的

三条检查都在测试里：

* `python scripts/make_llms_full.py --check`：`llms-full.txt` 比它拼接的页面旧就失败；
* 上面那两条链接与覆盖检查；
* `setup.md` 里的分诊脚本会被真的执行，所以「先跑这个」不可能描述一个已经跑不起来的探针。

测试管不到的是摘要那句话。它写着平台矩阵、入口和硬约束，所以**这些一改，摘要必须在同一个 commit 里改**——这是这份文件唯一的维护规则。

## 什么不写

- **API 签名和参数表**——在 `RTM-Wiki/agent/*.md` 里；写到这里就是第二个事实源。
- **144 页手册的逐页摘要**——那是手册自己的目录。
- **变更日志、跑分、营销**——都不改变 agent 写出来的代码。
- **翻译**——agent 文本只有英文，所以只有一句话需要保持为真。

> 规则里点名的录制契约见 [06 录制与并行](ZH-06-Recording)；索引指向的压缩参考见 [02 运行时模型](ZH-02-Runtime-Model)。
