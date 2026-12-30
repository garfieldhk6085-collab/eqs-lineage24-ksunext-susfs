### AnyKernel3 Ramdisk Mod Script
## Configured for Motorola Edge 30 Ultra / Moto X30 Pro (eqs) - LineageOS 24.0 (GKI v4)

### AnyKernel setup
# global properties
properties() { '
kernel.string=LineageOS 24.0 eqs 5.10.276 + KernelSU-Next + SUSFS v2.4.0 + FUSE-BPF + BBR + CAKE + BTF + BBG
do.devicecheck=1
do.modules=0
do.systemless=1
do.cleanup=1
do.cleanuponabort=0
device.name1=eqs
device.name2=EQS
device.name3=
device.name4=
device.name5=
supported.versions=
supported.patchlevels=
supported.vendorpatchlevels=
'; } # end properties

# boot shell variables
BLOCK=boot;
IS_SLOT_DEVICE=1;
RAMDISK_COMPRESSION=auto;
PATCH_VBMETA_FLAG=auto;

# import functions/variables and setup patching - see for reference (DO NOT REMOVE)
. tools/ak3-core.sh;

# boot install (GKI header v4: only swap kernel Image, preserve stock ramdisk untouched)
split_boot;
flash_boot;
## end boot install
