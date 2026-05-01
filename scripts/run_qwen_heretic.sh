#!/bin/bash
#
# Runs the Qwen3.6-35B-A3B-heretic model with the llama.cpp server as a
# persistent background process. Defaults to Q5_K_M with 3 parallel slots,
# each with a 256k KV cache, bound to all interfaces so it is reachable
# from other machines on the network.
#

# --- Configuration ---
SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &> /dev/null && pwd)
REPO_ROOT="$(cd -- "$SCRIPT_DIR/.." &> /dev/null && pwd)"

MODEL_Q4_FILE="qwen3.6-35b-a3b-heretic.q4_k_m.gguf"
MODEL_Q5_FILE="Qwen3.6-35B-A3B-UD-Q5_K_M.gguf"

EXECUTABLE_PATH="${LLAMA_BIN_DIR:-$REPO_ROOT/build/bin}/llama-server"

LOG_DIR="$REPO_ROOT/results"
LOG_FILE="$LOG_DIR/llama-server.log"
PID_FILE="$LOG_DIR/llama-server.pid"

# --- Defaults ---
MODEL_VERSION=5         # Q5_K_M
PARALLEL=3              # parallel KV slots; drop to 2 if VRAM is tight
PER_SLOT_CTX=262144     # 256k per slot
HOST="0.0.0.0"
PORT=8080
NGL=999
ACTION="start"

usage() {
    cat <<EOF
Usage: $0 [start|stop|status|foreground] [-v 4|5] [-p PARALLEL] [-c PER_SLOT_CTX] [-H HOST] [-P PORT] [-- server args]
  start       Launch detached, write PID + log (default).
  stop        Kill the running server (uses $PID_FILE).
  status      Print whether the server is running.
  foreground  Run attached in this terminal (old behavior).
  -v          Model version: 4 (Q4_K_M) or 5 (Q5_K_M). Default: 5.
  -p          Parallel slots. Default: 3. Try 2 if VRAM is exhausted.
  -c          Context size per slot. Default: 262144 (256k).
  -H          Bind host. Default: 0.0.0.0 (LAN-reachable).
  -P          Port. Default: 8080.
EOF
    exit 1
}

# First positional may be an action verb
case "$1" in
    start|stop|status|foreground)
        ACTION="$1"; shift ;;
esac

while getopts ":v:p:c:H:P:h" opt; do
    case $opt in
        v) MODEL_VERSION=$OPTARG ;;
        p) PARALLEL=$OPTARG ;;
        c) PER_SLOT_CTX=$OPTARG ;;
        H) HOST=$OPTARG ;;
        P) PORT=$OPTARG ;;
        h) usage ;;
        \?) echo "Invalid option: -$OPTARG" >&2; usage ;;
        :)  echo "Option -$OPTARG requires an argument." >&2; usage ;;
    esac
done
shift $((OPTIND-1))
[ "$1" = "--" ] && shift

mkdir -p "$LOG_DIR"

is_running() {
    [ -f "$PID_FILE" ] || return 1
    local pid
    pid=$(cat "$PID_FILE" 2>/dev/null) || return 1
    [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null
}

case "$ACTION" in
    status)
        if is_running; then
            echo "llama-server running (pid $(cat "$PID_FILE")) on $HOST:$PORT"
            exit 0
        else
            echo "llama-server not running"
            exit 1
        fi
        ;;
    stop)
        if is_running; then
            pid=$(cat "$PID_FILE")
            echo "Stopping llama-server (pid $pid)..."
            kill "$pid"
            for _ in 1 2 3 4 5 6 7 8 9 10; do
                kill -0 "$pid" 2>/dev/null || break
                sleep 1
            done
            kill -0 "$pid" 2>/dev/null && kill -9 "$pid"
            rm -f "$PID_FILE"
            echo "Stopped."
        else
            echo "Not running."
        fi
        exit 0
        ;;
esac

# --- Resolve model ---
if [ "$MODEL_VERSION" -eq 4 ]; then
    MODEL_NAME="Qwen3.6-35B-A3B-heretic (Q4_K_M)"
    MODEL_PATH="$SCRIPT_DIR/models/$MODEL_Q4_FILE"
elif [ "$MODEL_VERSION" -eq 5 ]; then
    MODEL_NAME="Qwen3.6-35B-A3B-heretic (Q5_K_M)"
    MODEL_PATH="$SCRIPT_DIR/models/$MODEL_Q5_FILE"
else
    echo "Error: -v must be 4 or 5." >&2; usage
fi

if [ ! -f "$MODEL_PATH" ]; then
    echo "Error: model file not found at $MODEL_PATH" >&2
    exit 1
fi
if [ ! -x "$EXECUTABLE_PATH" ]; then
    echo "Error: server executable missing at $EXECUTABLE_PATH" >&2
    echo "Build with: cmake -B build -DGGML_CUDA=ON && cmake --build build --config Release" >&2
    exit 1
fi

if is_running; then
    echo "llama-server already running (pid $(cat "$PID_FILE")). Use '$0 stop' first."
    exit 1
fi

TOTAL_CTX=$((PER_SLOT_CTX * PARALLEL))

echo "Model:        $MODEL_NAME"
echo "Bind:         $HOST:$PORT"
echo "Parallel:     $PARALLEL slots"
echo "KV per slot:  $PER_SLOT_CTX"
echo "Total ctx:    $TOTAL_CTX"
echo "GPU layers:   $NGL"

CMD=(
    "$EXECUTABLE_PATH"
    -m "$MODEL_PATH"
    --host "$HOST"
    --port "$PORT"
    -ngl "$NGL"
    -c "$TOTAL_CTX"
    --parallel "$PARALLEL"
    --flash-attn on
    -ctk q8_0
    -ctv q8_0
    --no-mmap
    "$@"
)

if [ "$ACTION" = "foreground" ]; then
    exec "${CMD[@]}"
fi

# Detached start
nohup "${CMD[@]}" >"$LOG_FILE" 2>&1 &
SERVER_PID=$!
disown "$SERVER_PID" 2>/dev/null || true
echo "$SERVER_PID" > "$PID_FILE"
sleep 2

if kill -0 "$SERVER_PID" 2>/dev/null; then
    echo "Started llama-server (pid $SERVER_PID). Logs: $LOG_FILE"
    echo "Reachable at: http://$HOST:$PORT  (LAN: http://<this-host-ip>:$PORT)"
else
    echo "Server failed to start. Tail of log:" >&2
    tail -n 40 "$LOG_FILE" >&2
    rm -f "$PID_FILE"
    exit 1
fi
