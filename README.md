# pomodoro-cli

Sıfır bağımlılıklı, terminalde çalışan minimal Pomodoro zamanlayıcı. Python 3.8+.

## Kurulum

```bash
git clone https://github.com/egeworks-code/pomodoro-cli.git
cd pomodoro-cli
```

## Kullanım

```bash
# 4 turluk klasik pomodoro (25 dk calisma / 5 dk mola)
python pomodoro.py start

# Ozel sureler
python pomodoro.py start --work 50 --break 10 --rounds 2

# Durum / durdurma / gecmis
python pomodoro.py status
python pomodoro.py stop
python pomodoro.py log --today
```

`start` komutu terminalde kalıp süreleri takip eder; arka planda tek adım
ilerletmek isterseniz `tick` komutunu Task Scheduler/cron ile periyodik
çalıştırabilirsiniz.

Durum `~/.pomodoro.json`, oturum kayıtları `~/.pomodoro-log.jsonl`
dosyasına yazılır. Taşımak için `POMODORO_STATE` ve `POMODORO_LOG`
ortam değişkenlerini kullanın.

## Lisans

MIT — ayrıntılar için [LICENSE](LICENSE).
