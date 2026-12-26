# quiet_hours — 通勤時間帯の定期ダウンロード停止

通勤で Mac のネットワークが切れる **16:15〜17:30** は、定期ダウンロードを行わない（**平日のみ**。土曜・日曜・祝日・年末年始（12/29〜1/3）は通勤が無いので止めない。2026-12-26 変更）。

- `quiet_run.sh`: launchd のコマンドの前に挟む。停止時間帯は何もせず終了する。**時刻はここで変える**。
- `holidays.txt`: 日本の祝日と年末年始（12/29〜1/3）の一覧（2026〜2040）。`python3 make_holidays.py [開始年] [終了年]` で作り直す（標準ライブラリのみ・祝日法の規則から計算）。臨時の祝日や法改正は内閣府の一覧と照らして直す。
- `apply.py`: 対象ジョブ（`TARGETS`）の `~/Library/LaunchAgents` の plist に `quiet_run.sh` を挟んで登録し直す。
  `python3 apply.py`（確認）／`--apply`（適用）／`--remove`（解除）。変更前の plist は `~/.config/quiet_hours/backup/`。

## 注意
- 手動実行・画面の同期ボタン・GitHub Actions には影響しない。
- **各プロジェクトの plist を `cp` で登録し直すと外れる**。その後は `python3 apply.py --apply` を実行する。
- 対象ジョブを増やすときは `TARGETS` に足す。1日1回などの時刻指定ジョブは、止めると実行が失われるので、
  `TARGETS` に入れずに実行時刻を時間帯の外へ動かす。
- 対象外: 時間帯の外でだけ動く時刻指定ジョブ、ローカル処理（disk_guard）、push のみのジョブ
  （m5_mini_weather）、常駐プロセス（openclaw・searxng・disaster_sns_server）。
- `com.masahiro.long_range_charts_cps4`（毎月11日）は 18:00 から 20:00 に変更した。
