# t2v8：v8_stage3 的任務二實機微調（待蒸餾）

- 起點：`runs/v8_stage3/best_model.zip`（組員的任務二老師：觀測延遲 10–25 ms、150000 步、reward 預設），07「重新開始一條新的微調」
- 50 回合 × 8 秒，延遲 0／0，**reward 沒改**，0 次撞限位（在 Windows 本機叫 ft12，為了不跟這裡的 ft12 撞名改名）
- 實機 reward 一路上升：0–9 回合平均 7118 → 40–49 回合 **7818（最低 7543，最穩）**
- `best_model.zip` 和 `last.zip` 是同一個檔（最後一次評估最好）

## 模擬（只當參考，`tools_task2/sim_swing_detail.py`，20 回合）

| 模型 | 失敗 | 模擬到頂 | 到頂前手臂最大擺幅 |
| --- | --- | --- | --- |
| ft9 系列（對照） | 0 | ~2.5 s | 35° |
| v8_stage3 | 0 | 1.92 s | 35° |
| t2v8 第 40 回合 | 0 | 2.00 s | 53° |
| t2v8 best／last | 0 | 2.00 s | 53° |

全部甩得上去；同一個模擬器裡 v8 系列比 ft9 系列**早約 0.5 s 到頂**，手臂擺幅也變大。
模擬的秒數和實機不同（ft9 學生實機 ~1.35 s），**最後一律用 11 選 3 挑**。

## 蒸餾（在 `policy/` 執行，先做 best_model 三個種子）

```bash
for S in 0 1 2; do
  uv run python distill.py --teacher runs/t2v8/best_model.zip --buffer runs/t2v8/replay_buffer.pkl \
    --out-dir runs/t2v8/distill_h16_aug_s$S --hidden 16 --epochs 800 --seed $S
  uv run python ../tools_task2/dagger_nogate.py --teacher runs/t2v8/best_model.zip --bc-dir runs/t2v8/distill_h16_aug_s$S \
    --out-dir runs/t2v8/distill_h16_dagger_nogate_s$S --transport device --rounds 5 --steps-per-round 40000 --seed $S \
    --dr-obs-staleness-min 0.016 --dr-obs-staleness-max 0.055
done
```

有時間再對 `checkpoint_ep040.zip` 做一次（把 `best_model` 換掉、資料夾名稱加 `_ep040`）。

## 匯出第 3、5 輪

```bash
for S in 0 1 2; do for R in 3 5; do
  uv run python export_weights.py --student runs/t2v8/distill_h16_dagger_nogate_s${S}_r$R/student.pt \
    --header runs/t2v8/policy_weights_student_t2v8_s${S}_r$R.h --source-name t2v8/s${S}_r$R --require-hidden 16
done; done
```

## 上機與換版標準（11 選 3）

先測三個種子的 r3。前 3 次都 ≤ 1.35 s 才再測 2 輪；9 次 0 失敗、中位數明顯比 ft9 nogate s1_r5（1.40–1.44 s）快才換版，有任何一次失敗就留 s1_r5。

## 蒸餾結果（12/16 17:15，照上面的指令跑完 best_model 三個種子）

- SEED 0／1／2，各存 r0～r5（`distill_h16_dagger_nogate_s{S}_r{R}/student.pt`），行為克隆在 `distill_h16_aug_s{S}/`。
- 匯出好的第 3、5 輪：`policy_weights_student_t2v8_s{0,1,2}_r{3,5}.h`，複製成 `firmware/RLControl/policy_weights_student.h` 再上傳 RLControl。
- 老師在模擬（16 ms、6 回合 × 10 秒）平衡比例：t2v8 0.74、v8_stage3 0.77、t2A 0.73，都甩得上去；t2v8 手臂擺幅較大（93°）。
- `checkpoint_ep040.zip` 還沒蒸餾。還沒用 11 測。
