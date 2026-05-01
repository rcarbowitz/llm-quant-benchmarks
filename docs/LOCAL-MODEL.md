# Local Model Execution Guide

This document provides instructions for running specific models that have been benchmarked or are commonly used in this project.

## Qwen3.6-35B-A3B-heretic

This is a high-quality Mixture-of-Experts (MoE) model with 35 billion parameters, with ~3 billion active at any time. Both `Q4_K_M` and `Q5_K_M` quantizations are available.

### Model Availability

The helper script can use two different quantized versions of the model.

1.  **Q4_K_M (Default):** The `q4_k_m` quantization provides a good balance of performance and VRAM usage. The script expects this file to be at:
    `models/qwen3.6-35b-a3b-heretic.q4_k_m.gguf`

2.  **Q5_K_M (Higher Quality):** The `q5_k_m` quantization offers better quality at the cost of a larger file size and higher VRAM usage. You can download it using the Hugging Face CLI:
    ```bash
    huggingface-cli download unsloth/Qwen3.6-35B-A3B-GGUF Qwen3.6-35B-A3B-UD-Q5_K_M.gguf --local-dir models --local-dir-use-symlinks False
    ```

### Quick Start

A helper script is available to launch the llama.cpp server with this model, using recommended settings like a 256k context window and full GPU offload.

1.  **Build the project:** If you haven't already, build the `server` executable with CUDA support:
    ```bash
    cmake -B build -DGGML_CUDA=ON
    cmake --build build --config Release
    ```

2.  **Ensure the model exists:** Make sure you have the desired model file(s) in the `models/` directory as described above.

3.  **Run the script:**
    The script defaults to using the `Q4_K_M` version and starts the server on port 8080.
    ```bash
    # Run with the default Q4_K_M model
    ./run_qwen_heretic.sh
    ```
    Use the `-v` flag to select a specific version.
    ```bash
    # Explicitly run the Q5_K_M model
    ./run_qwen_heretic.sh -v 5
    ```

You can also pass additional `server` arguments to the script. They must come after a `--` separator.
```bash
# Run the Q5 model on port 8081
./run_qwen_heretic.sh -v 5 -- --port 8081
```

### Script Contents

For reference, here is the content of `run_qwen_heretic.sh`:

```bash
#!/bin/bash
#
# Runs the Qwen3.6-35B-A3B-heretic model with the llama.cpp server,
# using a 256k context and allowing selection between Q4_K_M and Q5_K_M quantizations.
#

# --- Configuration ---
# Find the script's directory to ensure paths are correct
SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &> /dev/null && pwd)

# Model filenames
MODEL_Q4_FILE="qwen3.6-35b-a3b-heretic.q4_k_m.gguf"
MODEL_Q5_FILE="Qwen3.6-35B-A3B-UD-Q5_K_M.gguf"

# Executable path
EXECUTABLE_PATH="$SCRIPT_DIR/build/bin/server"

# --- Functions ---
usage() {
    echo "Usage: $0 [-v VERSION] [-- [server args]]"
    echo "  -v VERSION: Specify the model version to run (4 for Q4_K_M, 5 for Q5_K_M). Defaults to 4."
    echo "  Arguments after '--' are passed directly to the server executable."
    exit 1
}

# --- Argument Parsing ---
MODEL_VERSION=4 # Default to Q4

while getopts ":v:" opt; do
    case $opt in
        v)
            MODEL_VERSION=$OPTARG
            ;;
        \?)
            echo "Invalid option: -$OPTARG" >&2
            usage
            ;;
        :)
            echo "Option -$OPTARG requires an argument." >&2
            usage
            ;;
    esac
done
shift $((OPTIND-1))

# --- Set Model Path ---
if [ "$MODEL_VERSION" -eq 4 ]; then
    MODEL_NAME="Qwen3.6-35B-A3B-heretic (Q4_K_M)"
    MODEL_PATH="$SCRIPT_DIR/models/$MODEL_Q4_FILE"
elif [ "$MODEL_VERSION" -eq 5 ]; then
    MODEL_NAME="Qwen3.6-35B-A3B-heretic (Q5_K_M)"
    MODEL_PATH="$SCRIPT_DIR/models/$MODEL_Q5_FILE"
else
    echo "Error: Invalid model version specified. Please use 4 or 5." >&2
    usage
fi

# --- Settings ---
CONTEXT_SIZE=262144
NGL=999

# --- Pre-flight checks ---
if [ ! -f "$MODEL_PATH" ]; then
    echo "Error: Model file not found at $MODEL_PATH"
    echo "Please ensure the selected model is downloaded."
    exit 1
fi

if [ ! -x "$EXECUTABLE_PATH" ]; then
    echo "Error: server executable not found or not executable at $EXECUTABLE_PATH"
    echo "Please ensure you have built the project with 'cmake -B build -DGGML_CUDA=ON' and 'cmake --build build --config Release'"
    exit 1
fi

# If the first remaining argument is '--', shift it away.
if [ "$1" = "--" ]; then
    shift
fi

# --- Run the server ---
echo "Starting server with model: $MODEL_NAME"
echo "Context size: $CONTEXT_SIZE"
echo "GPU Layers: $NGL"
echo "Additional server args: $@"

"$EXECUTABLE_PATH" \
    -m "$MODEL_PATH" \
    -ngl "$NGL" \
    -c "$CONTEXT_SIZE" \
    --fa \
    "$@"

echo "Server execution finished."
```