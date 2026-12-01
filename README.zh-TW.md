# Hexagram Casting

[English](README.md) · [繁體中文](README.zh-TW.md)

> **觀象，察變，求真，思己。**

## 🌱 關於這個專案

我們每天都在面對變化，有些事情可以預料，有些則無法掌握。

這個專案源於一個簡單的想法：如果把量子隨機性、我們能觀察到的自然變化，以及《周易》的卦象結合起來，會是什麼樣子？

從最初的量子亂數起卦，到後來嘗試透過天地自然與人類活動的變化形成卦象，我們也開始閱讀古典經文、歷史文獻與相關研究，試著理解卦象，以及古人如何看待變化。

程式負責起卦，研究與閱讀則不止於起卦。我們不一定能從卦象中找到答案，但或許能從中得到一些不同的想法，重新看看自己正在面對的問題。

<p align="center">
  觀天地之變，探萬物之理，悟自身之道。
</p>

## ☯️ 三種起卦方式

目前有三種方式可以探索這個想法。它們從不同的資訊出發，最後都以六爻卦象呈現。

| 方法 | 使用的資訊 |
| --- | --- |
| **萬&#8288;象&#8288;卦&nbsp;（Myriad&nbsp;Phenomena）** | 從海洋水位到太陽風等六種自然物理量，以其變化形成六爻，不使用量子亂數。 |
| **量&#8288;子&#8288;卦&nbsp;（Quantum）** | 以量子亂數配合傳統揲蓍法的理想爻值機率形成卦象，也是預設的起卦方式。 |
| **天&#8288;地&#8288;卦&nbsp;（Heaven&nbsp;and&nbsp;Earth）** | 以五行為靈感，結合五種自然及人類活動的觀測，再加上一條量子上爻。 |

萬象卦與天地卦是我們嘗試呈現變化的實驗性方法，並非對傳統占筮規則的定論。三種方法皆已實作。

我們也記錄起卦的時刻，使用 NASA JPL 的天文計算及香港天文台的農曆參考資料，並在資料可用時附上節氣與四柱干支。這些時間背景與實際用於成爻的資訊是不同的。

如果想知道背後的設計與計算方式，可以看看[起卦與技術參考](docs/casting-reference.zh-TW.md)。

## 🪙 試著起一卦

安裝 Python 後，下載專案並安裝所需套件：

```powershell
git clone https://github.com/cctsao1008/trng-iching.git
cd trng-iching
py -m pip install -r .\requirements.txt
```

以下三行分別對應萬象卦、量子卦與天地卦，選擇其中一種執行即可：

```powershell
py .\main.py cast --method mph --view human --text           # 萬象卦
py .\main.py cast --method quantum --view human --text       # 量子卦
py .\main.py cast --method heaven-earth --view human --text  # 天地卦
```

量子卦也可以直接使用 `py .\main.py cast --view human --text`。量子卦與天地卦預設使用 [TRNG.info](https://trng.info/)，加上 `--source lfdr.de` 則可改用 [LfD QRNG](https://lfdr.de/QRNG/)。兩個來源都不需要 API Key。萬象卦不使用量子亂數來源。

### 起卦結果是什麼樣子？

下列指令使用即時觀測。其後為固定的升之泰排版示意，卦象、觀測數值及示例時間皆為示意資料，不代表實際觀測紀錄，也不代表執行指令必然得到此卦：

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

* Line 1: Old Yin -> Yang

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
Source: Chinese Wikisource / 周易
  升: https://zh.wikisource.org/w/index.php?title=%E5%91%A8%E6%98%93%2F%E5%8D%87&oldid=10646879
  泰: https://zh.wikisource.org/w/index.php?title=%E5%91%A8%E6%98%93%2F%E6%B3%B0&oldid=2106138

Casting Record / 起卦紀錄
Source         : six natural physical domains
Line formation : R-Trend (experimental)
Mode           : live_myriad_phenomena_cast
Status         : complete
Reference time : UTC Time above = Myriad Phenomena request anchor
```

六爻由下往上讀。本卦是原有的卦象，標記的動爻改變後形成之卦。沒有動爻時，只會顯示本卦。萬象卦與天地卦會在卦象之後列出觀測區塊（Domain Observations），由第六爻至初爻標示各爻的觀測領域，並列出依時間順序的三個成爻輸入值、同列的最小值／平均值／最大值，以及形成該爻的兩個趨勢符號。這些數字只統計三個成爻輸入值，不是觀測時窗內全部原始資料。天地卦的量子上爻沒有觀測統計；未保留輸入值的精簡紀錄只列出領域，不顯示數字。量子卦則在起卦紀錄區塊顯示亂數來源。

實際起卦時，可以依需要選擇輸出方式：

| 選項 | 用途 |
| --- | --- |
| 省略 `--view human --text` | 輸出 JSON，供後續研究或分享 |
| `--view human` | 顯示卦象，不附經文 |
| `--view human --text` | 顯示卦象與經文，並附彖、象傳 |
| `--view human --traditions` | 加上解卦參考：朱熹考變占所取經文、梅花易數互卦與體用、納甲排盤（僅查表推導，不作判斷） |
| `--traditions najia` | 只顯示指定段落（`bianzhan`、`meihua`、`najia`，可列多個） |
| `--source-details` | 搭配 `--text` 或 `--traditions`：來源 ID 及完整文獻出處（版本、位置、引文段落） |
| `--audit` | 提供更多來源與計算細節 |
| `--json-out <new-file>` | 儲存已成卦紀錄，不覆寫既有檔案 |

已儲存的紀錄可以用 `py .\main.py view --input cast.json --text` 再次查看，不必重新起卦。

當必要資料不足或無法判定時，有可能不成卦。我們選擇保留這個結果，而不是補上缺失的觀測值或自動重抽。除非明確要求，程式不會儲存起卦紀錄。

> 不求卦異，但求象真。

更多指令、歷史紀錄重播及問題排查，請參考[起卦與技術參考](docs/casting-reference.zh-TW.md)。

## 🪷 起卦之後

得到卦象只是開始。接下來怎麼理解它，是另一件值得思考的事。

本機的[《周易》經文資料](data/zhouyi.json)收錄卦辭、爻辭、彖傳、大象、小象與文言。經文以中文維基文庫為基礎，後續也做了部分修訂及跨版本比對，詳細情況記錄在[來源與授權說明](data/LICENSE.md)。

閱讀古典經傳、歷史筮例及相關研究的過程中，我們整理了一份[解卦方法論](docs/interpretation-methodology.zh-TW.md)，幫助自己理清思路，而不是規定大家應該如何解卦。實際解卦可參考[應用指引](docs/interpretation-guide.zh-TW.md)，相關資料可以從[解卦研究知識庫索引](docs/interpretation-reference.md)找到。

你可以自行閱讀卦象，也可以在來源使用條款允許的情況下，將 JSON 或 Human View 與心中的問題一起提供給 AI 助理，參考經文、研究資料及當下的處境來思考。起卦程式本身不連接 AI，也不會自動解卦。

至於卦象能不能告訴我們未來會發生什麼，目前仍沒有得到驗證的答案。我們可以觀其所得、想想其中的意義，最後仍由自己作出判斷。

> 問天，觀象，思己。

## 🧩 它是如何運作的

下面這張圖呈現自然觀測、起卦紀錄、古典經文及解卦思考之間的關係。

```mermaid
---
config:
  layout: elk
  flowchart:
    curve: stepAfter
---
flowchart TD
    F["<div style='width:140px;height:42px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center'><span>萬象卦</span><span>自然觀測</span></div>"] --> H
    M["<div style='width:140px;height:42px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center'><span>量子卦</span><span>量子亂數</span></div>"] --> H
    E["<div style='width:140px;height:42px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center'><span>天地卦</span><span>五行與量子</span></div>"] --> H
    T["<div style='width:140px;height:42px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center'><span>時間與曆象</span><span>JPL / HKO</span></div>"] --> R

    H["<div style='width:185px;height:42px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center'><span>形成卦象</span></div>"] --> R["<div style='width:185px;height:42px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center'><span>起卦紀錄</span></div>"]

    R --> J["<div style='width:185px;height:42px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center'><span>JSON</span></div>"]
    R --> V["<div style='width:185px;height:42px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center'><span>Human View</span><span>可附周易經文</span></div>"]
    S["<div style='width:185px;height:42px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center'><span>占問、經傳</span><span>與研究資料</span></div>"]

    J -.-> I
    V -.-> I
    S --> I

    I["<div style='width:185px;height:42px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center'><span>人或外部 AI</span><span>解卦</span></div>"] --> O["<div style='width:185px;height:42px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center'><span>反思與</span><span>自主選擇</span></div>"]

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

起卦與解卦彼此獨立。已有的卦象可以再次查看或分享，不必重新起卦；心中所問的事也不會傳送給亂數供應者。

想進一步了解，可參考[起卦與技術參考](docs/casting-reference.zh-TW.md)、[維護說明](MAINTENANCE.md)、[解卦研究索引](docs/interpretation-reference.md)、[研究討論](https://github.com/cctsao1008/trng-iching/issues)及[協作準則](AGENTS.md)。觀測型卦法屬於研究實作，資料來源使用條件與限制詳見技術參考。

---

<p align="center">
  乾坤萬象化陰陽，<br>
  五行取象演玄章。<br>
  格物求真參易理，<br>
  觀時察變悟行藏。
</p>
