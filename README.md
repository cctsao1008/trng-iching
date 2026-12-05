# Hexagram Casting

[English](README.md) · [繁體中文](README.zh-TW.md)

> **觀象，察變，求真，思己。**  
> Observe patterns. Discern change. Seek truth. Reflect within.

## 🌱 About This Project

We face change every day. Some things we can anticipate; others are beyond our control.

This project began with a simple question: what would happen if we brought together quantum randomness, the changes we can observe in nature, and the hexagrams of the *Zhouyi* (周易)?

We started with quantum randomness as a way to cast a hexagram. Later, we tried forming hexagrams from changes in nature and human activity. Along the way, we also began reading the classical texts, historical accounts, and related studies to explore how hexagrams have been understood.

The code casts hexagrams. The reading and research go beyond the code. We may not find an answer in a hexagram, but it might offer another way to look at a question we are facing.

<p align="center">
  觀天地之變，探萬物之理，悟自身之道。<br>
  <em>Observe the changes of nature, explore the world, and find our own way.</em>
</p>

## ☯️ Three Ways to Cast a Hexagram

There are three ways to explore this idea. Each starts with different information and brings it into the same six-line form.

| Method | What we use |
| --- | --- |
| **萬&#8288;象&#8288;卦&nbsp;（Myriad&nbsp;Phenomena）** | Six natural physical quantities, from ocean water levels to solar-wind conditions. Changes in these quantities form the six lines without quantum randomness. |
| **量&#8288;子&#8288;卦&nbsp;（Quantum）** | A quantum random sample mapped to the line probabilities associated with the traditional yarrow-stalk method. This is the default. |
| **天&#8288;地&#8288;卦&nbsp;（Heaven&nbsp;and&nbsp;Earth）** | Five observations of nature and human activity, inspired by the Five Phases (五行), together with a quantum top line. |

Myriad Phenomena and Heaven and Earth are our experimental ways of representing change, not claims about traditional casting rules. All three methods are implemented.

We also record the moment of casting, with astronomical calculations from NASA JPL and lunar-calendar references from the Hong Kong Observatory. Solar terms and the four pillars accompany the record when available. That context is distinct from the information used to form the lines.

If you are curious about the details, see the [casting and technical reference](docs/casting-reference.md).

## 🪙 Give It a Try

**[Try it online — 不懂就問](https://cctsao1008.github.io/trng-iching/web/)**

Cast a hexagram directly in your browser, without installing Python. You can read the result and export its casting record for later study.

Alternatively, with Python installed, clone the repository and install its dependencies:

```powershell
git clone https://github.com/cctsao1008/trng-iching.git
cd trng-iching
py -m pip install -r .\requirements.txt
```

Choose one of the following commands, in the same order as the three methods above:

```powershell
py .\main.py cast --method mph --view human --text           # Myriad Phenomena
py .\main.py cast --method quantum --view human --text       # Quantum
py .\main.py cast --method heaven-earth --view human --text  # Heaven and Earth
```

In the local CLI, Quantum is also available simply as `py .\main.py cast --view human --text`. Quantum and Heaven and Earth use [TRNG.info](https://trng.info/) by default; add `--source lfdr.de` to use [LfD QRNG](https://lfdr.de/QRNG/) instead. Neither provider requires an API key. Myriad Phenomena does not use a quantum provider.

### What does a cast look like?

The command below uses live observations. The following fixed, illustrative output (升之泰) shows the format only; its hexagram, observation values and example timestamps are synthetic and are not a claim about an actual observation record or the result of running the command:

```powershell
py .\main.py cast --method mph --view human --text
```

```text
Myriad Phenomena Hexagram / 萬象卦

Primary  46: 地風升
Relating 11: 地天泰

   PRIMARY            RELATING
6  ---- ----          ---- ----
5  ---- ----          ---- ----
4  ---- ----          ---- ----
3  ---------          ---------
2  ---------          ---------
1  ---- ----  *       ---------

* 初六 動：老陰變陽

Domain Observations / 萬象觀測
Statistics of three 30-minute means
Trend: signs of the two successive changes, from the exact inputs

6  Solar-wind magnetic field (太陽風磁場)
   Values      : 6.82 -> 6.45 -> 6.12 nT
   Min/Avg/Max : 6.12 / 6.46333 / 6.82 nT
   Trend       : - -

5  Solar-wind thermal pressure (太陽風熱壓力)
   Values      : 0.0061234 -> 0.0054871 -> 0.0049026 nPa
   Min/Avg/Max : 0.0049026 / 0.00550437 / 0.0061234 nPa
   Trend       : - -

4  Cosmic rays (宇宙射線)
   Values      : 101.462 -> 100.873 -> 99.951 counts/s
   Min/Avg/Max : 99.951 / 100.762 / 101.462 counts/s
   Trend       : - -

3  Geomagnetic field (地磁)
   Values      : 51987.4 -> 51990.1 -> 51993.6 nT
   Min/Avg/Max : 51987.4 / 51990.4 / 51993.6 nT
   Trend       : + +

2  Tidal gravity (日月差分引力)
   Values      : -84.3127 -> -71.0465 -> -55.8812 microGal
   Min/Avg/Max : -84.3127 / -70.4135 / -55.8812 microGal
   Trend       : + +

1  Ocean water level (海洋水位)
   Values      : 1180.2 -> 1046.5 -> 1102.8 mm
   Min/Avg/Max : 1046.5 / 1109.83 / 1180.2 mm
   Trend       : - +

Calendar / 天地曆象
Gregorian    : 2026-11-30 (Monday)
Lunar        : 丙午年十月廿二
UTC Time     : 2026-11-29 16:44:13 (UTC+00:00)
Local Time   : 2026-11-30 00:44:13 (UTC+08:00)
Solar term   : 小雪
Four pillars : 丙午 己亥 戊申 壬子
Observation  : 2026-11-29T14:30:00.000000Z to 2026-11-29T16:00:00.000000Z (UTC labels)

Classical Text / 周易
本卦 46 升：元亨，用見大人，勿恤，南征吉。
    彖：柔以時升，巽而順，剛中而應，是以大亨。用見大人，勿恤；有慶也。南征吉，志行也。
    象：地中生木，升；君子以順德，積小以高大。
初六：允升，大吉。
    象：允升大吉，上合志也。
之卦 11 泰：小往大來，吉亨。
    彖：泰，小往大來，吉亨。則是天地交而萬物通也，上下交而其志同也。內陽而外陰，內健而外順，內君子而外小人，君子道長，小人道消也。
    象：天地交，泰；后以財成天地之道，輔相天地之宜，以左右民。
出處：維基文庫《周易》
  升 https://zh.wikisource.org/w/index.php?title=周易/升&oldid=10646879
  泰 https://zh.wikisource.org/w/index.php?title=周易/泰&oldid=2106138

Casting Record / 起卦紀錄
方式：萬象卦（六個自然觀測領域，見觀測資料）
成爻：R-Trend（實驗性）
```

The six lines are read from the bottom upward. The primary hexagram is the original configuration; marked moving lines change to form the relating hexagram. When no lines move, only the primary hexagram is shown. For Myriad Phenomena and Heaven and Earth, a Domain Observations section follows the hexagram: for each line (6 to 1) it names the observation domain and shows the three casting inputs in chronological order, their minimum, average and maximum on one row, and the two trend signs that formed the line. These summarize only the three inputs, not every raw sample in the window. The Heaven and Earth quantum line has no observation statistics, and a saved compact record without retained inputs shows the domains without numbers. The Casting Record names the method and its input (for Quantum, the randomness provider and sample).

These are the most useful output options:

| Option | What it does |
| --- | --- |
| Omit `--view human --text` | JSON for further study or sharing |
| `--view human` | Hexagrams without classical passages |
| `--view human --text` | Hexagrams with classical passages and their 彖/象 commentary |
| `--view human --traditions` | Adds Interpretation References: passages selected by Zhu Xi's 考變占, Meihua mutual and body/use trigrams, and a Najia chart (lookups only, no judgment) |
| `--traditions najia` | Only the named sections (`bianzhan`, `meihua`, `najia`; one or more) |
| `--source-details` | With `--traditions`: the work, chapter and printed page behind each reference |
| `--audit` | Include additional source and calculation details |
| `--json-out <new-file>` | Save the formed casting record without overwriting an existing file |

Saved records can be viewed without casting again: `py .\main.py view --input cast.json --text`.

If the required input is unavailable or indeterminate, a cast may not form. We leave that result as it is rather than filling in missing observations or automatically trying again. Casting records are not saved unless requested.

> 不求卦異，但求象真。  
> Seek fidelity to the observed pattern, not a different hexagram.

More commands, replay compatibility and diagnostics are in the [technical reference](docs/casting-reference.md).

## 🪷 Beyond the Hexagram

Getting a hexagram is only the beginning. What we do with it is a separate question.

The local [Zhouyi text](data/zhouyi.json) includes the judgments, line statements, Tuan, Greater and Lesser Image, and Wenyan. It comes from Chinese Wikisource, with later corrections and a limited comparison across editions. The additional reference texts — [Xici (繫辭傳)](data/xici.json), [Shuogua (說卦傳)](data/shuogua.json), [Xugua (序卦傳)](data/xugua.json), and [Zagua (雜卦傳)](data/zagua.json) — together with the commentaries in the Zhouyi corpus, provide textual coverage of the received Ten Wings for study. They are reference transcriptions, not a critical edition. The [source and attribution notes](data/LICENSE.md) explain the details.

As part of our own reading, we have also put together an [interpretation methodology](docs/interpretation-methodology.md), drawing on classical texts, historical cases and related studies. It is a way to organize our thinking, not a rule that everyone has to follow. The [practical guide](docs/interpretation-guide.md) helps apply it, and the [research reference index](docs/interpretation-reference.md) points to the underlying materials.

You can read the hexagram yourself, or, where source-use terms permit, share the JSON or Human View with an AI assistant along with the question you have in mind. The assistant can help bring the texts, circumstances and research together. There is no AI connection or automatic interpretation in the casting code.

Whether a hexagram can tell us anything about the future remains an open question for this research. What we can do is look at the result, think about it, and make our own decisions.

> 問天，觀象，思己。

## 🧩 How It Works

Here is how the observations, casting records, classical texts and reflection fit together.

```mermaid
---
config:
  layout: elk
  flowchart:
    curve: stepAfter
---
flowchart TD
    F["<div style='width:140px;height:42px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center'><span>萬象卦</span><span>Myriad Phenomena</span></div>"] --> H
    M["<div style='width:140px;height:42px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center'><span>量子卦</span><span>Quantum</span></div>"] --> H
    E["<div style='width:140px;height:42px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center'><span>天地卦</span><span>Heaven and Earth</span></div>"] --> H
    T["<div style='width:140px;height:42px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center'><span>Time context</span><span>JPL / HKO</span></div>"] --> R

    H["<div style='width:185px;height:42px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center'><span>Form the hexagram</span></div>"] --> R["<div style='width:185px;height:42px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center'><span>Casting record</span></div>"]

    R --> J["<div style='width:185px;height:42px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center'><span>JSON</span></div>"]
    R --> V["<div style='width:185px;height:42px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center'><span>Human View</span><span>Optional Zhouyi text</span></div>"]
    S["<div style='width:185px;height:42px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center'><span>Question, classical</span><span>texts and research</span></div>"]

    J -.-> I
    V -.-> I
    S --> I

    I["<div style='width:185px;height:42px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center'><span>Human / external AI</span><span>interpretation</span></div>"] --> O["<div style='width:185px;height:42px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center'><span>Reflection and</span><span>personal choice</span></div>"]

    classDef randomness fill:#e8f1fa,stroke:#4786c6,color:#173b60
    classDef science fill:#e5f3ed,stroke:#468e78,color:#194c3c
    classDef record fill:#f0f0f0,stroke:#888,color:#333
    classDef references fill:#faf1df,stroke:#b58b4b,color:#604414
    classDef reflection fill:#f0eaf8,stroke:#8c72b5,color:#49336e

    class M randomness
    class F,E,T science
    class H,R,J,V record
    class S references
    class I,O reflection
```

The casting code and interpretation are separate. A record can be examined or shared without casting again, and the question itself is not sent to the randomness provider.

For deeper details, see the [casting and technical reference](docs/casting-reference.md), [maintenance notes](docs/maintenance.md), [interpretation research](docs/interpretation-reference.md), [research discussions](https://github.com/cctsao1008/trng-iching/issues) and [collaboration guidelines](AGENTS.md). The observation-based methods are research implementations; source-use conditions and limitations are documented in the technical reference.

---

<p align="center">
  乾坤萬象化陰陽，<br>
  五行取象演玄章。<br>
  格物求真參易理，<br>
  觀時察變悟行藏。
</p>
