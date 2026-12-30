#!/usr/bin/env bash
set -euo pipefail

# Repack official LineageOS 24.0 eqs boot.img (header v4 + AVB hash footer) with new kernel Image
STOCK_BOOT="${1:-/home/antigravity/eqs-susfs/stock/boot-20261224.img}"
NEW_IMAGE="${2:-/home/antigravity/eqs-susfs/out/arch/arm64/boot/Image}"
OUT_DIR="${3:-/home/antigravity/eqs-susfs/dist}"
OUT_BOOT="${OUT_DIR}/boot-eqs-lineage24.0-20261224-ksunext-susfs.img"
OUT_AK3="${OUT_DIR}/AnyKernel3-eqs-5.10.276-ksunext-susfs-v2.4.0.zip"

MKBOOTIMG="/home/antigravity/eqs-susfs/tools/mkbootimg/mkbootimg.py"
UNPACK="/home/antigravity/eqs-susfs/tools/mkbootimg/unpack_bootimg.py"
AVBTOOL="/home/antigravity/eqs-susfs/tools/avb/avbtool.py"
AK3_DIR="/home/antigravity/eqs-susfs/tools/AnyKernel3"

mkdir -p "$OUT_DIR"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

echo "[1/4] Unpacking stock boot.img..."
python3 "$UNPACK" --boot_img "$STOCK_BOOT" --out "$WORK/unpacked" --format=mkbootimg > "$WORK/args.txt"
cat "$WORK/args.txt"

echo "[2/4] Building new boot.img (header v4, preserving stock ramdisk & header fields)..."
python3 "$MKBOOTIMG" \
  --header_version 4 \
  --os_version 17.0.0 \
  --os_patch_level 2026-12 \
  --kernel "$NEW_IMAGE" \
  --ramdisk "$WORK/unpacked/ramdisk" \
  --cmdline '' \
  --output "$OUT_BOOT"

echo "[3/4] Adding LineageOS-matching AVB hash footer (partition_size=100663296, algorithm=NONE)..."
python3 "$AVBTOOL" add_hash_footer \
  --image "$OUT_BOOT" \
  --partition_size 100663296 \
  --partition_name boot \
  --prop "com.android.build.boot.os_version:17" \
  --prop "com.android.build.boot.fingerprint:motorola/lineage_eqs/eqs:17/CP2A.260605.016/8ddcee5288:userdebug/release-keys" \
  --prop "com.android.build.boot.security_patch:2026-08-01"

echo "[4/4] Packaging AnyKernel3 zip & copying bare Image..."
cp "$NEW_IMAGE" "$OUT_DIR/Image"
rm -rf "$WORK/ak3"
cp -a "$AK3_DIR" "$WORK/ak3"
rm -rf "$WORK/ak3/.git" "$WORK/ak3/.github" "$WORK/ak3/patch"/* "$WORK/ak3/ramdisk"/*
cp "$NEW_IMAGE" "$WORK/ak3/Image"
(cd "$WORK/ak3" && zip -r9q "$OUT_AK3" .)

echo "=== Repack Verification ==="
python3 "$AVBTOOL" info_image --image "$OUT_BOOT"
ls -lh "$OUT_BOOT" "$OUT_AK3" "$OUT_DIR/Image"
sha256sum "$OUT_BOOT" "$OUT_AK3" "$OUT_DIR/Image"
