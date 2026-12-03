# GitHub wiki snapshot

A read-only copy of the repository's [GitHub wiki](https://github.com/Team-Axioviva/real-time-manim/wiki).
The wiki lives in its own git repository (`real-time-manim.wiki.git`) and is not versioned with the
code, so this directory keeps a copy that is versioned with the code and survives a lost or rewritten wiki.

- **Source of truth:** the wiki itself. Edit there.
- **Snapshot:** see [`.wiki-revision`](.wiki-revision) for the commit and timestamp.
- **Refresh:** `python scripts/sync_github_wiki.py`, then commit the result.

The pages are copied byte for byte, which means their cross-links are *wiki-style* — `[02 Runtime
Model](02-Runtime-Model)`, without the `.md` — so they do not resolve in the repository view. Use the
index below, or read them on the wiki.

## Languages

Every page exists in 11 languages behind a top-line bar: English, 简体中文, 繁體中文 (TW-*),
日本語 (JA-*), 한국어 (KO-*), हिन्दी (HI-*), Español (ES-*), Português (PT-*),
Français (FR-*), Deutsch (DE-*), Русский (RU-*). Translations are hand-made against the
matching `RTM-Wiki/<lang>` trees' terminology; each language's Home lists its own chapters.

## Chapters

| # | English | 中文 |
| --- | --- | --- |
| Home | [Home](Home.md) | [首页](ZH-Home.md) |
| 01 | [Overview & Architecture](01-Overview.md) | [总览与架构](ZH-01-Overview.md) |
| 02 | [Runtime Model](02-Runtime-Model.md) | [运行模型](ZH-02-Runtime-Model.md) |
| 03 | [Timeline & Frame Addressing](03-Timeline.md) | [时间线与帧寻址](ZH-03-Timeline.md) |
| 04 | [Paint Queue & Ordering](04-Paint-Pipeline.md) | [绘制队列与顺序](ZH-04-Paint-Pipeline.md) |
| 05 | [The Native Vulkan Layer](05-Native-Layer.md) | [原生 Vulkan 层](ZH-05-Native-Layer.md) |
| 06 | [Recording & Parallelism](06-Recording.md) | [录制与并行](ZH-06-Recording.md) |
| 07 | [Meshes & 3D](07-Mesh-And-3D.md) | [网格与 3D](ZH-07-Mesh-And-3D.md) |
| 08 | [Caching, Performance & Limits](08-Caching-and-Limits.md) | [缓存、性能与边界](ZH-08-Caching-and-Limits.md) |
| 09 | [Performance by Scene Type](09-Performance.md) | [场景类型性能基准](ZH-09-Performance.md) |
| 10 | [The llms.txt Strategy](10-LLMs-Txt-Strategy.md) | [llms.txt 的策略](ZH-10-LLMs-Txt-Strategy.md) |

[_Sidebar.md](_Sidebar.md) is the wiki's navigation page and is copied unchanged.

## Restoring the wiki

The snapshot is enough to rebuild the wiki repository if it is ever lost:

```bash
git clone https://github.com/Team-Axioviva/real-time-manim.wiki.git /tmp/wiki
cp github-wiki/*.md /tmp/wiki/
cd /tmp/wiki && git add -A && git commit -m "wiki: restore from the repository snapshot"
git push origin master
```

`.wiki-revision` and this README are not wiki pages; do not copy them back.
