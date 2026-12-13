#!/usr/bin/env python3
"""pomodoro-cli: minimal pomodoro timer with a JSON session log.

Usage:
    python pomodoro.py start [--work 25] [--break 5] [--rounds 4]
    python pomodoro.py stop
    python pomodoro.py status
    python pomodoro.py log [--today]
"""
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

STATE = Path(os.environ.get("POMODORO_STATE", Path.home() / ".pomodoro.json"))
WORK_MIN = 25
BREAK_MIN = 5
ROUNDS = 4


def load_state():
    if STATE.exists():
        try:
            return json.loads(STATE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    return {"running": False, "phase": None, "ends_at": 0,
            "round": 0, "work_min": WORK_MIN, "break_min": BREAK_MIN,
            "rounds": ROUNDS}


def save_state(s):
    STATE.write_text(json.dumps(s, ensure_ascii=False, indent=2), encoding="utf-8")


def beep():
    try:
        import winsound
        winsound.Beep(880, 400)
        winsound.Beep(660, 400)
    except Exception:
        print("\a")


def log_session(phase, minutes):
    entry = {"ts": datetime.now().isoformat(timespec="seconds"),
             "phase": phase, "planned_min": minutes}
    log_path = Path(os.environ.get("POMODORO_LOG", Path.home() / ".pomodoro-log.jsonl"))
    with log_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def fmt_left(seconds):
    m, s = divmod(max(0, int(seconds)), 60)
    return f"{m:02d}:{s:02d}"


def cmd_start(args):
    s = load_state()
    i = 0
    while i < len(args):
        if args[i] == "--work" and i + 1 < len(args):
            s["work_min"] = int(args[i + 1]); i += 2
        elif args[i] == "--break" and i + 1 < len(args):
            s["break_min"] = int(args[i + 1]); i += 2
        elif args[i] == "--rounds" and i + 1 < len(args):
            s["rounds"] = int(args[i + 1]); i += 2
        else:
            i += 1
    s.update({"running": True, "phase": "work", "round": 1,
              "ends_at": time.time() + s["work_min"] * 60})
    save_state(s)
    print(f"Pomodoro {s['round']}/{s['rounds']} basladi: {s['work_min']} dk calisma")


def cmd_stop(_):
    s = load_state()
    if s["running"]:
        log_session(s["phase"], s["work_min"] if s["phase"] == "work" else s["break_min"])
    save_state({"running": False, "phase": None, "ends_at": 0, "round": 0,
                "work_min": s["work_min"], "break_min": s["break_min"],
                "rounds": s["rounds"]})
    print("Durduruldu.")


def cmd_status(_):
    s = load_state()
    if not s["running"]:
        print("Calisan pomodoro yok.")
        return
    left = s["ends_at"] - time.time()
    print(f"{s['phase']} | tur {s['round']}/{s['rounds']} | kalan {fmt_left(left)}")


def tick():
    """Called by the loop; advances phase when time is up."""
    s = load_state()
    if not s["running"] or time.time() < s["ends_at"]:
        return s
    phase_done = s["phase"]
    mins = s["work_min"] if phase_done == "work" else s["break_min"]
    log_session(phase_done, mins)
    if phase_done == "work":
        if s["round"] >= s["rounds"]:
            s.update({"running": False, "phase": None, "ends_at": 0})
            beep(); print("Tum turlar bitti. Afiyet olsun!")
        else:
            s.update({"phase": "break", "round": s["round"] + 1,
                      "ends_at": time.time() + s["break_min"] * 60})
            beep(); print(f"Mola {s['break_min']} dk.")
    else:
        s.update({"phase": "work",
                  "ends_at": time.time() + s["work_min"] * 60})
        beep(); print("Calisma zamani.")
    save_state(s)
    return s


def cmd_log(args):
    log_path = Path(os.environ.get("POMODORO_LOG", Path.home() / ".pomodoro-log.jsonl"))
    if not log_path.exists():
        print("Kayit yok.")
        return
    today = "--today" in args
    today_str = datetime.now().strftime("%Y-%m-%d")
    count = 0
    for line in log_path.read_text(encoding="utf-8").splitlines():
        e = json.loads(line)
        if today and not e["ts"].startswith(today_str):
            continue
        print(f"{e['ts']}  {e['phase']:5s}  {e['planned_min']} dk")
        count += 1
    print(f"-- {count} kayit")


def run_loop():
    print("Pomodoro calisiyor. Durdurmak icin Ctrl+C.")
    try:
        while True:
            s = tick()
            if not s["running"]:
                break
            time.sleep(1)
            if int(s["ends_at"] - time.time()) % 60 == 0:
                cmd_status([])
    except KeyboardInterrupt:
        cmd_stop([])


USAGE = """kullanim:
  python pomodoro.py start [--work 25] [--break 5] [--rounds 4]
  python pomodoro.py tick      # tek adim (cron/Task Scheduler icin)
  python pomodoro.py status
  python pomodoro.py stop
  python pomodoro.py log [--today]
"""


def main():
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(USAGE)
        return
    cmd = args[0]
    if cmd == "start":
        cmd_start(args[1:])
        run_loop()
    elif cmd == "tick":
        tick()
    elif cmd == "status":
        cmd_status(args[1:])
    elif cmd == "stop":
        cmd_stop(args[1:])
    elif cmd == "log":
        cmd_log(args[1:])
    else:
        print(USAGE)


if __name__ == "__main__":
    main()
