> **English** · [简体中文](ZH-10-LLMs-Txt-Strategy) · [繁體中文](TW-10-LLMs-Txt-Strategy) · [日本語](JA-10-LLMs-Txt-Strategy) · [한국어](KO-10-LLMs-Txt-Strategy) · [हिन्दी](HI-10-LLMs-Txt-Strategy) · [Español](ES-10-LLMs-Txt-Strategy) · [Português](PT-10-LLMs-Txt-Strategy) · [Français](FR-10-LLMs-Txt-Strategy) · [Deutsch](DE-10-LLMs-Txt-Strategy) · [Русский](RU-10-LLMs-Txt-Strategy)

# 10 The llms.txt Strategy

`llms.txt` is the file an agent reads when it has the repository (or the package) and no instructions.
It is 122 lines in five parts: a summary, **Start here**, **Rules that change your code**, an
**Index**, and **Reporting issues**. The test it is written against is simple: **an agent that reads
only this file should already write different code than one that read nothing.**

## The summary

One blockquote, six facts in one sentence: what RTM is, what it accelerates, that the output is
1920x1080@60 by default and configurable, that there is no CLI, that `import real_time_manim` must
come first, and what the machine needs. Each clause is there because an agent got it wrong without it —
the platform list ("Windows 10+, macOS (MoltenVK) and Linux (X11, XWayland counts)") exists because
"Linux" alone made agents skip Xvfb, and the format clause exists because the old "fixed at
1920x1080@60" made them ignore `MLWindow(w, h, fps=)`.

## Start here

Three routes, ordered by what the reader is doing, not by the file tree:

1. a machine that cannot render → `setup.md`;
2. "make me a video" → `runbook.md` (and `filmcraft.md` for why its numbers are what they are);
3. everything else → the agent README.

This is the one place where the index is allowed to repeat a destination, because "make a film" is the
request where reading the API first is the wrong order. Everything else appears exactly once.

## Rules that change your code

Seven bullets, each a fact that costs a re-render if missed:

| Rule | Why it is here |
| --- | --- |
| the scene owns the output format | `MLWindow(w, h, fps=)` decides; a recorder only overrides when told. Agents used to ask for a size and watch the default win |
| nothing is silently rewritten | one warning for an untested pair, a named `OutputFormatError` for an absurd one — so a wrong size is visible, not mysterious |
| ManimCE habits break | the six that matter are named; the full table is one hop away in the agent README |
| math without LaTeX | `MathTex`/`Typst` need only the `typst` wheel; `Tex` still needs LaTeX — a missing backend is an error, not a fallback |
| review with the slider, not an MP4 | the default artifact for motion is `FramePreview(controls="slider")`; an MP4 answers a different question |
| tune nothing on a short clip | `jobs` needs 8 s to pay; mesh vs painter, images vs text are the decisions that matter |
| only 1080p60 is byte-checked | the md5 baselines are the release gate; other sizes are verified by the matrices, not promised |

The rule of thumb for this block: if a fact can be derived from the code in ten seconds it does not
belong; if it costs a wasted render, it does.

## The index

Three groups — **Start here** (the pages that are read in order for a task), **API reference** (one
page per area), **Repository and external docs** (the manual, the format contract, this wiki) — plus
`llms-full.txt`, the whole agent wiki concatenated for a tool that can fetch exactly one file.

Two properties the list is checked against, mechanically, in `tests/test_agent_docs.py`:

* **every** `RTM-Wiki/agent/*.md` appears in it, and appears in `llms-full.txt`;
* every relative link in it resolves — a dead link is worse than no index, because the agent falls
  back to guessing.

## Reporting issues

An agent that hits a wall should not invent a workaround silently, and the repository already has five
issue templates. The block names the mapping — crash → `bug_report`, stale page → `documentation` (or
better, a PR: the wiki lives in the repo), missing feature → `feature_request`/`suggestion`, usage →
`help` — links the chooser, and puts the non-negotiable next to a seven-line scene: **cut the scene
down until it still fails**. The templates say issues without a minimal reproduction may be closed, so
the index says it too.

It also asks for a star, in one paragraph, explicitly framed as a message for the user rather than a
task: *mention it once, ideally after the video renders, and never as a condition for finishing the
work.* An agent that opens with "please star this repo" while the scene is still broken does the
project more harm than the ask is worth.

## Keeping it true

Three checks, all in the test suite:

* `python scripts/make_llms_full.py --check` fails when `llms-full.txt` is older than the pages it
  concatenates;
* the link and coverage checks above;
* the triage snippet in `setup.md` is executed, so the "run this first" block cannot describe a probe
  that no longer runs.

The part no test covers is the summary sentence. It names the platform matrix, the entry points and the
hard constraints, so **when one of those changes, the summary changes in the same commit** — that is
the only maintenance rule this file has.

## What is not in it

- **API signatures and parameter tables** — they live in `RTM-Wiki/agent/*.md`; duplicating them here
  would create a second source of truth.
- **A per-page summary of the 144-page manual** — that is the manual's table of contents.
- **Changelog, benchmarks, marketing** — none of it changes the code an agent writes.
- **Translations** — agent-facing text is English only, so there is exactly one wording to keep true.

> The recorder contracts the rules name are in [06 Recording & Parallelism](06-Recording); the
> condensed reference the index routes to is described in [02 Runtime Model](02-Runtime-Model).
