#!/bin/bash
# 停止時間帯は何もせず終了し、それ以外は引数のコマンドをそのまま実行する（launchd 用）。
# 使い方: quiet_run.sh コマンド [引数...]
# 時間帯は Mac の地方時（HHMM）。通勤で Mac のネットワークが切れる 16:15〜17:30 を避ける。
# 土曜・日曜・祝日は通勤が無いので止めない（祝日は holidays.txt。make_holidays.py で作る）。
HERE=$(cd "$(dirname "$0")" && pwd)
QUIET_START=1615
QUIET_END=1730

now=$((10#${QUIET_NOW:-$(date +%H%M)}))   # QUIET_NOW は動作確認用
dow=${QUIET_DOW:-$(date +%u)}             # 曜日（1=月〜7=日）。QUIET_DOW も動作確認用
today=${QUIET_DATE:-$(date +%F)}          # 日付。QUIET_DATE も動作確認用
holiday=0
[ -f "$HERE/holidays.txt" ] && grep -qx "$today" "$HERE/holidays.txt" && holiday=1
if (( dow <= 5 && holiday == 0 && now >= QUIET_START && now < QUIET_END )); then
  echo "$(date '+%Y-%m-%d %H:%M:%S') 停止時間帯（通勤中）のため何もしません"
  exit 0
fi
exec "$@"
