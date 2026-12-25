#!/bin/bash
# 停止時間帯は何もせず終了し、それ以外は引数のコマンドをそのまま実行する（launchd 用）。
# 使い方: quiet_run.sh コマンド [引数...]
# 時間帯は Mac の地方時（HHMM）。通勤で Mac のネットワークが切れる 16:15〜17:30 を避ける。
QUIET_START=1615
QUIET_END=1730

now=$((10#${QUIET_NOW:-$(date +%H%M)}))   # QUIET_NOW は動作確認用
if (( now >= QUIET_START && now < QUIET_END )); then
  echo "$(date '+%Y-%m-%d %H:%M:%S') 停止時間帯（通勤中）のため何もしません"
  exit 0
fi
exec "$@"
