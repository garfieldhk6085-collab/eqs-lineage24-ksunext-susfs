#!/usr/bin/env python3
"""Verify modversions CRCs and vermagic of stock vendor_boot .ko modules against built kernel."""
import glob
import os
import struct
import subprocess
import sys


def parse_ko_versions(ko_path):
    """Extract (symbol_name, crc) pairs from ELF __versions section and vermagic from .modinfo."""
    # Read ELF section headers using llvm-objcopy/readelf/python struct (64-bit little-endian ELF)
    data = open(ko_path, "rb").read()
    if data[:4] != b"\x7fELF" or data[4] != 2 or data[5] != 1:
        raise ValueError(f"Not ELF64 LE: {ko_path}")
    e_shoff = struct.unpack_from("<Q", data, 40)[0]
    e_shentsize, e_shnum, e_shstrndx = struct.unpack_from("<HHH", data, 58)
    shstr_off, shstr_size = struct.unpack_from("<QQ", data, e_shoff + e_shstrndx * e_shentsize + 24)
    shstrtab = data[shstr_off : shstr_off + shstr_size]

    versions = []
    vermagic = None
    scmversion = None
    for i in range(e_shnum):
        ent = e_shoff + i * e_shentsize
        sh_name, sh_type, sh_flags, sh_addr, sh_offset, sh_size = struct.unpack_from("<IIQQQQ", data, ent)
        name_end = shstrtab.find(b"\x00", sh_name)
        name = shstrtab[sh_name:name_end].decode("utf-8", "replace")
        if name == "__versions":
            sec = data[sh_offset : sh_offset + sh_size]
            # struct modversion_info { unsigned long crc; char name[56]; } -> 64 bytes on arm64
            for off in range(0, len(sec), 64):
                if off + 64 > len(sec):
                    break
                crc = struct.unpack_from("<Q", sec, off)[0] & 0xFFFFFFFF
                sym = sec[off + 8 : off + 64].split(b"\x00", 1)[0].decode("utf-8", "replace")
                if sym:
                    versions.append((sym, crc))
        elif name == ".modinfo":
            sec = data[sh_offset : sh_offset + sh_size]
            for item in sec.split(b"\x00"):
                s = item.decode("utf-8", "replace")
                if s.startswith("vermagic="):
                    vermagic = s.split("=", 1)[1]
                elif s.startswith("scmversion="):
                    scmversion = s.split("=", 1)[1]
    return vermagic, scmversion, versions


def main():
    ko_dir = sys.argv[1]
    symvers_path = sys.argv[2] if len(sys.argv) > 2 else None
    release_path = sys.argv[3] if len(sys.argv) > 3 else None

    ko_files = sorted(glob.glob(os.path.join(ko_dir, "**", "*.ko"), recursive=True))
    print(f"Found {len(ko_files)} .ko modules in {ko_dir}")

    # Collect required symbols across all .ko modules (note: some symbols come from other .ko modules!)
    mod_reqs = {}
    vermagics = set()
    scmversions = set()
    for ko in ko_files:
        vm, scm, vers = parse_ko_versions(ko)
        if vm:
            vermagics.add(vm)
        if scm:
            scmversions.add(scm)
        mod_reqs[os.path.basename(ko)] = vers

    print("Stock vermagics:", vermagics)
    print("Stock scmversions:", scmversions)
    unique_syms = {}
    for mod, vers in mod_reqs.items():
        for sym, crc in vers:
            unique_syms.setdefault(sym, set()).add(crc)
    print(f"Total unique required symbols across {len(ko_files)} modules: {len(unique_syms)}")

    if not symvers_path:
        return

    # Load Module.symvers from built kernel (vmlinux + built-in/in-tree modules)
    built_syms = {}
    with open(symvers_path, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split("\t")
            if len(parts) >= 3:
                crc = int(parts[0], 16) & 0xFFFFFFFF
                sym = parts[1]
                owner = parts[2]
                built_syms[sym] = (crc, owner)
    print(f"Loaded {len(built_syms)} exported symbols from {symvers_path}")

    if release_path and os.path.exists(release_path):
        built_rel = open(release_path).read().strip()
        print(f"Built kernel.release: {built_rel}")
        for vm in vermagics:
            stock_rel = vm.split()[0]
            if stock_rel != built_rel:
                print(f"ERROR: vermagic kernel release mismatch! stock={stock_rel} built={built_rel}")
                sys.exit(2)
            else:
                print(f"OK: kernel release matches stock vermagic ({built_rel})")

    # Check every symbol that exists in vmlinux (or built kernel Module.symvers)
    matched = 0
    mismatched = []
    not_in_vmlinux = []
    for sym, stock_crcs in sorted(unique_syms.items()):
        if sym in built_syms:
            built_crc, owner = built_syms[sym]
            if built_crc in stock_crcs:
                matched += 1
            else:
                mismatched.append((sym, owner, [hex(c) for c in stock_crcs], hex(built_crc)))
        else:
            not_in_vmlinux.append(sym)

    print(f"\n=== ABI / MODVERSIONS VERIFICATION SUMMARY ===")
    print(f"  Matched vmlinux/in-tree CRCs : {matched}")
    print(f"  Mismatched CRCs              : {len(mismatched)}")
    print(f"  External-module symbols      : {len(not_in_vmlinux)} (exported by other vendor .ko, not vmlinux)")

    if mismatched:
        print("\nCRITICAL MISMATCHES:")
        for sym, owner, scrcs, bcrc in mismatched[:50]:
            print(f"  {sym} ({owner}): stock={scrcs} vs built={bcrc}")
        sys.exit(1)
    else:
        print("SUCCESS: 100% of vmlinux/in-tree symbols match stock vendor_boot module CRCs!")


if __name__ == "__main__":
    main()
