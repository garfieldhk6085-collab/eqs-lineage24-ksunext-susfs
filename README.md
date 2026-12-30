# Motorola Edge 30 Ultra / Moto X30 Pro (`eqs`) — LineageOS 24.0 Kernel (KernelSU-Next + SUSFS v2.4.0 + FUSE-BPF)

Custom GKI kernel & repacked `boot.img` for **Motorola Edge 30 Ultra / Moto X30 Pro (`eqs`, SM8475 / Snapdragon 8+ Gen 1)** running **official LineageOS 24.0 (`2026-12-24`)**.

Built with **zero ABI / KMI breakage** — verified mathematically against all **332** stock kernel modules from official `vendor_boot.img` (`2,466 / 2,466` `vmlinux` symbol CRCs match, `0` mismatches, exact `vermagic`).

## Downloads

Direct download links (also linked from [Releases](https://github.com/garfieldhk6085-collab/eqs-lineage24-ksunext-susfs/releases/latest)):

- [**`boot-eqs-lineage24.0-20261224-ksunext-susfs.img.zip`**](https://github.com/garfieldhk6085-collab/eqs-lineage24-ksunext-susfs/raw/main/releases/boot-eqs-lineage24.0-20261224-ksunext-susfs.img.zip) (21 MB zip → extracts exact 96 MB `boot-eqs-lineage24.0-20261224-ksunext-susfs.img` + `SHA256SUMS.txt`) — Repacked from official LineageOS 24.0 `2026-12-24` `boot.img` (Header v4, stock ramdisk preserved byte-for-byte, matching AVB hash footer). Unzip and `fastboot flash boot`.
- [**`AnyKernel3-eqs-5.10.276-ksunext-susfs-v2.4.0.zip`**](https://github.com/garfieldhk6085-collab/eqs-lineage24-ksunext-susfs/raw/main/releases/AnyKernel3-eqs-5.10.276-ksunext-susfs-v2.4.0.zip) (21 MB) — Universal `eqs` GKI v4 flashable zip (`split_boot`/`flash_boot`, swaps kernel `Image` only, preserves device ramdisk).
- [**`Image`**](https://github.com/garfieldhk6085-collab/eqs-lineage24-ksunext-susfs/raw/main/releases/Image) (44 MB) — Bare ARM64 kernel image.
- [**`SHA256SUMS.txt`**](https://github.com/garfieldhk6085-collab/eqs-lineage24-ksunext-susfs/raw/main/SHA256SUMS.txt) — Checksums for all artifacts.

## Build Provenance

| Component | Source / Version |
| :--- | :--- |
| **Base Kernel** | [`LineageOS/android_kernel_motorola_sm8475`](https://github.com/LineageOS/android_kernel_motorola_sm8475) (`lineage-24.0` @ `d858a46d18fd37e43334077bc3f0f29486eeb9ca`, Linux `5.10.276`) |
| **Stock Base Image** | Official LineageOS 24.0 `2026-12-24` `eqs` (`boot.img` SHA256 `50f5a81480cdaec5b174045d53eb09e35582b527110a9b6359abe222d6a595fc`) |
| **Kernel Release (`uname -r`)** | `5.10.276-android13-0-gd858a46d18fd` |
| **Compiler Toolchain** | Official AOSP `clang-r596125` (Clang 22.0.2 + LLD 22.0.2, matching stock LineageOS 24.0) with `CONFIG_LTO_CLANG_THIN=y` + `CONFIG_CFI_CLANG=y` + `CONFIG_CFI_CLANG_SHADOW=y` |
| **KernelSU** | [`pershoot/KernelSU-Next`](https://github.com/pershoot/KernelSU-Next) (`dev-susfs` @ `62558ad7548f`, version `33778` / tag `v3.4.2`, with embedded `preinit` runner) |
| **SUSFS** | [`simonpunk/susfs4ksu`](https://gitlab.com/simonpunk/susfs4ksu) (`gki-android12-5.10` `v2.4.0` + pershoot compatibility cherry-picks `63b9e379`, `fc2d95b7`, `20d0096f`) |
| **Baseband Guard** | [`vc-teahouse/Baseband-guard`](https://github.com/vc-teahouse/Baseband-guard) (`48d9fdea`, registered in `CONFIG_LSM`) |
| **FUSE-BPF** | `5.10.276` backport (`patches/0001-fuse-bpf-backport-5.10.276.patch`) |
| **USB-Arsenal** | [`ravindu644/USB-Arsenal`](https://github.com/ravindu644/USB-Arsenal) (`8bbfc5f3`, `5.10` patches `0001`, `0002`, `0003`, `0005`) |

## Enabled Features (All Zero-ABI-Break)

- **KernelSU-Next + Full SUSFS v2.4.0**: `SUS_PATH`, `SUS_MOUNT`, `SUS_KSTAT`, `SPOOF_UNAME`, `ENABLE_LOG`, `HIDE_KSU_SUSFS_SYMBOLS` (verified `0` KSU/SUSFS symbols remaining in kallsyms table), `SPOOF_CMDLINE_OR_BOOTCONFIG`, `OPEN_REDIRECT`, `SUS_MAP`, `PRIORITY_UID_FILTER`
- **Baseband Guard LSM**: Protects critical modem/persist partitions from accidental or malicious overwrites
- **Android `/sdcard` Storage Acceleration**: `CONFIG_FUSE_BPF=y` (automatically detected and enabled by LineageOS 24.0 `vold` via `/sys/fs/fuse/features/fuse_bpf`)
- **Networking & Transparent Proxy**: Default **TCP BBR** (`CONFIG_TCP_CONG_BBR=y` + `CONFIG_DEFAULT_BBR=y`, paired with stock `CONFIG_NET_SCH_FQ=y`), **`NET_SCH_CAKE`**, full **IPSet** + `NETFILTER_XT_SET`, hotspot **TTL/HL** targets (`NETFILTER_XT_TARGET_HL`, `IP_NF_TARGET_TTL`, `IP6_NF_TARGET_HL`), `NETFILTER_XT_MATCH_ADDRTYPE`
- **Filesystems & Virtual NICs**: **SquashFS** (XZ/ZSTD/LZ4/ZLIB/XATTR), **tmpfs XATTR + POSIX ACL**, **MACVLAN**, **IPVLAN** (L2/L3 safe mode with `IPVLAN_L3S` disabled to avoid `CONFIG_NET_L3_MASTER_DEV` breaking `struct net_device` ABI), **VXLAN**
- **eBPF / CO-RE**: `CONFIG_DEBUG_INFO_BTF=y` (`.BTF` ~5.25 MB embedded for `/sys/kernel/btf/vmlinux`), `CONFIG_BPF_STREAM_PARSER=y`, `UPROBES`/`UPROBE_EVENTS`
- **USB Utilities**: USB-Arsenal CD-ROM/DVD ISO & HID gadget patches + USB Serial drivers (`CH341`, `CP210X`, `FTDI_SIO`, `PL2303`)

## Verification Summary

- **Stock `vendor_boot.img` Modules Checked**: 332 `.ko` modules
- **Matched `vmlinux` Symbol CRCs**: `2,466 / 2,466` (`0` mismatches)
- **`vermagic`**: `5.10.276-android13-0-gd858a46d18fd` (exact match)
- **KSU/SUSFS Symbols in Embedded `kallsyms`**: `0` (521 symbols in `System.map`, 100% stripped from `/proc/kallsyms`)
- **Embedded `IKCONFIG`**: All 44 target configs verified in final `Image` binary
- **Round-Trip Boot Image Check**: Kernel `Image` and stock ramdisk verified byte-identical after unpack

## Flashing & Post-Boot Verification

> Back up your current `boot` partition before flashing.

```bash
# Option A: fastboot (for official LineageOS 24.0 2026-12-24)
fastboot flash boot boot-eqs-lineage24.0-20261224-ksunext-susfs.img
fastboot reboot

# Option B: flash AnyKernel3-eqs-5.10.276-ksunext-susfs-v2.4.0.zip via Horizon Kernel Flasher / Recovery
```

After booting, verify in a root shell:

```bash
uname -r                                  # 5.10.276-android13-0-gd858a46d18fd
cat /sys/fs/fuse/features/fuse_bpf        # supported
getprop ro.fuse.bpf.is_running            # true
sysctl net.ipv4.tcp_congestion_control    # bbr
ls -lh /sys/kernel/btf/vmlinux            # ~5.25M
grep -iE "susfs|ksu_" /proc/kallsyms      # empty (all hidden)
dmesg | grep -iE "susfs|baseband_guard"   # confirm initialization
```

## SHA256 Checksums

```
cd2e32d691d1d4e5164bb7ee7ee4e39c3f3d5e299aab9feff15d3d7c34daae7a  boot-eqs-lineage24.0-20261224-ksunext-susfs.img
a122eca6cddf9d2b2e0597b516ad5eb4c8ec195f68d8ed28e97f8dd93fd59579  AnyKernel3-eqs-5.10.276-ksunext-susfs-v2.4.0.zip
66f6d41f61d8ac8332a1c87d0dfcee36a4e2ddd216a5673da623d89e89c46a74  Image
```
