#!/usr/bin/env python3
"""対象の launchd ジョブに quiet_run.sh を挟む（何度実行しても同じ結果）。

  python3 apply.py            状態の確認だけ
  python3 apply.py --apply    適用して登録し直す
  python3 apply.py --remove   元に戻して登録し直す
"""
import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path

WRAPPER = str(Path(__file__).resolve().parent / "quiet_run.sh")
AGENTS = Path.home() / "Library" / "LaunchAgents"
BACKUP = Path.home() / ".config" / "quiet_hours" / "backup"

# 一定間隔で動き、外部から取得するジョブ
TARGETS = [
    "com.masahiro.nwp_chart_web_availability",
    "com.masahiro.nwp_chart_web_gsm",
    "com.masahiro.nwp_chart_web_msm",
    "com.masahiro.nwp_chart_web_sync",
    "com.masahiro.tenkizu_web_gsm",
    "com.masahiro.tenkizu_web_sync",
    "com.masahiro.week_forecast_charts_availability",
    "com.masahiro.week_forecast_charts_gsm",
    "com.masahiro.week_forecast_charts_sync",
    "com.user.disaster_sns_collector",
    "com.user.disaster_sns_trigger",
    "com.user.id37_bus_delay",
    "com.user.taiwan_radar_failure_notify",
]


def run(*args):
    return subprocess.run(args, capture_output=True, text=True)


def arguments(plist):
    # コメントに "--" を含む plist があるため、plistlib ではなく plutil で読む
    r = run("plutil", "-convert", "json", "-o", "-", str(plist))
    return json.loads(r.stdout)["ProgramArguments"]


def running(label):
    return '"PID"' in run("launchctl", "list", label).stdout


def reload(label, plist):
    domain = f"gui/{os.getuid()}"
    run("launchctl", "bootout", f"{domain}/{label}")
    for _ in range(5):                      # bootout 直後は bootstrap が失敗することがある
        if run("launchctl", "bootstrap", domain, str(plist)).returncode == 0:
            return True
        subprocess.run(["sleep", "1"])
    return False


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--apply", action="store_true")
    g.add_argument("--remove", action="store_true")
    a = ap.parse_args()
    for label in TARGETS:
        plist = AGENTS / f"{label}.plist"
        if not plist.exists():
            print(f"未登録      {label}")
            continue
        wrapped = arguments(plist)[0] == WRAPPER
        if not ((a.apply and not wrapped) or (a.remove and wrapped)):
            print(f"{'適用済み' if wrapped else '未適用  '}    {label}")
            continue
        if running(label):
            print(f"実行中のため後で  {label}")
            continue
        BACKUP.mkdir(parents=True, exist_ok=True)
        shutil.copy2(plist, BACKUP / plist.name)
        if a.apply:
            run("plutil", "-insert", "ProgramArguments.0", "-string", WRAPPER, str(plist))
        else:
            run("plutil", "-remove", "ProgramArguments.0", str(plist))
        ok = reload(label, plist)
        print(f"{'適用' if a.apply else '解除'}{'' if ok else '（再登録に失敗）'}      {label}")


if __name__ == "__main__":
    main()
