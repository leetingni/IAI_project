# t2v8b：t2v8 再接著實機微調一輪（待蒸餾）

- 起點：`runs/t2v8/best_model.zip` + `runs/t2v8/replay_buffer.pkl`（07「接著上一次繼續」）
- 50 回合 × 8 秒，延遲 0／0，**reward 沒改**（和 t2v8、v8_stage3 一樣），0 次撞限位、0 次倒下（在 Windows 本機叫 ft13）
- 動機：t2v8 實機很快（乾淨接住 1.12–1.16 s），但約 1/3 次沒接住（2.0–4.5 s）、偶爾 8 秒後掉下來，手臂會漂到 −80°
- `best_model.zip` = `checkpoint_ep020.zip`（**和 `last.zip` 不同**）

## 實機 reward（每 10 回合平均／最低）

| 回合 | t2v8b 平均 | t2v8b 最低 |
| --- | --- | --- |
| 0–9 | 7976 | 7742 |
| 10–19 | 8000 | 7872 |
| 20–29 | 8013 | 7808 |
| 30–39 | 7976 | 7643 |
| 40–49 | 8001 | 7733 |

50 回合最低 7643（t2v8 最低 5633，最後 10 回合平均 7818）→ 每一回合都接得住，已經持平不再上升。

## 蒸餾（在 `policy/` 執行，先做 best_model 三個種子）

```bash
for S in 0 1 2; do
  uv run python distill.py --teacher runs/t2v8b/best_model.zip --buffer runs/t2v8b/replay_buffer.pkl \
    --out-dir runs/t2v8b/distill_h16_aug_s$S --hidden 16 --epochs 800 --seed $S
  uv run python ../tools_task2/dagger_nogate.py --teacher runs/t2v8b/best_model.zip --bc-dir runs/t2v8b/distill_h16_aug_s$S \
    --out-dir runs/t2v8b/distill_h16_dagger_nogate_s$S --transport device --rounds 5 --steps-per-round 40000 --seed $S \
    --dr-obs-staleness-min 0.016 --dr-obs-staleness-max 0.055
done
```

有時間再對 `last.zip` 做一次（把 `best_model` 換掉、資料夾名稱加 `_last`）。

## 匯出第 3、5 輪

```bash
for S in 0 1 2; do for R in 3 5; do
  uv run python export_weights.py --student runs/t2v8b/distill_h16_dagger_nogate_s${S}_r$R/student.pt \
    --header runs/t2v8b/policy_weights_student_t2v8b_s${S}_r$R.h --source-name t2v8b/s${S}_r$R --require-hidden 16
done; done
```

## 上機與換版標準（11 選 3）

先測三個種子的 r3。前 3 次都 ≤ 1.35 s 才再測 2 輪；9 次 0 失敗、中位數明顯比 ft9 nogate s1_r5（1.40–1.44 s）快才換版，有任何一次失敗就留 s1_r5。

## 蒸餾結果（12/16 18:45，照上面的指令跑完，best_model 和 last 都做了）

- `best_model.zip`（= 第 20 回合）：SEED 0／1／2，各存 r0～r5（`distill_h16_dagger_nogate_s{S}_r{R}/student.pt`），行為克隆在 `distill_h16_aug_s{S}/`。
- `last.zip`：一樣三個種子，資料夾名稱加 `_last`（`distill_h16_dagger_nogate_last_s{S}_r{R}`、`distill_h16_aug_last_s{S}`）。
- 匯出好的第 3、5 輪（12 個）：`policy_weights_student_t2v8b_s{0,1,2}_r{3,5}.h`（best）、`policy_weights_student_t2v8b_last_s{0,1,2}_r{3,5}.h`（last）。複製成 `firmware/RLControl/policy_weights_student.h` 再上傳 RLControl。
- 還沒用 11 測。
