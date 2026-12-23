> [English](10-LLMs-Txt-Strategy) · [简体中文](ZH-10-LLMs-Txt-Strategy) · **繁體中文** · [日本語](JA-10-LLMs-Txt-Strategy) · [한국어](KO-10-LLMs-Txt-Strategy) · [हिन्दी](HI-10-LLMs-Txt-Strategy) · [Español](ES-10-LLMs-Txt-Strategy) · [Português](PT-10-LLMs-Txt-Strategy) · [Français](FR-10-LLMs-Txt-Strategy) · [Deutsch](DE-10-LLMs-Txt-Strategy) · [Русский](RU-10-LLMs-Txt-Strategy)

# 10 llms.txt 的策略

`llms.txt` 是 agent 拿到倉庫（或只裝了套件）又沒有任何提示時會先讀的檔案。
它共 122 行、五個部分：摘要、**Start here**、**Rules that change your code**、**Index**、**Reporting issues**。寫它只對著一個標準：**只讀這個檔案的 agent，寫出來的程式碼應該已經和什麼都沒讀的不同。**

## 摘要

一個引用塊、一句話六個事實：RTM 是什麼、加速了什麼、輸出預設 1920×1080@60 且可設定、沒有 CLI、必須先 `import real_time_manim`、機器需要什麼。每個子句都是因為「不寫就有 agent 搞錯」才存在——平台列表寫成「Windows 10+、macOS（MoltenVK）、Linux（X11，XWayland 也算）」是因為只寫「Linux」會讓 agent 跳過 Xvfb；格式那句是因為舊的「固定 1920×1080@60」會讓它們無視 `MLWindow(w, h, fps=)`。

## Start here

三條路徑，依照讀者正在做什麼排序，而不是檔案樹：

1. 機器跑不出來 → `setup.md`；
2. 「幫我做支影片」→ `runbook.md`（為什麼它那幾個數字是那樣，見 `filmcraft.md`）；
3. 其餘一切 → agent README。

這是索引裡唯一允許重複指向同一個目的地的位置，因為「拍片」正是先讀 API 會讀錯順序的那件事。其他頁面只出現一次。

## Rules that change your code

七條，每條都是「漏了就要重新渲染一次」的事實：

| 規則 | 為什麼在這裡 |
| --- | --- |
| 輸出格式由場景決定 | `MLWindow(w, h, fps=)` 說得算，錄製器只有被告知時才覆寫。以前 agent 指定了尺寸卻看著預設值生效 |
| 不會靜默改寫 | 未測試的組合給一行 warning，離譜值拋具名規則的 `OutputFormatError`——錯誤的尺寸是可見的，不是玄學 |
| ManimCE 習慣會壞 | 只寫最要緊的六條，完整表格在 agent README 裡一跳可達 |
| 數學不必裝 LaTeX | `MathTex`/`Typst` 只需 `typst` wheel；`Tex` 仍要 LaTeX——缺少後端是報錯，不是回退 |
| 用滑條審運動，不要用 MP4 | 運動問題的預設產物是 `FramePreview(controls="slider")`；MP4 回答的是另一個問題 |
| 短片別調參 | `jobs` 要 8 秒才划算；真正影響結果的是 mesh vs painter、圖片 vs 文字 |
| 只有 1080p60 是逐位元組校驗 | md5 基準是發佈閘門；其他尺寸由矩陣驗證，不做承諾 |

這一節的取捨標準：**十秒內能從程式碼推出來的事實不寫；會浪費一次渲染的才寫。**

## Index

三組——**Start here**（依任務順序讀的頁面）、**API reference**（每個領域一頁）、**Repository and external docs**（手冊、格式契約、這個 wiki）——再加上 `llms-full.txt`：整份 agent wiki 拼接成一個檔案，給「只能抓一個檔案」的工具。

這份清單由 `tests/test_agent_docs.py` 機械地檢查兩條性質：

* `RTM-Wiki/agent/*.md` **每一頁**都在清單裡，也都在 `llms-full.txt` 裡；
* 清單裡的每個相對連結都能解析——死鏈比沒有索引更糟，因為 agent 會退回去猜。

## Reporting issues

agent 撞牆時不該自己發明繞法，而倉庫本來就有五個 issue 模板。這一節給出對應——崩潰 → `bug_report`，頁面過期 → `documentation`（更好的是直接 PR，wiki 就在倉庫裡），缺功能 → `feature_request`/`suggestion`，用法問題 → `help`——附上模板選擇器，並把不能讓步的那條放在一個七行場景旁邊：**把場景刪到它仍然失敗為止**。模板自己寫著「沒有最小重現的 issue 可能被關」，所以索引也這麼寫。

它還替作者要一個 star，只有一段，並且明確寫成「給使用者的話，不是任務」：*提一次、最好在影片出來之後、永遠不作為完成工作的條件*。場景還壞著就開口要 star，比不提更傷專案。

## 怎麼保證它一直是真的

三條檢查都在測試裡：

* `python scripts/make_llms_full.py --check`：`llms-full.txt` 比它拼接的頁面舊就失敗；
* 上面那兩條連結與覆蓋檢查；
* `setup.md` 裡的分診腳本會被真的執行，所以「先跑這個」不可能描述一個已經跑不起來的探針。

測試管不到的是摘要那句話。它寫著平台矩陣、入口與硬約束，所以**這些一改，摘要必須在同一個 commit 裡改**——這是這份檔案唯一的維護規則。

## 什麼不寫

- **API 簽名與參數表**——在 `RTM-Wiki/agent/*.md` 裡；寫到這裡就是第二個事實源。
- **144 頁手冊的逐頁摘要**——那是手冊自己的目錄。
- **變更日誌、跑分、行銷**——都不改變 agent 寫出來的程式碼。
- **翻譯**——agent 文字只有英文，所以只有一句話需要保持為真。

> 規則裡點名的錄製契約見 [06 錄製與並行](TW-06-Recording)；索引指向的壓縮參考見 [02 執行模型](TW-02-Runtime-Model)。
