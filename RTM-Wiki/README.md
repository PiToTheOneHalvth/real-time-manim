# RTM-Wiki — multilingual manual

Real-Time-Manim (RTM) user manual snapshot: 145 pages, 9 chapters, sample videos for every API section.

| Language | Dir | Status |
|---|---|---|
| English | [`en_US/`](en_US/README.md) | ✅ complete |
| 简体中文 (Simplified Chinese) | [`zh_CN/`](zh_CN/README.md) | ✅ complete — **source of truth** |
| 繁體中文（香港） (Traditional Chinese, Hong Kong) | [`zh_HK/`](zh_HK/README.md) | ✅ complete (mechanical conversion of zh_CN, see below) |
| 日本語 | [`ja_JP/`](ja_JP/README.md) | ✅ complete |
| 한국어 | [`ko_KR/`](ko_KR/README.md) | ✅ complete |
| हिन्दी | [`hi_IN/`](hi_IN/README.md) | ✅ complete |
| Español | [`es_ES/`](es_ES/README.md) | ✅ complete |
| Português | [`pt_BR/`](pt_BR/README.md) | ✅ complete |
| Français | [`fr_FR/`](fr_FR/README.md) | ✅ complete |
| Deutsch | [`de_DE/`](de_DE/README.md) | ✅ complete |
| Русский | [`ru_RU/`](ru_RU/README.md) | ✅ complete |

## How the trees relate

- **zh_CN is the source of truth.** en_US is its complete English twin; facts are derived from zh_CN.
- **zh_HK** is a mechanical conversion of zh_CN (OpenCC `s2hk` + Hong Kong terminology):
  filenames, prose and code comments are converted, while every sample video/image
  reference points back at the real files in the zh_CN tree (`../../zh_CN/...`).
- The 8 other languages are translations of **en_US**. Chapter directories, page
  filenames and README titles are localized in each tree (API/class names stay in
  English), and every asset reference points at the real files in the en_US tree.
  `scripts/path_maps/<lang>.json` records the en_US → localized page mapping.
- **Assets are not duplicated.** Only zh_CN and en_US carry the actual videos/images
  and sample code; all other trees reference them relatively. Regenerating the
  samples therefore only ever happens in the zh_CN/en_US trees.

## Verification

```bash
# links, assets, fences, code byte-parity and heading structure vs en_US
# (uses scripts/path_maps/<lang>.json for localized filenames):
python3 scripts/verify_translation.py <lang>
# zh_HK links + asset refs (converted tree has no en twin):
python3 scripts/check_links.py zh_HK    # (see scripts/)
```

## House style

Each page: one API (or parameter group) per section — signature, parameter table,
complete sample code, sample video, optional note block. Parameter tables say what
can be filled in, what shouldn't, and why something has no effect. Code blocks are
kept byte-identical across languages (comments are translated).
