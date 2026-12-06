# CoreNAS test releases

This directory contains manually built test artifacts, not production NAS
releases. The current demo image is an independent Debian-native CoreNAS
inventory-only boot test. It is not TrueNAS, does not include TrueNAS code, and
does not install or manage storage.

Build from the repository root with: deploy/debian/build.sh --build

The builder records a SHA-256 sidecar and a small manifest beside the ISO. The
artifact uses the selected build host's Linux kernel and is intended for a
disposable UEFI x86_64 VM or spare test machine only. Version 0.1.0 has been
boot-tested through GRUB and the CoreNAS initramfs with QEMU 10.2.1 and OVMF;
it has not yet been tested on the Lenovo M72e.
