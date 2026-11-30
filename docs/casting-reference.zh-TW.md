# 起卦與技術參考

[English](casting-reference.md) · [回到 README](../README.zh-TW.md)

本文件保留從 README 移出的詳細使用方式、計算原理、資料來源、模型限制及軟體架構。它是技術查閱文件，不是易學教材。原研究及程式規格不因文件重整而改變。

| 術語 | 意義 |
| --- | --- |
| QRNG | Quantum Random Number Generator，量子亂數產生器 |
| R-Trend | 依三筆依序觀測值的兩段差值符號成爻 |
| MPH | Myriad Phenomena（萬象卦），CLI 方法名 `mph` |
| 原生時間標籤（native label） | 來源或固定模型標示的觀測時刻，非接收或正式發布時刻 |
| IID | 獨立同分布；理論基準的假設 |

## 1. 快速開始

安裝 Python 相依套件：

```powershell
git clone https://github.com/cctsao1008/trng-iching.git
cd trng-iching
py -m pip install -r .\requirements.txt
```

預設起卦方法為量子卦。可選擇任一亂數來源，或明確指定天地卦（`--method heaven-earth`）及萬象卦（`--method mph`）。

### 量子卦指令

**[TRNG.info](https://trng.info/) — 預設來源**

```powershell
py .\main.py cast --view human --text
```

**[LfD QRNG](https://lfdr.de/QRNG/) — 替代來源**

```powershell
py .\main.py cast --source lfdr.de --view human --text
```

### 天地卦指令

```powershell
py .\main.py cast --method heaven-earth --source lfdr.de --view human --text
```

### 萬象卦指令

```powershell
py .\main.py cast --method mph --view human --text
```

<a id="輸出選項"></a>

## 2. 輸出選項

以下為即時起卦指令（預設量子卦；`--method heaven-earth` 為天地卦，`--method mph` 為不使用量子亂數的萬象卦）：

| 指令（接在 `py .\main.py` 後） | 顯示內容 | 建議用途 |
| --- | --- | --- |
| `cast` | JSON | 提供 ChatGPT 或其他 AI 助理依卦問事，亦可供軟體使用 |
| `cast --audit` | 含來源與計算細節的完整 JSON | 檢視亂數來源及起卦計算 |
| `cast --view human` | 卦象 | 快速閱讀本卦及之卦 |
| `cast --view human --text` | 卦象與經文 | 自我反思與傳統解卦 |
| `cast --audit --view human --text` | 完整 JSON、卦象及經文 | 具有完整來源資訊及經文參考的 AI 輔助研究 |

量子卦與天地卦的即時指令可加入 `--source trng.info` 或 `--source lfdr.de` 選擇亂數來源，預設 TRNG.info。萬象卦不接受 `--source`。

每次即時起卦指令只嘗試成卦一次，所得卦象不必與先前不同。使用前確認結果完整，不要為了繞過失敗而重新起卦。`--view summary` 為天地卦的診斷選項，不能與 Audit 或檔案輸出合併使用。

如需儲存檔案，可選擇加入 `--json-out <new-file>`，不會覆寫既有檔案。若卦已形成但 Human View 呈現失敗，既有 JSON 會輸出至 stdout，錯誤則輸出至 stderr，不會重新起卦。已明確儲存的紀錄可透過 `py .\main.py view --input cast.json --text` 再次顯示，無須重新起卦。

<a id="依卦問事"></a>

## 3. 依卦問事

在適用來源條款允許分享的情況下，可將所得 JSON 或 Human View 與解卦應用指引交給人或 AI 助理，在同一輪或後續問事，亦可觀象而思。AI 可結合卦象、經文與當下處境進行解讀；Human View 則可提供相關經文作為參考。實際解卦流程、範例及選用 AI 提示詞見[解卦應用指引](interpretation-guide.zh-TW.md)。

解卦在應用程式之外進行。起卦工具不內建 AI 連線、卦象與現代事件的固定映射規則，或自動判斷機制。

更多技術選項請參考 `py .\main.py --help` 或 `py .\main.py cast --help`。

## 4. 三種起卦方法

| 框架 | 方法 | 狀態 |
| --- | --- | --- |
| **量子卦**<br>Quantum | 量子真亂數與揲蓍法的理想爻值機率。 | 已實作 |
| **天地卦**<br>Heaven and Earth | 五行資訊觀測結合量子爻。 | 實驗版即時起卦 |
| **萬象卦**<br>Myriad Phenomena | 自然物理現象的狀態、變化與關係。 | 實驗版即時起卦；不使用量子亂數 |

萬象卦觀萬物之象、察自然之變，以六種自然物理觀測形成卦象。天地卦則以五行觀測、人事活動與量子隨機性相參，取「**天無定象，地有其形；人在其間，萬物相參。**」之意。量子上爻象徵不確定性與可能性，並非古典天道與量子物理的科學等價關係。三種方法均可於同一套程式中執行，象徵映射不代表已驗證的預測能力。詳見[萬象研究 #3](https://github.com/cctsao1008/trng-iching/issues/3)、[天地研究 #4](https://github.com/cctsao1008/trng-iching/issues/4)與[程式整合 #5](https://github.com/cctsao1008/trng-iching/issues/5)，以及[萬象卦整合 #6](https://github.com/cctsao1008/trng-iching/issues/6)。

格點及來源 ID 依固定的 [method_profiles.py](../method_profiles.py)，不等同資料正式發布或精度保證。

### 量子卦（Quantum）

| 欄位 | 規格 |
| --- | --- |
| 輸入及來源 | 24-bit 量子亂數；TRNG.info 或 LfD QRNG |
| 爻序及轉換 | 六組 4-bit 值，由下而上直接成爻 |
| 時間錨點 | 客戶端收到亂數的時間 |
| 指令及限制 | 預設或 `--method quantum`；接受 `--source`、`--hex`、`--at`；無自動重試或備援 |

**量子亂數。** [TRNG.info](https://trng.info/)（預設）或 [LfD QRNG](https://lfdr.de/QRNG/) 為每次即時起卦提供一份物理亂數樣本。兩個供應者均表示其熵源來自量子光學硬體。使用者在起卦前選定一個來源，不混合樣本。 兩個量子亂數來源均不需要 API Key。請求失敗即停止，不會自動切換至其他來源。

三個位元組的全部 24 bits 依 MSB-first 分為六組 4-bit 值（0–15）。量子卦由下至上直接成爻：0 → 6，1–5 → 7，6–12 → 8，13–15 → 9。

此映射符合揲蓍法的理想爻值機率，而非模擬實體揲蓍程序。不使用偽亂數備援或自動重試。

### 天地卦（Heaven and Earth）

| 欄位 | 規格 |
| --- | --- |
| 輸入及來源 | 五行觀測及一次 24-bit 量子亂數 |
| 爻序及轉換 | 水、土、木、火、金依 R-Trend；上爻為 XOR 折疊量子值 |
| 時間錨點 | 共同觀測請求錨點 |
| 指令及限制 | `--method heaven-earth`、`--source`；不接受 `--hex`、`--at`；專用 `--view summary`；已整合；來源使用授權及各領域正式發布條件尚待審查 |

| 爻位 | 領域 | 來源規格 ID | 原生格點 |
| --- | --- | --- | --- |
| 1 | 水 | 9414290:MLLW | 6 分鐘 |
| 2 | 土 | M01:SF:DE440s | 6 分鐘 |
| 3 | 木 | TWSE:MFI94U+TAIFEX:TX | 排定現貨／夜盤 |
| 4 | 火 | D02:SOLAR1 | 1 分鐘 |
| 5 | 金 | D03:SOLAR1 | 1 分鐘 |
| 6 | 量子 | TRNG.info / lfdr.de | 不適用 |

**天地卦（五行與量子）。** 六爻由下而上依序為水（NOAA 實測水位）、土（JPL 日月在固定模型位置的徑向差分引力）、木（TWSE 加權股價報酬指數與 TAIFEX 台指期已完成夜盤合成值）、火（NOAA 質子熱壓）、金（NOAA 太陽風磁場強度）、量子。

此 `mph-line-order-v2` 排列將地球端觀測及人類活動置於下卦，太陽風觀測及量子隨機性置於上卦，屬象徵設計，並非因果或古典定論。紀錄明確標示 `heaven_earth.line_order_version` 與 `heaven_earth.domains_bottom_to_top`，內部映射識別碼 `mph-line-order-v2` 維持不變。

觀測取得順序及爻值轉換規則不變。前五爻分別使用原生時間格點或已完成現貨／夜盤的三個排定觀測值，依第 5 節 R-Trend 規則成爻。零差值或不合格端點即停止起卦，不插值、不替換來源、不重抽。五行通過預檢後才取得一次量子亂數。

天地卦在五行觀測通過驗證後，將六組值 XOR 折疊為一組 4-bit 值形成上爻，使用相同映射。每一個輸入位元都參與運算；在輸入位元獨立均勻的假設下，XOR 結果為均勻的 4-bit 值，但並非在單一 4-bit 值中保留全部 24-bit 熵。

來源標示、觀測時間與客戶端接收時間不等於資料最終發布狀態或硬體生成時間。

與量子卦共用 JSON、Human View、經文、Audit 及選用的檔案輸出介面（見第 2 節）。`--view summary` 是取得流程的去識別化診斷，會重新起卦；指定顯示方式時亦可加入 `--audit`，診斷輸出至 stderr。

木行使用 TWSE 加權股價報酬指數及 TAIFEX 台指期已完成夜盤行情，不需 API Key。夜盤合成值＝現貨指數 × 同契約夜盤最後成交價／日盤最後成交價；取最近三個已完成的排定觀測點。來源：[證交所](https://data.gov.tw/dataset/11871)、[期交所](https://data.gov.tw/dataset/11319)。

### 萬象卦（Myriad Phenomena）

| 欄位 | 規格 |
| --- | --- |
| 輸入及來源 | 六種自然物理觀測；無 QRNG |
| 爻序及轉換 | 六個領域各比較三個 30 分鐘原生時間標籤區間平均值，依 R-Trend 成爻 |
| 時間錨點 | 觀測請求錨點；三個固定 UTC 區間截止於請求前至少 30 分鐘的半小時整點 |
| 指令及限制 | `--method mph`；不接受 `--source`、`--hex`、`--at`、`--view summary`；限非商業實驗研究 |

| 爻位 | 領域 | 來源規格 ID | 原生格點 |
| --- | --- | --- | --- |
| 1 | 海洋水位 | 9414290:MLLW | 6 分鐘 |
| 2 | 日月差分引力 | M01:SF:DE440s | 6 分鐘 |
| 3 | 地磁 | INTERMAGNET:BOU:BOUF | 1 分鐘 |
| 4 | 宇宙射線（中子率） | NMDB:OULU:original:MCORR_E | 1 分鐘 |
| 5 | 太陽風熱壓力 | D02:SOLAR1 | 1 分鐘 |
| 6 | 太陽風磁場 | D03:SOLAR1 | 1 分鐘 |

地磁來源為 INTERMAGNET/BGS 提供的 USGS BOUF 一分鐘觀測。

必要資料完整且有效、兩次變化均非零才成卦，否則無卦（結束碼 3）。不補資料、不重抽，不宣稱具有經校準的誤差界限。


## 5. 陰陽、成爻規則及機率

| 爻 | 符號 |
| :--- | :---: |
| 陽爻 | <img src="../assets/yang.svg" width="144" alt="陽爻"> |
| 陰爻 | <img src="../assets/yin.svg" width="144" alt="陰爻"> |

六爻由下而上排列而成一卦，上下兩個三爻卦共同構成陰陽的六十四種組合之一。

傳統起卦區分四種爻態：

| 爻值 | 性質 | 起卦意義 |
| --- | --- | --- |
| 6 — 老陰 | Old yin | 陰變陽 |
| 7 — 少陽 | Young yang | 陽不變 |
| 8 — 少陰 | Young yin | 陰不變 |
| 9 — 老陽 | Old yang | 陽變陰 |

**本卦（Primary Hexagram）**呈現原始卦象，動爻標示其中發生變化的部分。動爻轉換後形成**之卦（Relating Hexagram）**。

兩卦之間的關係提供觀察變化的空間，但並不必然預示特定的未來。

### 由觀測趨勢成爻（R-Trend）

萬象卦的六條觀測爻與天地卦的五條觀測爻皆不擲銅錢。每個觀測領域依序提供三筆觀測值 *a*、*b*、*c*，依兩次變化的正負號決定爻值。任一變化恰為零時，該領域無法成爻，本次不成卦。

| b − a | c − b | 形態 | 爻值 |
| --- | --- | --- | --- |
| 上升 | 上升 | 持續上升 | 7 — 少陽 |
| 上升 | 下降 | 峰 | 9 — 老陽 |
| 下降 | 上升 | 谷 | 6 — 老陰 |
| 下降 | 下降 | 持續下降 | 8 — 少陰 |

此分布與量子爻的揲蓍機率映射不同乃刻意設計，觀測趨勢並未調整為貼近起卦機率。以下理論分布假設三筆觀測值獨立同分布（IID）、連續且無相等值，因此 *a*、*b*、*c* 的六種大小順序機率相同。峰與谷各涵蓋六種順序中的兩種，持續上升或下降各涵蓋一種。

量子爻一欄採用的機率，是依朱熹重建的大衍筮法（《周易本義·筮儀》、《易學啟蒙·明蓍策》）推得的常用數值。〈繫辭〉論「大衍之數」並未規定每一步的計數細節；這套規則是宋代的重建，機率則是依此重建所做的現代計算。其他歷史上的重建方式不在此評估。4 位元編碼重現這組機率，並不模擬實際揲蓍的操作。

| 爻值 | R-Trend（IID） | 量子爻（揲蓍機率） |
| --- | --- | --- |
| 6 — 老陰 | 1/3 ≈ 33.3% | 1/16 = 6.25% |
| 7 — 少陽 | 1/6 ≈ 16.7% | 5/16 = 31.25% |
| 8 — 少陰 | 1/6 ≈ 16.7% | 7/16 = 43.75% |
| 9 — 老陽 | 1/3 ≈ 33.3% | 3/16 = 18.75% |
| 動爻（6 或 9） | 2/3 ≈ 66.7% | 1/4 = 25% |

若再假設一卦六爻彼此獨立，每卦的動爻比例為：

| 方法 | 動爻期望數 | 無動爻機率 |
| --- | --- | --- |
| 量子卦（6 條揲蓍機率爻） | 1.5 | (3/4)⁶ ≈ 17.8% |
| 天地卦（5 條 R-Trend 爻 + 1 條揲蓍機率量子爻） | 43/12 ≈ 3.58 | 1/324 ≈ 0.31% |
| 萬象卦（6 條 R-Trend 爻） | 4 | (1/3)⁶ = 1/729 ≈ 0.14% |

在理想且各輸入獨立的假設下，三種方法的本卦皆在六十四卦上均勻分布（每爻陽的機率為 1/2）。量子之爻為陽的機率（6 或 7）為 3/8，R-Trend 之爻為陽的機率則為 1/2。因此量子卦及天地卦的之卦不再均勻；萬象卦在其 IID 理論基準下仍均勻。動爻機率與期望動爻數和原三銅錢映射相同。

**IID 假設的限制。** 以上數字是理想化模型的基準，並非即時資料來源的實測頻率。

| 限制 | 影響 | 解讀注意事項 |
| --- | --- | --- |
| 時間相依 | 部分物理量序列可能平滑或具自相關，連續觀測值不可交換 | 理論機率未必成立，各爻比例如何偏移視序列而定；見下方例子 |
| 區塊平均 | 萬象卦的 30 分鐘區塊平均可能降低區塊內短期波動 | 平均不必然造成相鄰區塊相關，是否相關取決於原始序列 |
| 解析度與相等值 | 有限解析度（如毫米、counts/s）可能造成零差值、無法成爻 | 實際成卦分布須以可成爻為條件，不能直接套用理論表 |
| 領域間相依 | 太陽風磁場與熱壓力、地磁及宇宙射線通量在物理上部分耦合 | 各爻未必獨立，動爻數及卦象均勻分布未必成立 |
| 預測效力 | 觀測到爻值的對應屬象徵性對應 | 不因此建立預測有效性 |

例如，若兩段增量 b − a 與 c − b 的正負號彼此獨立、正負機率對稱且不為零（如理想化的對稱隨機漫步），四種爻值各為 1/4，動爻占一半。在三筆觀測所涵蓋的期間內平滑且大致單調的區段，較容易形成少陽（7）或少陰（8）。

## 6. 起卦時間、天文與曆法

每一卦形成於特定時刻；此時刻可作為後續思考與解讀的背景。

本專案記錄起卦時間、節氣、農曆日期及四柱干支。量子卦使用客戶端收到亂數的時間；天地卦與萬象卦使用各自的觀測請求時間錨點。曆法背景與經文不改變已形成的卦象。

四柱以 UTC+08:00 民用時間計算。日柱於 00:00 換日；時柱採兩小時一個時辰，且子時（23:00–00:59）保持連續：晚子時（23:00–23:59）的時干取自次日日干，與午夜後的早子時相同。Convention 識別碼為 `four_pillars_solar_jie_midnight_late_zi_next_day_stem_utc_plus_8_v2`，Audit 輸出另含 `hour_stem_day`，即時干所依據的日柱。先前以 `..._v1` 識別碼儲存的紀錄，在 23:00–23:59 使用當日日干，因此該時段的時柱不同。

**天文與曆法。** 使用 [NASA JPL DE440s](https://ssd.jpl.nasa.gov/) 與 [Skyfield](https://rhodesmill.org/skyfield/) 進行天文計算，並採用[香港天文台](https://www.hko.gov.hk/en/gts/time/conversion1_text.htm)的官方農曆資料。

本機月首索引收錄 1901 至 2100 年共 200 年官方西曆年度資料，包含 2,474 筆農曆月首及 73 個閏月。離線農曆查詢支援 1901-01-20 至 2100-12-31（含首尾，UTC+08 民用日期）；1901-01-01 至 1901-01-19 因前一農曆月首不在索引內，暫不支援。

四柱干支以立春、十二個節氣中的「節」及 UTC+08 民用時間為計算依據，以午夜為日界，不進行真太陽時修正。

量子卦使用客戶端收到亂數的時刻，而非供應者未提供的硬體量測時間。天地卦以共同觀測錨點計算曆象，並與土行觀測共用本機的固定星曆 Session。

## 7. 紀錄、重播與無卦

**透明且可追溯的結果。** 量子卦及天地卦採 JSON Schema 0.5.0（含 `randomness.line_method`），萬象卦維持 0.4.0，記錄亂數輸入、六爻、卦象及時間背景。選用 Audit 輸出可取得額外的計算與來源細節。所問之事不會傳送給亂數服務，天地卦另記錄選定端點的來源證據，以及量子亂數僅用於上爻的資訊。本機經文與曆法參照不決定爻值。來源使用授權及發布條件與起卦成功與否分開管理，選定端點證據並非原始來源回應或完整歷史資料的獨立認證。

過去的起卦紀錄可以保留六爻與時間，卻無法完整保留當時的處境。

**每次起卦，觀其所得，解讀不設限。**

起卦前先選定來源。卦象既成，便接受其原貌。

**不求卦異，但求象真。**

相同的完整合格輸入與固定模型，必得相同六爻、本卦及之卦；不同輸入亦可能形成相同卦象。量子卦及天地卦的完整輸入包含各自使用的量子位元；僅五行觀測相同，不代表天地卦完整輸入相同。

各方法均允許獨立 Process 重複使用觀測資料及形成相同卦象。不設定冷卻時間、不強制觀測更新、不依觀測時間去重、不自動重抽；各模型的資料品質、時間支援範圍及時效性要求仍須符合。同一 Process 既已成卦，不得以相同起卦時間另行成卦，跨方法亦同。無卦不占用起卦時間；既有紀錄呈現及固定參考輸入的驗證不屬於新的即時成卦。此保護僅存在於 Process 記憶體，不持久化。

研究區間可以重疊，但須揭露重疊程度，不得將重疊資料宣稱為獨立驗證。各研究規格原訂的訓練與評估隔離、校準凍結條件仍保留。

除非使用者明確要求，否則不儲存起卦紀錄；不自動歸檔、不重新抽取，也不挑選偏好的卦象。

### 手動參考輸入（非即時起卦）

以下合成參考輸入展示現行 24-bit 編碼：升之泰，初爻變動（「允升，大吉」），不會向 QRNG 發出請求。`--text` 顯示經文；加入 `--at` 並指定含時區的參考時間可取得曆象背景。

```powershell
py .\main.py cast --hex 012678 --view human --text
```

```text
Manual Reference Hexagram / 手動參照卦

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

Calendar / 天地曆象
UTC Time     : not provided
Local Time   : not provided

Classical Text / 周易
本卦 46 升：元亨，用見大人，勿恤，南征吉。
初六：允升，大吉。
之卦 11 泰：小往大來，吉亨。
Source: Chinese Wikisource / 周易
  升: https://zh.wikisource.org/w/index.php?title=%E5%91%A8%E6%98%93%2F%E5%8D%87&oldid=10646879
  泰: https://zh.wikisource.org/w/index.php?title=%E5%91%A8%E6%98%93%2F%E6%B3%B0&oldid=2106138

Casting Record / 起卦紀錄
Source         : user_provided_reference / 012678
Line formation : yarrow-stalk probabilities (24-bit)
Mode           : manual_reference_cast
Status         : cast_only
Reference time : not provided
```

**重播相容性。** `cast --hex` 一律採用現行量子卦編碼。它可由量子卦 0.5.0 紀錄的 raw hex 重現六爻，但不會還原原始即時取得的來源履歷。舊版 0.4.0 量子卦或天地卦已存紀錄，請使用 `py .\main.py view --input cast.json --text` 依原編碼驗證並顯示。僅有 raw hex 無法重現天地卦的五條觀測爻。

沒有動爻時，Human View 僅顯示本卦；有動爻時，並列本卦與之卦，並標示動爻。Human View 亦會在資料可用時呈現西曆、傳統農曆日期（含閏月）、UTC 與本地日期時間、節氣及四柱。JSON 保留原始數值欄位及完整時間戳精度。加入 `--text` 時，終端機會顯示經文來源連結；適用經文有異文註記時亦會顯示 `Variants / 異文`。此固定範例用於展示輸出格式，不代表即時起卦會挑選或重抽吉利卦象。

另一則歷史三銅錢法的中文、英文及中英對照解讀，可參考[蒙之坤解卦範例](https://github.com/cctsao1008/trng-iching/issues/1#issuecomment-7153460638)。這些是參考範例，而非規定的解卦方法。

### 無卦結果

| 狀態 | 結束碼 | 意義 |
| --- | --- | --- |
| `unresolved` | 3 | 天地卦或萬象卦觀測不足、無法判定 |
| `error` | 1 | 執行、設定、模型未就緒或亂數取得／轉換失敗 |

允許無卦，是尊重觀測資訊與不確定性的設計選擇。天地卦與萬象卦在各自固定模型下觀測不足或無法判定時回報 `unresolved`（結束碼 3）；執行、設定或模型未就緒等異常回報 `error`（結束碼 1）。

Human View 告知卜卦者未成卦及原因；JSON 與天地卦摘要模式輸出獨立的 `cast-outcome-v1` 結果，包含 `hexagram_formed: false` 與原因代碼，不虛構成卦紀錄。無卦時 `--json-out` 不建立成卦檔案，亦不顯示經文。

可用 `--debug` 或 `--audit` 查看詳細天地卦診斷。

取樣規則不變；新紀錄以 `live_heaven_earth_cast`／`heaven_earth` 或 `live_myriad_phenomena_cast`／`myriad_phenomena` 識別卦法，量子卦即時亂數取得或轉換失敗亦回報 `error`；CLI 參數錯誤及成卦後異常維持既有處理。無卦不代表吉凶。

## 8. 系統架構

同一套程式整合觀測、確定性成爻、共用成卦、曆象與呈現。量子卦與天地卦共用核心引擎。

```mermaid
---
config:
  htmlLabels: false
  flowchart:
    htmlLabels: false
    wrappingWidth: 240
---
flowchart TD
    N["五行觀測資料"] --> E["天地卦"]
    Q["量子亂數"] --> E
    Q --> M["量子卦"]
    P["六種自然物理觀測"] --> F["萬象卦"]
    E --> H["確定性卦象計算"]
    M --> H
    F --> H

    A["JPL 天文 · HKO 曆法"] --> T["時間與曆象"]

    H --> R["起卦資料 · JSON"]
    T --> R

    R --> V["Human View"]
    Z["本機《周易》經文"] -->|"--text"| V

    R -. 手動分享 .-> I["人或外部 AI 解卦"]
    V -. 手動分享 .-> I

    S["研究文獻與問題背景"] --> I

    I --> O["反思與自主選擇"]

    classDef randomness fill:#e8f1fa,stroke:#4786c6,color:#173b60
    classDef science fill:#e5f3ed,stroke:#468e78,color:#194c3c
    classDef record fill:#f0f0f0,stroke:#888,color:#333
    classDef references fill:#faf1df,stroke:#b58b4b,color:#604414
    classDef reflection fill:#f0eaf8,stroke:#8c72b5,color:#49336e

    class Q randomness
    class N,P,A,T science
    class E,M,F,H,R,V record
    class Z,S references
    class I,O reflection
```

<p align="center">
  <img src="../assets/architecture-legend.svg" alt="藍色：亂數；綠色：科學；灰色：紀錄；金色：參考資料；紫色：反思" width="540">
</p>

<sub>Randomness：亂數 · Science：科學 · Record：紀錄 · References：參考資料 · Reflection：反思</sub>

### 設計原則

> 天地呈現萬象。  
> 量子開展可能。  
> 卦象表達變化。  
> 經典引領反思。  
> 解讀權屬於讀者。

量子卦的天文與曆法參照描述起卦時刻，不影響卦象；天地卦以物理及市場觀測與量子亂數成爻，而曆象參照仍獨立處理。起卦資料提供結構化 JSON；Human View 將資料轉為易讀形式，並可選擇從本機《周易》資料庫取得相關經文。讀者可自行將任一形式分享給外部 AI 助理。其他研究文獻及所問之事則供程式外部的解讀參考。此架構支持反思，但不主張存在預測未來的機制。

### 軟體組件

| 模組 | 職責 |
| --- | --- |
| `main.py` | CLI、方法分派、驗證、起卦流程與 JSON 輸出 |
| `transport.py` | 嚴格 HTTP 傳輸、QRNG／觀測擷取、供應者端點與回應驗證 |
| `observations/` | 原生資料解析、市場資料轉接、自然領域取樣及共用證據工具 |
| `sources.py` | 天地卦觀測正規化、成卦前證據檢查及歷史介面相容層 |
| `method_profiles.py` | 方法識別、爻序及固定來源規格 |
| `iching.py` | 量子及趨勢成爻演算法、共用成卦引擎 |
| `astronomy.py` | 固定 JPL 星曆 Session、土行模型及天文參照 |
| `lunisolar.py` | 查詢農曆及計算四柱干支 |
| `records.py` | 紀錄一致性驗證及歷史相容性 |
| `human_view.py` | 呈現卦象及選用經文；驗證交由 records |
| `data/` | 本機星曆、農曆資料與周易經文 |

內部命名、序列化識別碼及 Schema 關係請參考 [Maintenance reference](../MAINTENANCE.md)。歷史識別碼維持不變。

## 9. 周易經文

《周易》提供歷代讀者觀察卦象及其變化的文字依據。

本機參考資料收錄：

- 卦辭：各卦的經文。
- 爻辭：六爻的經文，包含乾卦用九及坤卦用六。
- 彖傳：對卦辭的解說。
- 象傳：卦象與爻象的解說。
- 文言傳：乾、坤兩卦的解說。

Human View 可呈現本卦卦辭、動爻爻辭及不同於本卦的之卦卦辭，適用時也會呈現乾、坤的特殊爻辭。

這些經文是參考資料，而非強制的解卦規則。讀者可以依不同易學傳統、自我反思或 AI 輔助研究來理解卦象。

中文經文以[維基文庫 — 周易](https://zh.wikisource.org/wiki/周易)為基礎。已完成擷取來源核對、異文註記分離及部分跨版本校勘，44 條普通爻辭含「一作」註記；2026-11-30 修正剝卦句讀及其他 19 個經文字串。詳見[來源版本](../data/sources.json)、[著作權及校勘範圍](../data/LICENSE.md)及[研究經文版本](interpretation-reference.md)。此非完整批判校勘本。

## 10. 問題排查

各子命令皆可加上 `--debug`，將去識別的程式診斷資訊輸出至 stderr。例如：

```powershell
py .\main.py cast --method heaven-earth --view human --debug
py .\main.py cast --method heaven-earth --view human --debug 2> debug.log
```

Debug 記錄執行階段、傳輸耗時及狀態、有效觀測筆數、必要／缺失時間端點，以及不含例外訊息的堆疊位置；不包含原始亂數、觀測值、爻值、API URL 或例外文字。正常結果輸出、儲存紀錄及選擇規則不變。Debug 不同於 `--audit`（起卦稽核依據）及天地卦 `--view summary`（去識別摘要），不會啟用重試或改變觀測資格。

現代工具輔助傳統起卦方式，但不宣稱能解釋或證實其玄學意涵。科學工具描述亂數與時間，並不證實占卜具備預測能力。
