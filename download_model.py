from huggingface_hub import snapshot_download
import os


# Local location where model will be downloaded
MODEL_PATH = os.path.join(
    "model",
    "whisper",
    "small"
)


print("Downloading Faster-Whisper Small model...")


snapshot_download(
    repo_id="Systran/faster-whisper-small",
    local_dir=MODEL_PATH
)


print("\nModel downloaded successfully!")
print("Saved at:", os.path.abspath(MODEL_PATH))