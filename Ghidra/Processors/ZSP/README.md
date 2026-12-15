# VeriSilicon ZSP Nano

`ZSP:LE:32:Nano` models the ZSP instruction encodings recovered from
`07_green_v3_G_type08_off0047e280.bin`. Import the image as **Raw Binary** at
`0x90002a00`, its load address in the BUND manifest. The Nano processor spec
provides entry symbols for the vector table. The reset vector branches to
`0x90002b98`, which calls the startup routine at `0x9001b748`.

Ghidra can upgrade programs saved with the previous language ID to
`ZSP:LE:32:Nano` when you open them with this module.

## Processor identification

**ZSP G5 (ZSPNano family) is the leading attribution.** Firmware strings
`zsp_interrupt.c`, `zsp_timer.c`, and `zsp_utils.c` identify the ZSP family.
The vector table uses little-endian halfwords and 16-byte slots. The encoded
reset branch (`8e00 00cc` as halfwords) differs from the single-halfword ZSP400
branch in the G1 opcode table. The firmware image uses 32-bit byte addresses
throughout and has a three-halfword literal load. The published ZSP500 G2
description covers 16- and 32-bit instruction encodings. VeriSilicon's
*ZSP840 Digital Signal Processor Core Technical Manual* (May 2009,
§10.4.1, p. 10-6) describes the same two widths for that G3 core. This
reference is available as an indexed excerpt. Its PDF mirror returns HTTP 403.
VeriSilicon lists ZSPNano under G5 and describes it as a 4 GB-addressable core for
always-on MCU and DSP applications. Exact identification still requires a
matching G4/G5 opcode reference, a known-target G5 build, or SoC documentation
that names the installed core. [ZSP400 architecture manual, opcode table in §8.3](https://www.datasheetarchive.com/datasheet/ZSP400/LSI-Logic?term=ZSP400&version=1) ·
[ZSP500 instruction set](https://www.bdti.com/MyBDTI/pubs/zsp500_summary_report.pdf#page=2) ·
[VeriSilicon generation list](https://verisilicon.com/en/ZSPSDKLicenseRequest) ·
[ZSPNano product description](https://www.verisilicon.com/en/IPPortfolio/ZSPNano)

The extracted RunCam Thumb Pro W and Lenovo ThinkSmart Cam V37M recovery
payloads yielded no corroborating instruction stream. [VeriSilicon's iCatch V37 announcement](https://www.verisilicon.com/en/PressRelease/VIP9000andZSPAdoptedbyiCatch) ·
[RunCam recovery package](https://support.runcam.com/hc/en-us/articles/10430391918103-How-to-flash-Thumb-Pro-W-NEW-VERSION-BIGGER-FOV-via-computer-when-it-could-not-be-turned-on) ·
[Lenovo recovery package](https://smartsupport.lenovo.com/us/en/products/smart/smart-collaboration/thinksmart-cam/downloads/ds559478-lenovo-thinksmart-cam-recovery-firmware-for-windows-11-version-21h2-or-later-10-64-bit-version-19h2-or-later-thinksmart-cam)

## Encoding evidence

The long branch displacement is a signed 23-bit halfword count, based on the
address of the opcode. Its high seven bits occupy the opcode's low seven bits.
A literal load stores value bits 15:0 in the second halfword, 17:16 in opcode
bits 4:3, and 31:18 in the low 14 bits of the third halfword. Opcode bit 5
selects between the address-register bank and the operand-register pairs. The
low three bits select a register within the bank.

| File offset | Little-endian halfwords | Decoded result |
| --- | --- | --- |
| `0x0000` | `8e00 00cc` | Reset branches to file offset `0x0198` |
| `0x003a` | `ce00 00b7` | Delayed branch to common interrupt handler at `0x01a8` |
| `0x0198` | `8c00 c5d8` | Call to file offset `0x18d48` |
| `0x0590` | `8c7f ffb9` | Backward call to file offset `0x0502` |
| `0x7db6` | `c828 76cc 2400` | Load `0x900176cc` into `r0r1`, the target of the following indirect call |
| `0xf928` | `c804 9181 2400` | Load the address of `zsp_interrupt.c` into `a4` |
| `0x18d4e` | `c811 00d8 2404` | Load `0x901200d8` into `a1` |

Short unconditional branches add twice a signed 9-bit displacement to
the opcode address. In the interrupt dispatch code, short branches at
`0x02da`, `0x02e0`, and `0x02e6` all converge on `0x030a`. The eight
little-endian code pointers at `0x068a` are the dispatch table. Repeated
`00c0` words and zero padding remain opaque.

| File offset | Little-endian halfwords | Decoded result |
| --- | --- | --- |
| `0x028a` | `98d0 0007` | Conditional skip to `0x0298` around the indirect dispatch |
| `0x1087c` | `0174` | Short branch backward to `0x10764` |
| `0x16cbc` | `0088` | Short branch forward to `0x16dcc` |
| `0x19b78` | `8d00 09af` | Call the routine at `0x1aed6`, which ends in `ret` |
| `0x18e9e` | `d800 0004` | Delayed indirect branch through `r4r5` |
| `0x0b768` | `8464 ffce` | Add `-0x32` to address register `a4` |
| `0x09f8e` | `824b 0001` | Increment `r11` in a load, increment, store sequence |
| `0x0b5a2` | `8084 ff00 80a4 0025` | Mask the low byte of `r4`, then set it to `0x25` |

The first halfwords `8460`–`8467` select an address register for a
sign-extended immediate add. The `824x`, `808x`, and `80ax` forms use
the low nibble to select a 16-bit operand register for ADD, AND, and OR.
Their register results are modeled. Flag effects remain unresolved.

## Scope

The spec provides p-code for recovered literal moves, immediate arithmetic,
calls, branches, return forms, and base-plus-offset memory accesses. Nano
loads and stores cover 8-bit, 16-bit, 32-bit, and 64-bit transfers. Conditional
branches read comparison flags, test registers directly, or update hardware
loop counters. Repeat packets and unrecognized branch selectors still use
opaque p-code. Other instruction families with inferred widths appear as `op16`
and `op32` with their raw halfwords. The opaque long transfer forms also
display their computed target. Their effects, additional delay-slot forms, and the full
calling convention still need validation. Control-flow analysis and
decompilation are incomplete in those regions.

The compiler spec uses `a4` and `a5` for the first two typed pointer
arguments. At `0x9000b026`–`0x9000b030`, a caller stages a source-file
address in `a4` and a stack-loaded value in `a5` before calling the
diagnostic routine. Separate evidence comes from `0x9001338c`, where the
callee dereferences `a4` at `0x9001339a` and copies `a5` at `0x900133b0`.
Ghidra's generic constant propagation probes integer argument storage at
calls without signatures, so those calls can still miss pointer references.

See the [opcode reference](opcode-reference.md) for the documented G1 map,
the Nano memory and stack encodings, and the register transfers and
40-bit accumulator shifts recovered from the context save and device
emulation routines.

The [Nano instruction set reference](../../../docs/zsp-nano-isa-reference.pdf)
includes the firmware encoding overview, the decoder's constructor patterns,
and a first-halfword allocation map with opaque and undecoded ranges.

The [reverse-engineering guide](reverse-engineering-guide.md) walks through
recovering an opcode from the firmware sample and verifying its SLEIGH p-code.

A fresh Ghidra 12.2 analysis recognized 11,012 of 11,088 listed instructions
in the firmware image. Of those, 10,271 lift without an opaque p-code operation.
The 76 fallback occurrences span 61 opcode-and-length combinations and
70 distinct full byte sequences. These counts depend on the code discovered
by Ghidra. The ranked opcode report lists the occurrence count and first
address for each combination. [Ranked opcode report](../../../docs/zsp-nano-unmodeled-opcodes.tsv)

The standard Ghidra source build compiles the module with
`gradle :ZSP:sleighCompile`. To compile it using an existing Ghidra installation,
run the following from the repository root.

```sh
"$GHIDRA_INSTALL_DIR/support/sleigh" \
  Ghidra/Processors/ZSP/data/languages/zsp-nano.slaspec
```

The following command launches stock Ghidra 12.2 with the compiled language
from the repository root.

```sh
GHIDRA_JAVA_OPTIONS="-Dghidra.external.modules=$PWD/Ghidra/Processors/ZSP" \
  "$GHIDRA_INSTALL_DIR/ghidraRun"
```
