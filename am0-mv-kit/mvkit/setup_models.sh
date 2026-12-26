#!/usr/bin/env bash
# align.py が使うモデルと Python パッケージを用意する。
#   bash mvkit/setup_models.sh [モデルを置く場所]     （既定: このキットの mvkit_models/）
# 取得元は k2-fsa/sherpa-onnx の GitHub Releases。合計で約 300 MB。
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"
DEST="${1:-$HERE/../mvkit_models}"
BASE=https://github.com/k2-fsa/sherpa-onnx/releases/download
mkdir -p "$DEST/_dl"

python3 -m pip install --quiet numpy onnxruntime sherpa-onnx sudachipy sudachidict-core pykakasi || echo "pip で入らないものがありました（無くても、精度を落として動きます）"

fetch() { # url outfile
  if [ -s "$2" ]; then echo "あり: $2"; return 0; fi
  curl -L --fail --retry 5 --retry-delay 3 --connect-timeout 30 -sS -o "$2.part" "$1" && mv "$2.part" "$2" && echo "取得: $2"
}
untar() { # 絶対パスや .. を含む書庫は展開しない
  if tar -tjf "$1" | grep -E '(^/|(^|/)\.\.(/|$))' >/dev/null; then echo "展開しません（危険なパス）: $1"; return 1; fi
  tar -xjf "$1" -C "$DEST" --no-same-owner --no-same-permissions
}

# 1. 歌声の聞き取り（SenseVoice）
SV=sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2024-07-17
if [ ! -s "$DEST/$SV/model.int8.onnx" ]; then
  fetch "$BASE/asr-models/$SV.tar.bz2" "$DEST/_dl/$SV.tar.bz2" && untar "$DEST/_dl/$SV.tar.bz2"
fi
# 2. 歌声と伴奏を分ける（UVR MDX-Net。無いときの予備に Spleeter）
mkdir -p "$DEST/UVR_MDXNET_9482"
fetch "$BASE/source-separation-models/UVR_MDXNET_9482.onnx" "$DEST/UVR_MDXNET_9482/UVR_MDXNET_9482.onnx"
SP=sherpa-onnx-spleeter-2stems-fp16
if [ ! -s "$DEST/$SP/vocals.fp16.onnx" ]; then
  fetch "$BASE/source-separation-models/$SP.tar.bz2" "$DEST/_dl/$SP.tar.bz2" && untar "$DEST/_dl/$SP.tar.bz2"
fi
echo "モデルの場所: $DEST"
ls "$DEST"
