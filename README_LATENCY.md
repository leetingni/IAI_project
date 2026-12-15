# 延遲微調：ft7～ft10 與學生（新硬體）

更新：2026-12-16。換新硬體後，從 `ft6` 接著做的實機微調，目標是任務一（延遲階梯）。課程程式碼沒有改。

**目前實機最好的學生來自 `ft9`：Nano 獨立執行（11）最高通過 +25**，見[延遲階梯](#延遲階梯11nano-獨立執行)。

目前最好的老師是 `ft9/best_model.zip`：接線 +30 測兩次，平衡比例 0.924、0.918（`ft8/last.zip` 是 0.837）。`ft9/last.zip` 還沒測。`ft10`（20–40 ms）在 +35 兩支都撐不到 10 秒（last 0.659、best 0.567），還沒在 +30 測過，`ft9/best_model.zip` 也還沒在 +35 測過。

## 各段微調

| 段 | 起點 | 回合數 | 每回合隨機加的延遲 |
| --- | --- | --- | --- |
| `ft7` | `ft6/last.zip` | 30 | 15–35 ms |
| `ft8` | `ft7/last.zip` | 30 | 15–35 ms |
| `ft9` | `ft8/last.zip` | 30（每回合 8 秒） | 15–35 ms |
| `ft10` | `ft9/best_model.zip` | 30（每回合 8 秒） | 20–40 ms |

## 接線測試（08，各 30 秒一次）

+X 是加在原本延遲上面的毫秒數，由 `finetune_latency.h` 設定。紀錄檔本身沒有記延遲，以這張表為準。

| 模型 | 延遲 | 平衡比例 | 最長連續平衡 | 紀錄檔（`policy/recordings/`） |
| --- | --- | --- | --- | --- |
| `ft6/last.zip` | +20 | 0.453 | 2.1 秒 | `ft6_last.npz` |
| `ft7/last.zip` | +20 | 0.885 | 16.6 秒 | `ft7_last.npz` |
| `ft7/checkpoint_ep010.zip` | +20 | 0.865 | 22.6 秒 | `ft7_checkpoint_ep010.npz` |
| `ft7/last.zip` | +30 | 0.306 | 1.5 秒 | `ft7_last_2.npz` |
| **`ft8/last.zip`** | **+30** | **0.837** | **16.1 秒** | `ft8_last.npz` |
| **`ft9/best_model.zip`** | **+30** | **0.924** | **26.3 秒** | `ft9_2.npz` |
| **`ft9/best_model.zip`** | **+30** | **0.918** | **28.0 秒** | `ft9_3.npz` |
| `ft10/best_model.zip` | +35 | 0.567 | 3.5 秒 | `ft10_best_model.npz` |
| `ft10/last.zip` | +35 | 0.659 | 4.0 秒 | `ft10_last.npz` |

接線測試和 Nano 獨立執行（11）的時序不同，同樣的 +X 不能直接互換；demo 的成績看 11。

## 延遲階梯（11，Nano 獨立執行）

兩次都選 `0 15 20 25 30`，每階沒過可以重試 1 次。

| 階 | `ft8` 的學生 | `ft9` 的學生 |
| --- | --- | --- |
| +0 | 通過 | 通過 |
| +15 | 通過（第 26 秒才湊滿 10 秒） | 第 1 次失敗，重試通過 |
| +20 | 失敗 2 次 | 通過 |
| +25 | 沒測到 | 通過 |
| +30 | 沒測到 | 失敗 2 次（最長 1.9、2.2 秒） |
| **最高通過** | **+15** | **+25** |
| 紀錄（`policy/recordings/`） | `ladder_20261215_222238` | `ladder_20261215_230048` |

每個學生只測過一輪。蒸餾設定都是 SEED 1、DAgger 5 輪、練習延遲 16–51 ms、評分延遲 15.6、36、46 ms：

| 學生 | 老師 | DAgger 評分 | 位置（`policy/runs/`） |
| --- | --- | --- | --- |
| `ft8` | `ft8/last.zip` | 0.191 | `ft8/distill_h16_dagger_dev_last_s1_lat16-51_g15.6-36-46/student.pt` |
| **`ft9`** | `ft9/best_model.zip` | 0.497 | `ft9/distill_h16_dagger_dev_s1_lat16-51_g15.6-36-46/student.pt` |

要燒這個學生：執行 `10_export_weights` 選 `ft9/distill_h16_dagger_dev_s1_…`，再上傳 `RLControl`。繳交時對應的 `teacher.zip` 是 `ft9/best_model.zip`，`config.json` 是 `ft9/config.json`。

## 接著做的時候

- 07 或 09 問要用哪個模型時，不要只因為是預設就選 `best_model.zip`。每回合的延遲是隨機的，評估分數會受抽到的延遲影響；先用 08 把 `last.zip` 和 `best_model.zip` 都測過再選。
- `ft8/replay_buffer.pkl` 接續微調和蒸餾都會用到，不要刪。`ft7` 的沒有放進來。
- 挑模型以 08、11 的實測為準。模擬說 `ft7/last.zip` 在 +20 是 0/20，實機平衡比例卻是 0.885。
- repo 裡的 `finetune_latency.h` 是 0、0。要再做延遲微調，先改成想要的範圍，再重新上傳 `LowLevelServer`。
