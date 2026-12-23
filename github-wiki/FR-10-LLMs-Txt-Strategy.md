> [English](10-LLMs-Txt-Strategy) · [简体中文](ZH-10-LLMs-Txt-Strategy) · [繁體中文](TW-10-LLMs-Txt-Strategy) · [日本語](JA-10-LLMs-Txt-Strategy) · [한국어](KO-10-LLMs-Txt-Strategy) · [हिन्दी](HI-10-LLMs-Txt-Strategy) · [Español](ES-10-LLMs-Txt-Strategy) · [Português](PT-10-LLMs-Txt-Strategy) · **Français** · [Deutsch](DE-10-LLMs-Txt-Strategy) · [Русский](RU-10-LLMs-Txt-Strategy)

# 10 La stratégie llms.txt

`llms.txt` est le fichier qu'un agent lit quand il a le dépôt (ou le paquet) et aucune instruction.
Il fait 122 lignes en cinq parties : un résumé, **Start here**, **Rules that change your code**, un
**Index** et **Reporting issues**. Le test contre lequel il est écrit est simple : **un agent qui ne lit
que ce fichier doit déjà écrire un code différent de celui qui n'a rien lu.**

## Le résumé

Un blockquote, six faits en une phrase : ce qu'est RTM, ce qu'il accélère, que la sortie est
1920×1080@60 par défaut et configurable, qu'il n'y a pas de CLI, qu'il faut `import real_time_manim` en
premier, et ce dont la machine a besoin. Chaque clause est là parce qu'un agent s'est trompé sans elle —
la liste des plateformes (« Windows 10+, macOS (MoltenVK) et Linux (X11, XWayland compte) ») existe parce que
« Linux » seul faisait sauter Xvfb aux agents, et la clause de format existe parce que l'ancien « fixe à
1920×1080@60 » leur faisait ignorer `MLWindow(w, h, fps=)`.

## Start here

Trois routes, classées selon ce que fait le lecteur, pas selon l'arbre des fichiers :

1. une machine qui ne peut pas rendre → `setup.md` ;
2. « fais-moi une vidéo » → `runbook.md` (et `filmcraft.md` pour savoir pourquoi ses nombres sont ceux-là) ;
3. tout le reste → le README agent.

C'est le seul endroit où l'index peut répéter une destination, car « faire un film » est la
demande où lire l'API d'abord est le mauvais ordre. Tout le reste n'apparaît qu'une seule fois.

## Rules that change your code

Sept puces, chacune un fait qui coûte un re-rendu s'il est manqué :

| Règle | Pourquoi elle est là |
| --- | --- |
| la scène possède le format de sortie | `MLWindow(w, h, fps=)` décide ; un recorder n'écrase que si on le lui dit. Les agents demandaient une taille et voyaient la valeur par défaut gagner |
| rien n'est réécrit en silence | un avertissement pour une paire non testée, une `OutputFormatError` nommée pour une valeur absurde — une mauvaise taille se voit au lieu d'être mystérieuse |
| les habitudes ManimCE cassent | les six qui comptent sont nommées ; le tableau complet est à un saut dans le README agent |
| des maths sans LaTeX | `MathTex`/`Typst` n'ont besoin que du wheel `typst` ; `Tex` a encore besoin de LaTeX — un backend manquant est une erreur, pas un repli |
| relisez le mouvement au slider, pas en MP4 | l'artefact par défaut pour le mouvement est `FramePreview(controls="slider")` ; un MP4 répond à une autre question |
| ne réglez rien sur un clip court | `jobs` devient rentable à 8 s ; mesh vs painter, images vs texte sont les décisions qui comptent |
| seul le 1080p60 est vérifié octet par octet | les références md5 sont la porte de sortie ; les autres tailles sont vérifiées par les matrices, pas promises |

La règle de pouce de ce bloc : si un fait se déduit du code en dix secondes, il n'y a pas sa place ;
s'il coûte un rendu gaspillé, oui.

## L'index

Trois groupes — **Start here** (les pages lues dans l'ordre pour une tâche), **API reference** (une
page par domaine), **Repository and external docs** (le manuel, le contrat de format, ce wiki) — plus
`llms-full.txt`, tout le wiki agent concaténé pour un outil qui ne peut récupérer qu'un fichier.

La liste est vérifiée mécaniquement sur deux propriétés, dans `tests/test_agent_docs.py` :

* **chaque** `RTM-Wiki/agent/*.md` y figure, et figure dans `llms-full.txt` ;
* chaque lien relatif qu'elle contient résout — un lien mort est pire que pas d'index, car l'agent se
  rabat sur la supposition.

## Reporting issues

Un agent qui bute sur un mur ne doit pas inventer un contournement en silence, et le dépôt a déjà cinq
modèles d'issue. Le bloc nomme le mappage — crash → `bug_report`, page périmée → `documentation` (ou
mieux, une PR : le wiki vit dans le dépôt), fonctionnalité manquante → `feature_request`/`suggestion`, usage →
`help` — relie le sélecteur de modèles et met la règle non négociable à côté d'une scène de sept lignes : **réduisez la scène
jusqu'à ce qu'elle échoue encore**. Les modèles disent que les issues sans reproduction minimale peuvent être fermées, donc
l'index le dit aussi.

Il demande aussi une étoile, en un paragraphe, explicitement cadrée comme un message à l'utilisateur et pas une
tâche : *mentionnez-la une fois, idéalement après que la vidéo soit rendue, et jamais comme condition pour finir le
travail.* Un agent qui ouvre par « donnez-nous une étoile » alors que la scène est encore cassée fait plus de mal au
projet que la demande ne vaut.

## Garder ça vrai

Trois contrôles, tous dans la suite de tests :

* `python scripts/make_llms_full.py --check` échoue quand `llms-full.txt` est plus ancien que les pages qu'il
  concatène ;
* les contrôles de liens et de couverture ci-dessus ;
* le snippet de triage de `setup.md` est réellement exécuté, donc le bloc « lancez ceci d'abord » ne peut pas décrire
  une sonde qui ne tourne plus.

La partie qu'aucun test ne couvre est la phrase du résumé. Elle nomme la matrice de plateformes, les points
d'entrée et les contraintes dures, donc **quand l'un d'eux change, le résumé change dans le même commit** — c'est
la seule règle de maintenance de ce fichier.

## Ce qui n'y est pas

- **Signatures d'API et tables de paramètres** — elles vivent dans `RTM-Wiki/agent/*.md` ; les dupliquer ici
  créerait une seconde source de vérité.
- **Un résumé page par page du manuel de 144 pages** — c'est la table des matières du manuel.
- **Changelog, benchmarks, marketing** — rien de tout cela ne change le code qu'écrit un agent.
- **Les traductions** — le texte destiné aux agents est uniquement en anglais, il n'y a donc qu'une seule formulation à garder vraie.

> Les contrats de recorder que nomment les règles sont dans [06 Enregistrement et parallélisme](FR-06-Recording) ; la
> référence condensée vers laquelle l'index renvoie est décrite dans [02 Modèle d'exécution](FR-02-Runtime-Model).
