RIP 期末專題：同步資料說明（2026-12-15 打包）
================================================

這包是什麼
  課程 repo 的全部程式碼（跟 GitHub 上的版本一樣，沒有改過任何程式），
  加上我們這台機台目前做到的結果。Step 0～2 已完成，下一步是 Step 3（09 蒸餾）。

裡面的資料（都是 git 不會追蹤的檔案，所以要另外傳）
  policy/sysid_params.json               Step 0 sysid 結果（12/15 20:02 新量測，ω_n 12.274，慣量誤差 +3.1%）
  policy/sysid_runs/2026-12-15_200200/   上面那份 sysid 的原始錄製
  policy/runs/v3_stage3/                 Step 1 模擬訓練的模型（SEED 2，敏感度關卡 0.732 / 0.708）
  policy/runs/ft6/                       Step 2 實機微調（從 v3_stage3 開始，50 回合，延遲 0/0）
                                         replay_buffer.pkl 是 09 蒸餾會用到的，不要刪
  policy/recordings/ft6_best_model.npz   08 實測 ft6/best_model：balanced 0.905，最長連續平衡 27.0 秒
  policy/encoder_runs/20261215_200003/   02 編碼器測試（12 項全 PASS）
  policy/direction_runs/20261215_201950/ 04 方向標定（擺錘方向 +1，相關係數 −0.80）

沒有放進來的
  policy/.venv（Python 環境，每台電腦自己用 00_setup 建）
  tools/.settings.json（序列埠設定，每台電腦不同）
  ft1～ft5、v1/v2 等舊結果（換編碼器之前的，不再使用）
  submission/

使用方式
  1. 解壓縮後，在 rip-course 資料夾裡先跑 tools/<你的系統>/00_setup。
  2. 如果你本來就有 clone 這個 repo：只要把 policy/ 底下的這些資料夾和 sysid_params.json
     複製到你的 rip-course/policy/ 裡對應的位置就好，程式碼部分 git pull 即可。

注意
  - 機台上換過新的 AS5600 編碼器，方向設定已改成 +1，存在 Nano 的 EEPROM 裡，
    換 Nano 或重裝編碼器才需要重跑 04。
  - 新編碼器在 12/15 20:12～20:15 出現過讀值亂跳、凍住的狀況（可能是接觸不良），
    之後就正常了。如果 04 或 07 的方向快速檢查又顯示「判讀不出來」，先跑 02 確認。
  - finetune_latency.h 維持 0/0（baseline 預設，不加延遲）。
