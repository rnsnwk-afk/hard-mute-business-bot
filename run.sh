#!/usr/bin/env bash
# Замена systemd для окружения, где его нет (Termux/PRoot): держит бота
# поднятым и перезапускает после падения. На нормальном сервере вместо
# этого ставится hardmute.service.
#
#   ./run.sh start | stop | restart | status | log
set -u

DIR="$(cd "$(dirname "$0")" && pwd)"
PY="$DIR/.venv/bin/python3"
LOG="$DIR/bot.log"
SUP_PID="$DIR/.supervisor.pid"
BOT_PID="$DIR/.bot.pid"
RESTART_DELAY=5

stamp() { date '+%Y-%m-%d %H:%M:%S'; }

alive() { [ -n "${1:-}" ] && kill -0 "$1" 2>/dev/null; }

supervise() {
    while :; do
        "$PY" -u "$DIR/main.py" >>"$LOG" 2>&1 &
        local pid=$!
        echo "$pid" >"$BOT_PID"
        wait "$pid"
        local code=$?
        rm -f "$BOT_PID"

        # бот ловит SIGTERM и выходит нулём - это осознанная остановка,
        # поднимать его обратно в таком случае значит спорить с человеком
        if [ "$code" -eq 0 ]; then
            echo "$(stamp) [сторож] штатная остановка, больше не поднимаю" >>"$LOG"
            break
        fi
        echo "$(stamp) [сторож] упал с кодом $code, перезапуск через ${RESTART_DELAY} с" >>"$LOG"
        sleep "$RESTART_DELAY"
    done
    rm -f "$SUP_PID"
}

start() {
    if [ -f "$SUP_PID" ] && alive "$(cat "$SUP_PID")"; then
        echo "уже запущен: сторож $(cat "$SUP_PID")"
        return 0
    fi
    [ -x "$PY" ] || { echo "нет интерпретатора $PY - создай venv: python3 -m venv .venv && .venv/bin/pip install -r requirements.txt"; return 1; }
    [ -f "$DIR/.env" ] || { echo "нет $DIR/.env с BOT_TOKEN"; return 1; }

    nohup "$0" __supervise >/dev/null 2>&1 &
    echo $! >"$SUP_PID"
    sleep 2
    status
}

stop() {
    # сначала сторож, иначе он честно поднимет бота обратно
    if [ -f "$SUP_PID" ]; then
        local sp; sp="$(cat "$SUP_PID")"
        alive "$sp" && kill -TERM "$sp" 2>/dev/null
        rm -f "$SUP_PID"
    fi
    if [ -f "$BOT_PID" ]; then
        local bp; bp="$(cat "$BOT_PID")"
        if alive "$bp"; then
            kill -TERM "$bp" 2>/dev/null
            for _ in $(seq 1 20); do alive "$bp" || break; sleep 0.5; done
            alive "$bp" && { echo "не отвечает на TERM, добиваю"; kill -KILL "$bp" 2>/dev/null; }
        fi
        rm -f "$BOT_PID"
    fi
    echo "остановлен"
}

status() {
    local sp bp
    sp="$([ -f "$SUP_PID" ] && cat "$SUP_PID" || echo)"
    bp="$([ -f "$BOT_PID" ] && cat "$BOT_PID" || echo)"
    if alive "$bp"; then
        echo "работает: бот $bp, сторож ${sp:-нет}"
    elif alive "$sp"; then
        echo "сторож $sp жив, бот поднимается"
    else
        echo "не запущен"
        return 1
    fi
}

case "${1:-status}" in
    start)        start ;;
    stop)         stop ;;
    restart)      stop; sleep 1; start ;;
    status)       status ;;
    log)          tail -f "$LOG" ;;
    __supervise)  supervise ;;   # внутреннее: тело сторожа
    *)            echo "использование: $0 {start|stop|restart|status|log}"; exit 2 ;;
esac
