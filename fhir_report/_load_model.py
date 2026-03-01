"""Utility script to download the configured HuggingFace model weights.

This script reads the model name from fhir_report.core.config.Settings
and then downloads the model weights so they are available in the
local HuggingFace cache.

Usage
-----
    HF_MODEL_NAME="some/model" python load_model.py

If HF_MODEL_NAME is not set, it falls back to the default configured
in fhir_report.core.config. If the model name is disabled (e.g. set to
"none"/"dummy"), the script exits without doing anything.
"""

from __future__ import annotations

from fhir_report.core.config import settings


def download_model() -> None:
    """Download the configured HuggingFace model.

    Prefer using huggingface_hub.snapshot_download (downloads repo files
    without instantiating the model). If huggingface_hub is not available,
    fall back to creating a lightweight transformers model instance, which
    also triggers a download of the weights.
    """

    model_name = settings.hf_model_name

    if not model_name:
        print("No HF model configured (HF_MODEL_NAME unset/disabled). Nothing to download.")
        return

    print(f"Using HuggingFace model: {model_name}")

    # First, try the more direct and lightweight snapshot download.
    try:
        from huggingface_hub import snapshot_download

        cache_dir = snapshot_download(repo_id=model_name)
        print(f"Model snapshot downloaded to: {cache_dir}")
        return
    except ImportError:
        print("huggingface_hub not installed; falling back to transformers model loading.")
    except Exception as exc:  # pragma: no cover - best-effort logging
        print(f"snapshot_download failed ({exc!r}); falling back to transformers model loading.")

    # Fallback: create a dummy model/tokenizer instance. This will also
    # download weights and config into the local HF cache.
    try:
        from transformers import AutoModelForCausalLM, AutoTokenizer

        print("Downloading model and tokenizer via transformers...")
        _ = AutoTokenizer.from_pretrained(model_name)
        _ = AutoModelForCausalLM.from_pretrained(model_name)
        print("Download completed via transformers.")
    except Exception as exc:  # pragma: no cover - best-effort logging
        print(f"Failed to download model via transformers: {exc!r}")


if __name__ == "__main__":
    download_model()
