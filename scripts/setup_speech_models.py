"""Download the approved local wake-word and tiny English speech models."""

from __future__ import annotations

from pathlib import Path
import tarfile
import urllib.request


MODEL_ROOT = Path("models")
KWS_NAME = "sherpa-onnx-kws-zipformer-zh-en-3M-2025-12-20"
KWS_URL = (
    "https://github.com/k2-fsa/sherpa-onnx/releases/download/kws-models/"
    f"{KWS_NAME}.tar.bz2"
)


def main() -> int:
    MODEL_ROOT.mkdir(exist_ok=True)
    kws_dir = MODEL_ROOT / KWS_NAME
    if not kws_dir.exists():
        archive = MODEL_ROOT / f"{KWS_NAME}.tar.bz2"
        print(f"Downloading wake-word model to {archive} ...")
        urllib.request.urlretrieve(KWS_URL, archive)
        print("Extracting wake-word model ...")
        with tarfile.open(archive, "r:bz2") as bundle:
            bundle.extractall(MODEL_ROOT, filter="data")
    else:
        print("Wake-word model already present.")

    from sherpa_onnx import text2token

    keyword_tokens = text2token(
        ["HEY FREDDIE"],
        tokens=str(kws_dir / "tokens.txt"),
        tokens_type="phone+ppinyin",
        lexicon=str(kws_dir / "en.phone"),
    )
    if not keyword_tokens:
        raise RuntimeError("HEY FREDDIE is not supported by the wake-word lexicon")
    (MODEL_ROOT / "keywords.txt").write_text(
        " ".join(keyword_tokens[0]) + " :2.5 #0.10 @HEY_FREDDIE\n",
        encoding="utf-8",
    )
    print("Hey Freddie keyword tokens are ready.")

    print("Preparing tiny.en transcription model ...")
    from faster_whisper import WhisperModel

    WhisperModel(
        "tiny.en",
        device="cpu",
        compute_type="int8",
        download_root=str(MODEL_ROOT / "faster-whisper"),
    )
    print("Local speech models are ready.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
