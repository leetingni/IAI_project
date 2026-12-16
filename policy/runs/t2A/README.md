# t2A：任務二用的實機微調（待蒸餾）

- 起點：ft9 → 0 延遲、每回合 4 秒微調 30 回合（Windows 本機的 `t2_4s`，沒有放上來；它的資料已經包含在這裡的 `replay_buffer.pkl`）→ 這一段
- 50 回合 × 6 秒，延遲 0／0，**只改手臂角度² 懲罰 0.5 → 0.25**（其他 reward 和 ft9 一樣），0 次撞限位
- 實機 reward 第 20–29 回合最高最穩 → 先蒸餾 `best_model.zip`，有時間再做 `checkpoint_ep030.zip`
- 目標：甩上比 ft9 nogate s1_r5（11 實測 9 次 0 失敗、中位數 1.40–1.44 s）更快
- 模擬看不出甩上速度（模擬到頂 ~2.5 s，實機 ~1.35 s），**用 11 選 3 挑，不要用模擬分數或 09 的 gate 淘汰**

## 蒸餾（在 `policy/` 執行）

`tools_task2/dagger_nogate.py` 包住課程的 `dagger_distill.py`，訓練完全一樣，只是**每一輪都存**
（`..._r0`～`..._r5`）。09 用模擬挑學生，對實機微調過的老師常挑錯。

```bash
for S in 0 1 2; do
  uv run python distill.py --teacher runs/t2A/best_model.zip --buffer runs/t2A/replay_buffer.pkl \
    --out-dir runs/t2A/distill_h16_aug_s$S --hidden 16 --epochs 800 --seed $S
  uv run python ../tools_task2/dagger_nogate.py --teacher runs/t2A/best_model.zip --bc-dir runs/t2A/distill_h16_aug_s$S \
    --out-dir runs/t2A/distill_h16_dagger_nogate_s$S --transport device --rounds 5 --steps-per-round 40000 --seed $S \
    --dr-obs-staleness-min 0.016 --dr-obs-staleness-max 0.055
done
```

## 匯出第 3、5 輪

```bash
for S in 0 1 2; do for R in 3 5; do
  uv run python export_weights.py --student runs/t2A/distill_h16_dagger_nogate_s${S}_r$R/student.pt \
    --header runs/t2A/policy_weights_student_t2A_s${S}_r$R.h --source-name t2A/s${S}_r$R --require-hidden 16
done; done
```

## 上機與換版標準（11 選 3）

先測三個種子的 r3。前 3 次都 ≤ 1.35 s 才再測 2 輪；9 次 0 失敗、中位數明顯比 s1_r5 快才換版，有任何一次失敗就留 s1_r5。

## 蒸餾結果（12/16 16:40，照上面的指令跑完）

- `best_model.zip`、SEED 0／1／2，各存 r0～r5（`distill_h16_dagger_nogate_s{S}_r{R}/student.pt`），行為克隆在 `distill_h16_aug_s{S}/`。
- 匯出好的第 3、5 輪：`policy_weights_student_t2A_s{0,1,2}_r{3,5}.h`，複製成 `firmware/RLControl/policy_weights_student.h` 再上傳 RLControl。
- 老師在模擬（16 ms、6 回合 × 10 秒）平衡比例 0.73（`ft11` 第 20 回合是 0.64），甩得上去。模擬看不出甩上速度，照上面「11 選 3」挑。
- 還沒用 11 測。
