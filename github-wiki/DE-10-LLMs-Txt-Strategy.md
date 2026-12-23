> [English](10-LLMs-Txt-Strategy) · [简体中文](ZH-10-LLMs-Txt-Strategy) · [繁體中文](TW-10-LLMs-Txt-Strategy) · [日本語](JA-10-LLMs-Txt-Strategy) · [한국어](KO-10-LLMs-Txt-Strategy) · [हिन्दी](HI-10-LLMs-Txt-Strategy) · [Español](ES-10-LLMs-Txt-Strategy) · [Português](PT-10-LLMs-Txt-Strategy) · [Français](FR-10-LLMs-Txt-Strategy) · **Deutsch** · [Русский](RU-10-LLMs-Txt-Strategy)

# 10 Die llms.txt-Strategie

`llms.txt` ist die Datei, die ein Agent liest, wenn er das Repository (oder das Paket) hat und keine Anweisung.
Sie hat 122 Zeilen in fünf Teilen: eine Zusammenfassung, **Start here**, **Rules that change your code**, einen
**Index** und **Reporting issues**. Der Test, gegen den sie geschrieben ist, ist einfach: **ein Agent, der
nur diese Datei liest, soll schon anderen Code schreiben als einer, der nichts gelesen hat.**

## Die Zusammenfassung

Ein Blockquote, sechs Fakten in einem Satz: was RTM ist, was es beschleunigt, dass die Ausgabe
standardmäßig 1920×1080@60 ist und konfiguriert werden kann, dass es keine CLI gibt, dass `import real_time_manim`
zuerst kommen muss, und was die Maschine braucht. Jede Klausel steht da, weil ein Agent ohne sie falsch lag —
die Plattformliste („Windows 10+, macOS (MoltenVK) und Linux (X11, XWayland zählt)") existiert, weil
„Linux" allein Agenten dazu brachte, Xvfb zu überspringen, und die Formatklausel existiert, weil das alte „fest auf
1920×1080@60" sie `MLWindow(w, h, fps=)` ignorieren ließ.

## Start here

Drei Routen, geordnet nach dem, was der Leser tut, nicht nach dem Dateibaum:

1. eine Maschine, die nicht rendern kann → `setup.md`;
2. „mach mir ein Video" → `runbook.md` (und `filmcraft.md`, warum seine Zahlen so sind);
3. alles andere → das Agent-README.

Das ist die einzige Stelle, an der der Index ein Ziel wiederholen darf, denn „einen Film machen" ist die
Anfrage, bei der die API zuerst zu lesen die falsche Reihenfolge ist. Alles andere erscheint genau einmal.

## Rules that change your code

Sieben Punkte, jeder ein Fakt, der ein Re-Rendering kostet, wenn er fehlt:

| Regel | Warum sie hier steht |
| --- | --- |
| die Szene besitzt das Ausgabeformat | `MLWindow(w, h, fps=)` entscheidet; ein Recorder überschreibt nur, wenn man es ihm sagt. Agents forderten eine Größe und sahen den Standard gewinnen |
| nichts wird still umgeschrieben | eine Warnung für ein ungetestetes Paar, ein benannter `OutputFormatError` für ein absurdes — eine falsche Größe ist sichtbar, nicht rätselhaft |
| ManimCE-Gewohnheiten brechen | die sechs wichtigen werden genannt; die ganze Tabelle ist einen Sprung entfernt im Agent-README |
| Mathe ohne LaTeX | `MathTex`/`Typst` brauchen nur das `typst`-Wheel; `Tex` braucht weiterhin LaTeX — ein fehlendes Backend ist ein Fehler, kein Fallback |
| Bewegung mit dem Slider prüfen, nicht mit MP4 | das Standardartefakt für Bewegung ist `FramePreview(controls="slider")`; ein MP4 beantwortet eine andere Frage |
| an einem kurzen Clip nichts tunen | `jobs` rechnet sich ab 8 s; mesh vs painter, Bilder vs Text sind die Entscheidungen, die zählen |
| nur 1080p60 wird byte-geprüft | die md5-Baselines sind das Release-Gate; andere Größen werden durch die Matrizen geprüft, nicht versprochen |

Die Faustregel für diesen Block: was sich in zehn Sekunden aus dem Code ableiten lässt, gehört nicht hierher;
was einen verschwendeten Render kostet, schon.

## Der Index

Drei Gruppen — **Start here** (die Seiten, die für eine Aufgabe der Reihe nach gelesen werden), **API reference** (eine
Seite pro Bereich), **Repository and external docs** (das Handbuch, der Formatvertrag, dieses Wiki) — plus
`llms-full.txt`, das ganze Agent-Wiki aneinandergereiht für ein Werkzeug, das genau eine Datei holen kann.

Die Liste wird mechanisch auf zwei Eigenschaften geprüft, in `tests/test_agent_docs.py`:

* **jede** `RTM-Wiki/agent/*.md` erscheint darin und in `llms-full.txt`;
* jeder relative Link darin löst auf — ein toter Link ist schlimmer als kein Index, weil der Agent
  zurück zum Raten fällt.

## Reporting issues

Ein Agent, der gegen eine Wand läuft, soll sich keinen Workaround still ausdenken, und das Repository hat schon fünf
Issue-Vorlagen. Der Block nennt die Zuordnung — Absturz → `bug_report`, veraltete Seite → `documentation` (oder
besser eine PR: das Wiki lebt im Repo), fehlendes Feature → `feature_request`/`suggestion`, Nutzung →
`help` — verlinkt die Vorlagenauswahl und stellt die unverhandelbare Regel neben eine siebenzeilige Szene: **kürze die Szene
so weit, dass sie immer noch scheitert**. Die Vorlagen sagen, dass Issues ohne minimale Reproduktion geschlossen werden können, also
sagt es der Index auch.

Er bittet außerdem um einen Stern, in einem Absatz, ausdrücklich als Nachricht an den Nutzer und nicht als
Aufgabe formuliert: *einmal erwähnen, am besten nachdem das Video gerendert ist, und niemals als Bedingung für die fertige
Arbeit.* Ein Agent, der mit „bitte gebt uns einen Stern" beginnt, während die Szene noch kaputt ist, schadet dem Projekt mehr,
als die Bitte wert ist.

## Dafür sorgen, dass es wahr bleibt

Drei Checks, alle in der Testsuite:

* `python scripts/make_llms_full.py --check` schlägt fehl, wenn `llms-full.txt` älter ist als die Seiten, die es
  aneinanderreiht;
* die Link- und Abdeckungschecks oben;
* der Triage-Snippet in `setup.md` wird wirklich ausgeführt, sodass der Block „zuerst das ausführen" keine Sonde beschreiben kann,
  die nicht mehr läuft.

Der Teil, den kein Test abdeckt, ist der Satz der Zusammenfassung. Er nennt die Plattformmatrix, die Einstiegspunkte und
die harten Constraints, also **wenn sich eines davon ändert, ändert sich die Zusammenfassung im selben Commit** — das ist
die einzige Wartungsregel dieser Datei.

## Was nicht drinsteht

- **API-Signaturen und Parametertabellen** — sie leben in `RTM-Wiki/agent/*.md`; sie hier zu duplizieren
  würde eine zweite Quelle der Wahrheit schaffen.
- **Eine Zusammenfassung Seite für Seite des 144-Seiten-Handbuchs** — das ist dessen eigenes Inhaltsverzeichnis.
- **Changelog, Benchmarks, Marketing** — nichts davon ändert den Code, den ein Agent schreibt.
- **Übersetzungen** — Agent-Texte sind nur englisch, es gibt also genau eine Formulierung, die wahr gehalten werden muss.

> Die Recorder-Verträge, die die Regeln nennen, stehen in [06 Aufnahme & Parallelität](DE-06-Recording); die
> verdichtete Referenz, auf die der Index zeigt, ist in [02 Laufzeitmodell](DE-02-Runtime-Model) beschrieben.
