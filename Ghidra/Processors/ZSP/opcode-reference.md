# ZSP Nano opcode reference

The December 2001 *ZSP400 Digital Signal Processor Architecture* manual lists
the **G1** encodings in §8.3, tables 8.12–8.21. The tables below give their
primary masks and secondary selectors. §8.4 describes the operands and flag
effects for each instruction. [ZSP400 architecture manual](https://www.datasheetarchive.com/datasheet/ZSP400/LSI-Logic?term=ZSP400&version=1)

For Nano, the G1 table is a comparison reference. The firmware reset starts
with `8e00 00cc` and branches to file offset `0x0198`. G1 assigns `8e00`
to the 16-bit `max` family. The firmware's `c804 9181 2400` loads `0x90009181`,
while G1 reserves the `c8xx` selector. The ZSP840 core manual refers to a
separate *ZSP G3 Instruction Set Technical Manual* for detailed instruction
tables. A complete public encoding table for the candidate G5/ZSPNano core
remains unverified. [ZSP840 §7.1](https://picture.iczhiku.com/resource/eetop/sykEaAzddZhzrBmN.pdf#page=134) · [VeriSilicon generation list](https://verisilicon.com/en/ZSPSDKLicenseRequest)

## ZSP400 primary encoding map

A row applies when `word & mask == value`. The masks select opcode families.
Operand restrictions and reserved subselectors still apply. Values are
halfwords in hexadecimal.

| Mask | Value | Instruction family |
| --- | --- | --- |
| `f000` | `0000` | `br` relative |
| `f000` | `1000` | `call` relative |
| `f000` | `2000` | `movl` to operand register |
| `f000` | `3000` | `movh` to operand register |
| `f000` | `4000` | Conditional branches and hardware loops |
| `f000` | `5000` | MAC group, selector `op0` |
| `f000` | `6000` | Stores, selector `op1` |
| `f000` | `7000` | Loads, selector `op1` |
| `f000` | `8000` | Short ALU, selector `op2` |
| `f011` | `9000` | Extended register ALU, selector `op3` |
| `f000` | `a000` | Short immediate, selector `op4` |
| `f810` | `b000` | Extended ALU, selector `op5` |
| `fe00` | `b800` | `mov` from control register to operand register |
| `fe00` | `ba00` | `mov` from operand register to control register |
| `ff00` | `bc00` | `mov` between operand registers |
| `ffff` | `bf01` | `ret` |
| `ffff` | `bf02` | `reti` |
| `f000` | `c000` | Miscellaneous, selector `op6` |
| `f800` | `d000` | `movl` to control register |
| `f800` | `d800` | `movh` to control register |
| `f000` | `e000` | MAC group, selector `op7` |

The remaining primary patterns are reserved. These include `fxxx`,
`bdxx`, `bexx`, the remaining `bfxx` words, odd pair selectors in
`9xxx`, and `b0xx`–`b7xx` with bit 4 set.

### Conditional branches and hardware loops

Table 8.13 assigns bits 11–9 to the selector. Each enabled selector lists
two instructions, and the relative displacement occupies the low byte.
The polarity of bit 8 remains unspecified in the table.

| Bits 11–9 | Instructions |
| --- | --- |
| `0` | `bz`, `bnz` |
| `1` | `bge`, `blt` |
| `2` | `bgt`, `ble` |
| `3` | `bov`, `bnov` |
| `4` | `bc`, `bnc` |
| `5` | Reserved |
| `6` | `agn2`, `agn3` |
| `7` | `agn0`, `agn1` |

### MAC, ALU, immediate, and miscellaneous selectors

`op0`, `op2`, `op3`, `op4`, `op6`, and `op7` use bits 11–8. `op5`
uses bits 10–8.

| Selector | MAC `op0` | Short ALU `op2` | Extended register ALU `op3` | Short immediate `op4` | Extended ALU `op5` | Misc. `op6` | MAC `op7` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `0` | `mac.a` | `add` | `add.e` | `addsi` | `round.e` | `revb` | `vit_a` |
| `1` | `macn.a` | `cmp` | `cmp.e` | `cmp` | `cmp.e` immediate | Reserved | `vit_b` |
| `2` | `mul.a` | `shll` | `shll.e` | `shll` | `shll.e` immediate | Reserved | `padd.a` |
| `3` | `muln.a` | `shrl` | `shrl.e` | `shrl` | `shrl.e` immediate | Reserved | `psub.a` |
| `4` | `mac2.a` | `shla` | `shla.e` | `shla` | `shla.e` immediate | Reserved | `imul.a` |
| `5` | `cmacr.a` | `shra` | `shra.e` | `shra` | `shra.e` immediate | Reserved | `cmulr.a` |
| `6` | `dmac.a` | `sub` | `sub.e` | `mov` | `addc.e` | Reserved | `dmul.a` |
| `7` | `cmaci.a` | `norm` | `norm.e` | `call` register | `subc.e` | Reserved | `cmuli.a` |
| `8` | `mac.b` | `and` | `and.e` | `bitc` operand reg. | — | Reserved | Reserved |
| `9` | `macn.b` | `or` | `or.e` | `bits` operand reg. | — | Reserved | Reserved |
| `a` | `mul.b` | `xor` | `xor.e` | `biti` operand reg. | — | Reserved | `padd.b` |
| `b` | `muln.b` | `not` | `not.e` | `bitt` operand reg. | — | Reserved | `psub.b` |
| `c` | `mac2.b` | `abs` | `abs.e` | `bitc` control reg. | — | Reserved | `imul.b` |
| `d` | `cmacr.b` | `min` | `min.e` | `bits` control reg. | — | Reserved | `cmulr.b` |
| `e` | `dmac.b` | `max` | `max.e` | `biti` control reg. | — | Reserved | `dmul.b` |
| `f` | `cmaci.b` | `neg` | `neg.e` | `bitt` control reg. | — | `nop` | `cmuli.b` |

### Load and store selectors

`op1` uses bits 11–8. The first eight selectors encode a signed three-bit
offset. Table 8.15 assigns these remaining values.

| `op1` | Load | Store | Address update |
| --- | --- | --- | --- |
| `0`–`7` | `ld` | `st` | No update |
| `8` | `lddu` | `stdu` | +2 |
| `9` | `ldu` | `stu` | +1 |
| `a` | `ldu` | `stu` | +2 |
| `b` | `lddu` | `stdu` | −2 |
| `c` | `ldx` | `stx` | No update |
| `d` | `ldxu` | `stxu` | Indexed update |
| `e` | `ldu` | `stu` | −2 |
| `f` | `ldu` | `stu` | −1 |

Assembler forms such as `lda`, `movlh`, `br rX`, `halt`, `sleep`,
and `idle` expand to native instructions as documented in table 8.11.

## Nano loads and stores

The following encodings come from the firmware sample. Apply the mask and
value to the first little-endian halfword. Addresses are byte addresses
and the modeled forms have no implicit base-register update.

| Instruction bytes | Mask | Load | Store | Transfer | Byte displacement |
| --- | --- | --- | --- | --- | --- |
| 2 | `fe80` | `1a00` (`ld`) | `1c00` (`st`) | 16-bit operand register | First halfword bit 8 × 2 |
| 2 | `ff00` | `2000` (`ldd`) | `2500` (`std`) | 32-bit operand register pair | First halfword bits 4:3 × 4 |
| 2 | `ff01` | `2400` (`ldq`) | `2700` (`stq`) | Four consecutive 16-bit operand registers | First halfword bits 4:3 × 4 |
| 2 | `ff01` | `6400` (`ldq.d`) | `6700` (`stq.d`) | Same 64-bit transfer with one delay instruction | First halfword bits 4:3 × 4 |
| 4 | `fff8` | `9000` (`ld`) | `9400` (`st`) | 16-bit operand register | Signed second halfword bits 11:0 |
| 4 | `fff8` | `9010` (`ldd`) | `9410` (`std`) | 32-bit operand register pair | Signed second halfword bits 11:0 |
| 4 | `fff9` | `9030` (`ldq`) | `9430` (`stq`) | Four consecutive 16-bit operand registers | Signed second halfword bits 11:0 |
| 4 | `fff9` | `d030` (`ldq.d`) | `d430` (`stq.d`) | Same 64-bit transfer with one delay instruction | Signed second halfword bits 11:0 |
| 4 | `fff8` | `9060` (`ldbu`) | `9460` (`stb`) | Zero-extended byte load or low-byte store | Signed second halfword bits 11:0 |

In the two-byte `ld` and `st`, bits 6:4 select the address register and
bits 3:0 select the operand register. In the two-byte `ldd` and `std`,
bits 7:5 select the address register. Bits 2:0 select the operand register
pair, with the even register holding the low half. The compact `stq` uses the
same base and displacement, with bits 2:1 selecting the register group.
In the four-byte forms,
second-halfword bits 14:12 select the address register. First-halfword bits
2:0 select the register pair for transfers of up to 32 bits. Second-halfword
bit 15 selects the even or odd member for `ld`, `st`, `ldbu` and `stb`.
The modeled four-byte `ldd`, `std`, `ldq` and `stq` forms require that bit
to be clear. The 64-bit forms use first-halfword bits 2:1 to select the
group starting at `r0`, `r4`, `r8`, or `r12`. The lowest register holds the
lowest-addressed halfword.

| File offsets | Halfwords | Evidence |
| --- | --- | --- |
| `0x18d30`, `0x18d54` | `1c18`, `1a1a` | Startup writes the `0x5296` in `r8` and reads it into `r10` through `a1 = 0x901200d8`. |
| `0x14240`–`0x14250` | `1a4b` / `1c4b`, `1b4b` / `1d4b` | Alternate paths independently increment adjacent halfwords through `a4`. |
| `0x08978`, `0x0897e` | `20c3`, `25c3` | Reads the pair through `a6 = 0x901200c4`, sets bit 1 of `r6`, and writes the pair back. |
| `0x18cea`, `0x18cf0`, `0x18cf6` | `2534`, `252c`, `253c` | Initialization uses compact pair stores at `a1+8`, `a1+4`, and `a1+12` before the extended stores at offsets `0x10` and above. |
| `0x0b2de`, `0x0b2e6` | `9007 804c`, `9407 804c` | Matching accesses around `add r15,1` establish the odd-register selector. |
| `0x0a6be`, `0x0f448` | `27e4`, `27f2` | The assertion handler stores `r8`–`r11` at `[a7]`. The latter instruction stores `r4`–`r7` at `[a7+8]` after loading a quad from `[a5+0x64]`. |
| `0x09dc8`, `0x09dd0` | `9013 6030`, `9413 6030` | A register-pair read, bit set in `r6`, and writeback at `a6+0x30`. |
| `0x0d7a2` | `9010 4ffc` | The polling loop loads through `a4-4` with `a4 = 0x90120818`. |
| `0x09f8a`, `0x09f92` | `9065 804d`, `9465 804d` | A byte counter at `a0+0x4d` is read, incremented in `r11`, and written back. |
| `0x17f1a`, `0x17f1e` | `9060 8001`, `9060 0000` | Adjacent bytes from the table at `0x9000a054` go into `r1` and `r0`. The firmware also compares values from this family with `0x00ff`, for example at `0x0f6a2`–`0x0f6a6`. |

At `0x9000fc52`–`0x9000fc5a`, `9030 5001` and `9430 4025` copy
eight bytes from `[a5+1]` to `[a4+0x25]`. The following byte store writes
the next field at `[a4+0x2d]`. At `0x90019180`–`0x90019196`, three
load/store pairs copy consecutive fields at offsets `1`, `9`, and `0x11`.
The middle pair uses `9036` and `9436`, selecting `r12`–`r15`.

The copy at `0x900180b8` uses `9030 4005` followed by `d430 6005`.
The following instruction writes `1` to `r0`, so the delayed store must
capture the old register values. The lift takes the store address and
value before the slot and commits the write after it. The delayed load
similarly reads memory before the slot and writes the registers after it.
This memory timing follows the inferred bit-14 convention.

### Compact loads into address registers

The `22xx` encoding uses the same base (bits 7:5) and byte displacement
(bits 4:3 × 4) as the compact `20xx` pair load. Bits 2:0 select an
address register for the 32-bit result. `22ed` is `ldd a5,[a7+0x4]`.
The `62xx` form is modeled as `ldd.d`, with the memory read before the
following instruction and the register writeback afterward. The timing
is inferred from the bit-14 convention and scheduling in the firmware.

| Firmware address | Halfword | Evidence |
| --- | --- | --- |
| `0x9000b02e` | `22ed` | Loads `a5` from `[a7+4]` before calling the diagnostic routine at `0x9000a606`. It occupies the slot of `movd r2r3,0`. |
| `0x9000a974` | `62ed` | Stages the same stack value for the same routine, with `mov r2r3,0` in the load's slot. |
| `0x900121e6` | `22c6` | Loads `a6 = 0x00202228` through the pointer at `0x90009250`. The `ldd r2r3,[a6]` at `0x900121f2` then reads through that pointer. |
| `0x900121ee`, `0x900121f4` | `62a5`, `2260` | Two more pointer-table loads set `a5 = 0x0020222c` and `a0 = 0x00202214` before pair loads dereference them. |
| `0x90017188` | `22cd` | Reads a pointer through `a6+4` into `a5`. The next two instructions use `a6` to read a field and `a5` to dereference the loaded pointer. |

## Nano control-register moves

The firmware accesses control state by numeric selector. SLEIGH prints
`cN` for selector N and uses the operand width to distinguish 16-bit and
32-bit accesses. The architectural names and control side effects remain
unresolved.

| First halfword | Transfer | Second halfword |
| --- | --- | --- |
| `b130` | Read into a 16-bit operand register | Register in bits 13:10, selector in bits 4:0 |
| `f130` | Same read with delayed writeback | Register in bits 13:10, selector in bits 4:0 |
| `b148` | Read into a 32-bit operand pair | Pair in bits 13:11, selector in bits 4:0 |
| `f148` | Same pair read with delayed writeback | Pair in bits 13:11, selector in bits 4:0 |
| `b138` | Write from a 16-bit operand register | Selector in bits 14:10, register in bits 3:0 |
| `b150` | Write from a 32-bit operand pair | Selector in bits 14:10, pair in bits 3:1 |

The other bits of the second halfword are zero in the modeled encodings. With
`f130` and `f148`, the next instruction sees the old destination value.
SLEIGH reads the control value, executes one whole instruction, and then
commits the operand-register result.

The context save and restore paths use a buffer at `0x90003100`. The
save reads 32-bit selector 8 using `b148 2008` at `0x9001b6d0`. At
`0x9001b6e6`, `f148 2009` schedules a read of selector 9 into `r8r9`.
The following `2534` stores the previous selector 8 value at buffer
offset `0x08`. The next `f148` / store pair saves selector 9 at
offset `0x04`. The restore path loads those offsets and writes them back
to the matching selectors with `b150 2008` and `b150 2408`.

| Buffer byte offset | Saved selector | Width |
| --- | --- | --- |
| `0x04` | 9 | 32 bits |
| `0x08` | 8 | 32 bits |
| `0x0c` | 10 | 32 bits |
| `0x10` | 11 | 32 bits |
| `0x18` | 15 | 32 bits |
| `0x1c` | 16 | 32 bits |
| `0x20` | 0 | 16 bits |
| `0x22` | 2 | 16 bits |
| `0x24` | 3 | 16 bits |

At `0x9001b708`, `f130 2000` schedules the 16-bit selector 0 read.
The following doubleword store still saves the entire selector 16 value.
The halfword stores then save selectors 0, 2, and 3. The restore path
writes the latter two with `b138 0808` and `b138 0c08`. It uses
`f140 0100` in the selector 0 position. That encoding needs independent
validation.

### System-mode and timer control bits

| First halfword | SLEIGH instruction | Effect |
| --- | --- | --- |
| `8121` | `bits c1,bit` | Set the selected system-mode bit |
| `80e1` | `bitc c1,bit` | Clear the selected system-mode bit |
| `8122` | `bits c2,bit` | Set the selected timer-control bit |
| `80e2` | `bitc c2,bit` | Clear the selected timer-control bit |

The bit number occupies extension bits 3:0. Bits 15:4 must be zero.
Each instruction reads, modifies, and writes a 16-bit control value.

Trap services 0, 1, and 2 dispatch through the table at `0x9000308a` to
`8121 000d`, `8121 000e`, and `8121 000f`. Those bits select idle,
sleep, and halt in the related ZSP840 system-mode register. Services 6
and 7 pair `8121 0007` with `80e1 0007`, matching the documented
vector-table selector at bit 7. The trap exit at `0x90002ba0` sets bit 1
before `reti`. The role of bit 1 on Nano is unresolved. [ZSP840 system-mode register](https://picture.iczhiku.com/resource/eetop/sykEaAzddZhzrBmN.pdf#page=66)

The timer wrappers at `0x900125ce` and `0x900125ee` set and clear bit 7
for timer 0 or bit 15 for timer 1. The routine at `0x9001252e` similarly
sets or clears reload mode using bit 6 or bit 14. Its validation path
references `zsp_timer.c` at `0x90009254`. [ZSP840 timer-control register](https://picture.iczhiku.com/resource/eetop/sykEaAzddZhzrBmN.pdf#page=68)

The lift uses `zsp_read_control` and `zsp_write_control` for the
control-register state. Power, vector-routing, and timer side effects
remain outside the processor model.

## Nano compact pair-immediate moves

These two-byte moves write a signed six-bit constant to a full 32-bit
operand-register pair. Bits 7:5 select the pair. Bits 4:0 encode the low
five immediate bits and bit 8 encodes the sign. The immediate is
`(word & 0x1f) - ((word >> 8) & 1) * 32` and ranges from −32 to +31.

| Mask | Value | Mnemonic | Timing |
| --- | --- | --- | --- |
| `fe00` | `3400` | `mov` | Write the pair immediately |
| `fe00` | `7400` | `movd` | Write the pair after one following instruction |

| Firmware address | Halfwords | Evidence |
| --- | --- | --- |
| `0x9001b830` | `3400 25c0` | Clears `r0r1` and stores the full pair at `a6 = 0x200000`. |
| `0x9000d78e`, `0x9000d794` | `3400`, `3401` | Delay slots pass 0 and 1 in `r0r1` to the same routine. |
| `0x90011554` | `3421 3405 34a3` | Loads separate constants into `r2r3`, `r0r1`, and `r10r11` before stores. |
| `0x9000c7fa`, `0x90018094` | `341f`, `351e` | The first passes +31 in a call slot. The second sets return value −2 on an error path. |
| `0x90011db8` | `3440 753f 25c2 7401 25c9 25d0` | Initializes three consecutive words with 0, `0xffffffff`, and 1 through `r4r5`, `r2r3`, and `r0r1`. |

The `74xx` and `75xx` sequences fit delayed writeback, using the same
bit-14 convention as the control-register reads. The writeback timing is
inferred. Flag and accumulator guard effects remain unverified.

## Nano address-immediate and flag-setting moves

The address-immediate forms `8440`–`8447` and their delayed counterparts
`c440`–`c447` select the destination address register in bits 2:0. At
`0x9000a650`, `c445 0000` clears `a5` after the following instruction.
`8445 0400` at `0x90011c4e` loads `0x400` into `a5` without a delay slot.
The constructors cover immediates with bit 15 clear. Extension with bit 15
set is unverified.

The `15xy` form (`movs` in SLEIGH) copies operand register `rY` to `rX`
and sets the zero flag from the copied value. `15d0` at `0x9000a666`
copies the call result from `r0` to `r13` before a conditional branch.
The self-copy `15dd` at `0x9000ae2c` tests `r13` after a byte load.
Other flag effects are unverified.

## Nano compact address-register moves

These 16-bit instructions copy all 32 bits between an address register
and an even/odd operand-register pair.

| Mask | Value | Direction | Address register | Operand pair |
| --- | --- | --- | --- | --- |
| `ff88` | `0b80` | Address register to operand pair | Bits 2:0 | Bits 6:4 |
| `ff81` | `0c00` | Operand pair to address register | Bits 6:4 | Bits 3:1 |

The state-transfer code at `0x90002de4`–`0x90002e0c` uses
`0b90`–`0b96` to copy `a0`–`a6` into `r2r3` in the delay slots
of calls to `0x90002efa`. For example, `0b95` at `0x90002e06`
executes before the call reaches `b150 3c02`, which copies `r2r3`
to `c15`. The following `0b97` stages `a7` in `r2r3`. One path
sends that value and the other first replaces it with `c16`
using `b148 0810`.

The companion routine reads `c15` into `r0r1` with `b148 000f`
at `0x90002f3c`. The callers at `0x90002fc4`–`0x90002fec`
use `0c00`, `0c10`, through `0c60` to move the successive values
into `a0` through `a6`. Each slot copies the value returned by the
previous call while the upcoming call fetches the next one. Independent
firmware evidence for the inverse field layout appears at `0x9000e166`,
where `0c44` transfers a literal address from `r4r5` into `a4` just
before the code adjusts and dereferences `a4`.

The firmware's third vector slot at `0x90002a20` branches to this handler at
`0x90002d32`. The ZSP840 assigns that slot to the device emulation
interrupt. That correspondence and the bidirectional data transfers
make `%ded` the likely identity of Nano's `c15`.
[ZSP840 vector table](https://picture.iczhiku.com/resource/eetop/sykEaAzddZhzrBmN.pdf#page=111) ·
[ZSP840 device emulation data register](https://picture.iczhiku.com/resource/eetop/sykEaAzddZhzrBmN.pdf#page=52)

## Nano accumulator shifts

Each 40-bit accumulator consists of a 32-bit operand pair and an 8-bit
guard register above it. For example, `r2r3` in a `.f` instruction
means `{g1:r3:r2}` from most to least significant. The ZSP840 uses
the same accumulator layout. [ZSP840 operand register file](https://picture.iczhiku.com/resource/eetop/sykEaAzddZhzrBmN.pdf#page=37)

| First halfword | SLEIGH mnemonic | Effect on the 40-bit value |
| --- | --- | --- |
| `b038` | `shrl.f` | Shift the source right by eight bits and zero-fill. |
| `b040` | `shll.f` | Shift the source left by eight bits and discard the overflow. |

The destination pair is in bits 13:11 of the second halfword and
the source pair is in bits 3:1. The remaining bits match `0x0100`
in all observed instructions, consistent with a count of eight in
bits 9:5. The decoder covers that count and models the pair and guard
register results. Flag effects and other count encodings remain unresolved.

In the handler at `0x90002d32`, two `b038 0100` instructions at
`0x90002d5a` and `0x90002d5e` move `g0` into the low byte of `r1`.
`b038 0902` then moves `g1` into the high byte of `r3`, where
`and r3,0xff00` isolates it. In the call delay slot, `b1b0 0861`
combines those bytes with `or r2,r1,r3` before the callee writes
`r2r3` to `c15`. The same pattern exposes the other six guard bytes.

The inverse sequence at `0x90002f5c` starts with the packed bytes
in `r3`. `b040 0902` shifts the high byte into `g1` and the
low byte into its former position. `b040 0102` shifts again,
reading `{g1:r3:r2}` and writing `{g0:r1:r0}`. The same two
steps restore `g2` through `g7` from `r7`, `r11`, and `r15`.

## Nano logical pair shifts

These four-byte instructions shift a 32-bit operand pair. In the second
halfword, bits 13:11 select the destination pair, bits 3:1 select the source
pair, and bits 9:5 encode the count from 0 to 31. The other bits are zero.

| First halfword | Mnemonic | Register result |
| --- | --- | --- |
| `b100` | `shll.e` | Shift left, discarding overflow. |
| `b108` | `shrl.e` | Shift right, filling with zeros. |
| `f100`, `f108` | `shll.e.d`, `shrl.e.d` | Sample the source before one following instruction and write the result afterward. |

The population-count routine at `0x9001d8fe` shifts right by 1, 2, 4,
and 24 using `b108`. Its successive `5555`, `3333`, and `0f0f`
masks identify the field widths. The floating-point code at `0x9001c236`
extracts a sign bit with `b108 3bee`. At `0x9001c3ba`, `b100 0bee`
shifts that bit left by 31 before the code sets the IEEE 754 exponent
to form a signed infinity. The delayed timing is inferred. Flag effects
remain unresolved.

## Nano pair-immediate compare

`82c0`–`82ce` with bit 0 clear are four-byte `cmp.e` forms. Bits 3:1
select the 32-bit register pair. The second halfword is sign-extended
before comparison. The p-code sets the equality (`z`), signed greater
than or equal (`ge`), and signed greater than (`gt`) flags. The source
pair is read without writing a subtraction result. The related ZSP400
specifies signed `ge` and `gt` for its extended compare forms.
[ZSP400 architecture manual, §8.4](https://www.datasheetarchive.com/datasheet/ZSP400/LSI-Logic?term=ZSP400&version=1)

At `0x900115f0` through `0x9001161a`, repeated `82c0` instructions
compare the same pair against several thresholds. In the code at
`0x9001ccc6` and `0x9001ccfc`, the signed constant `fc01` is used
first in a pair add and later in a compare against the adjusted pair.
The `c2c0`–`c2ce` forms with bit 0 clear are modeled as `cmp.e.d`.
For example, at `0x9000b0b2` a store executes between the delayed
compare and a branch. The delayed timing is inferred. Additional flag
effects are unresolved.

## Nano conditional branches

Flag branches use the result of the preceding flag-producing instruction.
At `0x90002c8a`, `98d0` skips an eight-entry dispatch when the index exceeds
seven. At `0x90015fc0`, `d930` exits the pulse loop when its counter reaches
the requested count. At `0x900161be`, the branch samples `ge` before the
delay-slot compare sets up the next branch.

The `997x`/`998x` families test halfword registers for nonzero or zero,
`999x`/`99ax` test operand-register pairs, and `99bx`/`99cx` test address
registers. Extension bit 15 selects the even or odd register in the
halfword and address forms. At `0x90016040` and `0x90016044`, the code
tests `a4` for zero and `a5` for nonzero before calling the assertion handler.
At `0x900160e6`, the branch tests the full pair `r10r11` following the
high-word subtraction.

The `9860`, `9870`, and `9890` families test and decrement `c4`, `c5`, and
`c7` respectively. Compact `02xx` tests and decrements `c6`. The tests use
the old count. The polls at `0x90012e36` and `0x90012e96` load `0x186a0`
into their count registers, supporting a 32-bit count in this image.
Repeat packets still have opaque effects.

## Nano register address arithmetic

These instructions add or subtract a 32-bit operand pair as a byte
offset to an address register, with 32-bit wraparound. In the extension,
bits 12:10 select the destination, bits 7:5 select the base, and bits
3:1 select the pair. The remaining bits are zero.

| First halfword | Mnemonic | Effect |
| --- | --- | --- |
| `b438`, `f438` | `add`, `add.d` | Add the byte offset to the base. |
| `b440`, `f440` | `sub`, `sub.d` | Subtract the byte offset from the base. |

The `.d` timing is inferred from the bit-14 convention. The p-code
samples both inputs and writes the result after the following instruction.

At `0x900101de`, `b438 10c6` adds the offset in `r6r7` to the table
base in `a6` and puts the address in `a4`. The following load reads the
first word of a 14-byte record from the table at `0x90008e4e`.
At `0x900110e2`, `f438 188a` adds a seven-byte record offset in
`r10r11` to `a4`, with the following byte load using the result in
`a6` after the slot. At `0x9000b48e`, `f440 1cea` subtracts the
aligned size in `r10r11` from `a7`. This temporarily allocates stack space
until the routine restores `a7` from `r12r13` at `0x9000b4d0`.
Flag effects remain unresolved.

## Nano register OR

The four-byte `b1b0` instruction computes the bitwise OR of two 16-bit
operand registers and writes a 16-bit destination. In its second
halfword, bits 13:10 select the destination, bits 3:0 select the first
source, and bits 8:5 select the second source. Bits 15:14, 9, and 4 are
zero in the observed encodings.

| Firmware address | Halfwords | Decoded instruction |
| --- | --- | --- |
| `0x90002d6e` | `b1b0 0861` | `or r2,r1,r3` |
| `0x90002d9a` | `b1b0 0ce5` | `or r3,r5,r7` |
| `0x90010756` | `b1b0 18a6` | `or r6,r6,r5` after `and r6,0xffe7` and before storing `r6r7` back. |
| `0x9001637e` | `f1b0 1cc7` | `ord r7,r7,r6` with a four-byte instruction in the slot. |

`f1b0` uses the same operand fields. Its p-code samples both
sources, executes one whole following instruction, and writes the result.
This timing follows the inferred bit-14 convention. Condition flag
effects remain unresolved for register OR.

## Nano stack accesses and frame returns

| Mask | Opcode | SLEIGH mnemonic | Transfer |
| --- | --- | --- | --- |
| `ff00` | `1800` / `5800` | `ld` / `ld.d` | Load an operand halfword from the stack |
| `ff00` | `1900` / `5900` | `st` / `st.d` | Store an operand halfword on the stack |
| `ff00` | `2800` | `ldd` | Load a register pair from the stack |
| `ff00` | `2900` | `ldd` | Load an address register from the stack |
| `ff00` | `6900` | `ldd.d` | Load an address register from the stack with one delay instruction |
| `ff20` | `2a00` | `ldq` | Load four operand registers from the stack |
| `ff00` | `6800` | `ldd.d` | Load a register pair from the stack with one delay instruction |
| `ff00` | `2b00` | `std` | Store a register pair on the stack |
| `ff00` | `2c00` | `std` | Store an address register on the stack |
| `ff20` | `2d00` | `stq` | Store four operand registers on the stack |
| `ff00` | `6b00` | `std.d` | Store a register pair on the stack with one delay instruction |
| `ff00` | `6c00` | `std.d` | Store an address register on the stack with one delay instruction |
| `ff20` | `6d00` | `stq.d` | Store four operand registers on the stack with one delay instruction |

For halfwords, bits 7:4 select the operand register and bits 3:0 select a
two-byte stack slot. For wider transfers, bits 7:5 select the operand pair
or address register and bits 4:0 select a four-byte stack slot. In a quad
transfer, bits 7:6 select the quad and bit 5 is clear. These transfers leave
`a7` unchanged.
In the interrupt handler, `2b11` at `0x90002bee` saves `r0r1` at `[a7+0x44]`
and `2811` at `0x90002c02` loads the saved value before restoring `c13`.
The separate control halfword is saved at `[a7+0x48]`. The `2d07` and
`2a07` pair at `0x90002bbe` and `0x90002c2e` transfers a quad containing
the saved `c4` and `c5` values at `[a7+0x1c]`.

In the base-plus-displacement format, `26e4` at `0x9000ed7c` spills `a4`
to `[a7]` and `62e4` reloads the same address after a call. For `26xx`
and `66xx`, the low three bits select the address being written. Bits 7:5
select the base, and bits 4:3 hold the word displacement. The `66c4`
form in the return packet at `0x90014578` stores `a4` through `a6`.

At `0x9000a648`, `6822` reloads `r2r3` from `[a7+8]`. At `0x9000a6b6`,
`68a3` reloads `r10r11` from `[a7+0xc]` while the slot sets `r0` to 5.
The lift reads memory before the slot and writes the register pair afterward.

At `0x9000be50`, `6b00` stages the `Green V3 started` format string in
`[a7]`. The following instruction sets `r0` to the log level before the
call at `0x9000be54`. The store uses the pair value from before that slot.
On a fresh analyzed import, Ghidra creates a data reference from the store
to the string at `0x90008918`.
At `0x90016e3a`–`0x90016e46`, `6ba2` through `6ba5` store successive
values from `r10r11` at stack offsets `8`, `0xc`, `0x10`, and `0x14`.
The lift captures the address and value before the slot and commits the
memory write afterward, following the inferred bit-14 convention.

The interrupt vector at `0x90002a30` subtracts two from `a7`, executes
`5980` to save `r8` at `[a7]`, and overwrites `r8` with the vector
number. The common handler returns through `0x90002c42`, where `1880`
restores `r8` from `[a7]` before a separate add releases those two bytes.
The larger save at `0x90002bac` uses the compact quad store `27e0`. Its corresponding
restore at `0x90002c3a` uses the compact quad load `24e0`.
At `0x9001c1ee`, `1808` loads `r0` from `[a7+0x10]`. At `0x90011faa`,
`19fc` stores `r15` at `[a7+0x18]`, the same operands as the delayed
`59fc` at `0x90011ffc`.

| Opcode | SLEIGH mnemonic | Firmware evidence |
| --- | --- | --- |
| `3b20` | `enter 0x3b20` | Opens the wrapper at `0x9001266e` and saves return state before the indirect call at `0x900130ea`. |
| `7b20` | `enter 0x7b20` | Opens the called wrapper at `0x90012626`, which also makes a nested call and ends with `3a20`. |
| `7b65` | `enter 0x7b65` | Opens the assertion handler and the function at `0x90015b4a`. The latter ends with `3a65`. |
| `3a20` | `retframe` | Ends the wrapper at `0x90012684`. The next halfword, at `0x90012686`, is a separate call target. |
| `7a20` | `retframed` | At `0x90015d62`, one instruction sets `r0` to 1 before the return. The separate call target starts at `0x90015d66`. |

At `0x900130e2`, a wrapper loads `0x9001c5b8` into `r2r3`, executes
`3b20`, and calls through that pair. The callee is a single `3800` return.
The inner call's link points to the wrapper's `3a20` at `0x900130ee`,
so the wrapper needs its saved caller continuation to return. The spec lifts
`3a20` as a return and `7a20` as a return with one delay instruction. It
uses opaque p-code for saving frame state and selecting the restored
return target. Other entry and return pairs repeat the same low byte, as in
`3b21` and `3a21` at `0x9000b390` and `0x9000b3b8`. That pairing
suggests that the return uses the entry's frame description. The byte
count, register list, and any caller-argument cleanup remain unresolved.

Additional matched frame descriptions include `55`, `63`, `65`, `77`,
and `af`. The `7b77` entry at `0x9001027c` and `3a77` return at
`0x90010308` surround a routine with nested calls. At `0x900163a8`,
the `7805` packet executes the two ORs and the shift through `0x900163b2`
before returning through `rpc`.

The entries at `0x90016ede` and `0x90017db6` pair `7b4c` and `7b4d`
with `3a4c` and `3a4d` returns. The long pairs `9472 f00b` /
`9962 f00b` at `0x9000baac` / `0x9000bb58` and `947f f02b` /
`996f f02b` at `0x9001c930` / `0x9001c9f8` preserve both the low
selector and the extension between entry and return. Their frame layout
also uses opaque p-code.

## Nano assertion and trace-path encodings

| Halfwords or family | Decoded effect | Firmware evidence |
| --- | --- | --- |
| `81c8 000f`, `81c8 000e` | Clear bits 15 and 14 of 16-bit control selector 8. The `108f` and `108e` forms set the same bits. | The critical-section entry at `0x90012310` and exit at `0x9001230a` use opposite operations. The interrupt mask register uses these positions for current and previous global interrupt enable on the related G3. [ZSP840 §3.2.14](https://picture.iczhiku.com/resource/eetop/sykEaAzddZhzrBmN.pdf#page=57) |
| `81c9 0000`–`81c9 000e` | Clear the selected bit of 16-bit control selector 9. | The dispatch table at `0x90012492` selects a different bit to clear on each arm. |
| `3804`, `7804` | Return through `rpc` after the delay span. | At `0x9000d9f6`, the slot reads a 32-bit state, compares it with zero, and produces a Boolean. The timeout setter at `0x9000ef92` loads the destination and stores the incoming pair before returning. |
| `3b24` / `7b24`, `3a24` / `7a24` | Save and restore the corresponding frame. The `7a` forms also include the following instruction. | The watchdog enable and disable paths set their status in the return slot. Frame contents remain opaque. |
| `23e5`, `3dc5` | Load `a5` from `[a7+0x10]` and form `a6 = a7+0x14`. | The logger wrapper at `0x9000bc34` passes the format and the address of its first variadic argument. The stack-address encoding uses bits 7:5 for the destination and bits 4:0 for a displacement in four-byte units. |
| `13xx` / `53xx`, `0bxx` / `4bxx`, `0dxx` / `4dxx` | Plain and delayed register moves. The supported forms cover 16-bit registers, operand pairs, and address registers. | The crash record at `0x9000a5b6` stages the file pointer and saves the argument registers to a fixed buffer. |
| `a010`–`a013`, `a410`–`a413` | Indexed 32-bit load and store. Add an operand pair to an address register. Extension bit 15 chooses the odd member of the base pair when set. | The mask dispatch at `0x9001248a` reads through `a6+r6r7`. The table reference at `0x9001021c` uses `a5+r6r7` after loading the table address into `a5`. |
| `902x` / `942x`, `904x` / `944x` | Load or store an address register, or two adjacent address registers. | `9022 7240` and `9022 f248` at `0x9001c9ce` and `0x9001c9d4` load `a4` and `a5` from their respective stack slots. The copy at `0x9001877e` transfers two address registers at once. |
| `b210`, `b220`, `b228`, `b238` | Pair add, add with carry, subtract, and subtract with borrow. Subtraction clears `cy` on borrow. | The time helper at `0x900199ea` subtracts the low and high words in sequence. The code at `0x9001c770` similarly adds the low and high words. |
| `b0e8 2d49`, `b108 2aea` | Shift `r9` left into `r11` and shift the pair `r10r11` right by 23. | At `0x9000a51a`, this yields `(r9 & 63) * 8` for the next trace ring record. The bit-packing sites at `0x90011692` and `0x90011722` corroborate the left shift format. |
| `a4c3 2008` | Store `r8r9r10r11` at `[a6]` and advance `a6` by eight. | This instruction occupies the backward branch's delay slot at `0x9000a52c`. The independent two-quad initializer at `0x90016d82` also stores the next quad through the updated pointer. |
| `8326 0018` | Multiply an operand pair by an unsigned eight-bit immediate and write the low 32 bits. | Several entry points, including `0x9000c12e`, index 24-byte records with this result. |

The compact `30xx` comparison uses an unsigned five-bit immediate.
The `31xx` form adds a signed five-bit immediate to the pair and updates zero.
The `32xx` increment writes the source plus one to the destination pair.
Near `0x9000a4ee`, these forms initialize and decrement the snapshot loop
counter. The pair immediates `830x 01ii` and `830x 05ii` conditionally move
signed byte `ii` when zero is set and clear respectively. The dispatch
cases at `0x900145e2` and `0x900145ec` replace an error result with one
when the input matches the respective case.

The emulator runs the snapshot copy on an empty ring, a partial ring,
and a wrapped 64-entry ring. It copies the records in order and writes
the header at `0x90002280`. The compact `65xx` stores and `f1d0` XOR
lift their data results without a nested flow slot. The observed watchdog
and snapshot sequences support that ordering for the data dependencies
present there. Visibility inside other packets remains unverified.

The trace write path uses `b021 3de9` at `0x9000a5a8` to cap the entry
count at 64. The lift selects 64 when the old count exceeds 63. At
exactly 63, both candidate registers hold 64, so this site cannot distinguish
the selector's equality behavior. The emulator verifies record layout and
counter updates across ring wraparound. Short `07xx` and `47xx`
branches test less-than, as in the bounds checks at `0x90010224` and
`0x9001022a`.

## Nano arithmetic and address selection

| Halfwords or family | Decoded effect | Firmware evidence |
| --- | --- | --- |
| `b029 9846`, `b029 a8ca` | Select a 32-bit pair on greater-than-or-equal. | The GPIO bank dispatch at `0x9001053e` selects `0x901280d0` for indices 32 and up. At `0x9001ae56`–`0x9001ae60`, the code adds 15 to negative inputs before shifting by four, preserving C's signed division behavior. |
| `b028 2002` | Select a 16-bit operand on greater-than-or-equal. | The clamp at `0x900102b6` compares against 512, then selects 511 or the incoming value. |
| `b1e8 0084` | Compare a 32-bit address register with a pair. The spec orders them as unsigned byte addresses. | The board table scan at `0x9000e17e` compares `a4` against the end in `r4r5`. The comparison at `0x9000e11c` checks the table cursor against a known record address. |
| `b240 1002` | Bitwise OR of two pairs. Set zero when the result is zero. | The floating-point conversion at `0x9001b9e6` combines both words of the magnitude after clearing the sign bit. The following branch handles a zero result. |
| `b250 2d60` | Complement a 16-bit register. | At `0x90017100`–`0x9001710e`, one path sets the selected bits with OR, while the other complements the mask and clears those bits with AND. |
| `b350 0800` | Sign-extend a 16-bit operand into a 32-bit pair. | At `0x90019576`, a signed division sequence widens the operand before multiplying by the reciprocal constant `0x66666667`. |
| `a840`, `a940` | Multiply two operand pairs. `a840` returns the low word and `a940` returns the high word of a signed product. | The timer setup at `0x900103fe` multiplies by one million. The division at `0x90019570`–`0x90019586` uses the high product word and an arithmetic right shift to divide by 20. |
| `b0a8`, `b0d8` | Arithmetic right shift by an immediate count, on a pair or a single operand register respectively. | The signed division shifts the high product word by three. The double-to-integer conversion at `0x9001b9de` shifts a 16-bit high halfword by 15 to extract its sign. |
| `8346 00fd`, `8364 0401` | Add a signed byte to an operand pair, or form the sum of an address register and a small displacement in a pair. | The selector at `0x9000aebc` subtracts three before a five-entry dispatch. The string length at `0x9001bd7a` initializes its cursor from `a4+1`. |
| `0ce6`, `b430 18a4` | In-place address addition and three-register address subtraction. | The table access at `0x9000c490` adds a record displacement to `a6`. The string-length return at `0x9001bd90` subtracts the starting address from the end pointer. |
| `a000 0400`, `a040 3c06` | Indexed 16-bit and zero-extended byte loads. | The numeric parser at `0x9001c7a6` reads a 16-bit character classification table. At `0x9001d144` the formatter reads a character and converts it to uppercase for a comparison. |
| `a023 1806`, `a073 1806` | Load an address register or load a zero-extended byte into an operand pair. | The base table read at `0x90011302` loads a memory-mapped register address into `a6`. The byte lookup at `0x9001084c` reads the spinlock selector. |
| `a440 3c04`, `a4d1 3c01` | Indexed byte store and byte store with base post-increment. | Formatter paths at `0x9001d19a` and `0x9001d43e` write characters into an output buffer. |
| `a123 a008`, `a123 b008` | Load four operand registers and advance the address register. | The return packet at `0x9001be42` restores the two saved quads in the same order as their stores and advances `a7` by 16 bytes. |
| `b1b8 1000`, `b1d8 294a` | Count leading zeroes in a 32-bit pair, or pack bytes from two halfwords. | The binary32 conversion at `0x9001bad4` subtracts the zero count from the exponent bias plus the highest possible position. The packet reader at `0x90019d58` reverses the bytes of one register before comparison. |
| `82e1 0071`, `b1f8 00e0` | Compare a 32-bit address register against a sign-extended immediate, or compare two unsigned halfwords. | The formatter at `0x9001cb9c` compares its conversion character with `q`. The board configuration at `0x9000e658` compares an ADC reading with a stored threshold. |

The emulator exercises the signed division sequence with both signs and
with values at a multiple of 20. It also runs the full string-length
routine on empty and nonempty strings.

## Nano compact branches, control transfers, and division

| Halfwords or family | Decoded effect | Firmware evidence |
| --- | --- | --- |
| `39xx`, `79xx` | Branch if the implicit operand `r0r1` is zero. The target is the opcode address plus twice the signed low byte. The `79xx` lift includes one delay instruction. | The checks at `0x9001520c` and `0x90017236` skip their assertion paths on success. The check at `0x90014512` skips a null callback and still moves `a0` into `a4` in the slot. |
| `0800`, `b410 0000` | Two-byte and four-byte no-ops in the lift. | Both fill vector slots and appear as spacers in formatter code, including `0x9001d34a` and `0x9001d34e`. The decoded names describe their architectural data effects. Their issue timing is unresolved. |
| `81a0 0000`, `81a0 0001` | Read control selector `c0` as a halfword and set zero when the selected bit is clear. | At `0x90002f06` and `0x90002f0c`, paired tests feed the polling branches. The control read retains an opaque p-code operation. |
| `0dc0`–`0dfe`, `4dc0`–`4dfe` with low bit clear | Write a register pair to control selector `c4`–`c7`, with bit 14 selecting the delayed form. | At `0x90002c30`, `0dc0` and `0dd2` restore the saved `c4` and `c5`. At `0x90002ffa`, `4dc2` captures `r2r3` before the slot replaces `r2`. |
| `b420 3800` | Copy `a0` to `c14`, the trap return counter `tpc`. | The vector at `0x90002b98` calls a routine that chooses a continuation in `a0` and then returns from the trap through that address. The exception save and restore also access `c14` as a register pair. |
| `0a30`, `0a86` | Add or subtract an operand pair in place, updating zero and carry. | The formatter at `0x9001cc56` adds the low word before an `addc.e` into the high word. The routine at `0x9001c664` subtracts a leading-zero count from 32 to return the number of significant bits. |
| `7000`, `c2e1 0075`, `c326 001a` | Delayed pair compare, address compare, and immediate pair multiplication. | The check at `0x90014400` compares a call result with zero. The formatter at `0x9001d306` checks the conversion character `u`. The routine at `0x900146d4` calculates a 26-byte record offset. |
| `b2f8 0802`, `b2f8 0160`, `f2f8 0160` | Advance unsigned division by one bit. The low half of the operand pair holds the shifting dividend and quotient. The high half carries the partial remainder. The delayed form commits after its slot. | The formatter at `0x9001cd78` uses `r2r3` and divisor 5. At `0x9001d350`, it uses `r0r1` and divisor 10,000. The next chunks replace only `r2` or `r0`. |

The division lift uses a restoring step. Repeating the captured opcode 16
times per limb in Ghidra's emulator reproduces quotients and remainders
across multiple limbs, including zero and `0xffffffff`. The firmware's loop
setup and any additional divide-step flag effects remain unresolved. The
related ZSP840 documents one hardware division step per bit. [ZSP840 arithmetic features](https://picture.iczhiku.com/resource/eetop/sykEaAzddZhzrBmN.pdf#page=23)

## Nano encoding gaps corroborated by firmware

| Encoding | Modeled effect | Firmware evidence |
| --- | --- | --- |
| `42xx`, `45xx` | Delayed `agn2` and `bgt` | At `0x9001042a` the loop branches back to `0x9001041e` and stores the current result in its slot. At `0x9001c990` the greater-than case skips the signed-minimum special case. |
| `98e1`, `98f1` with extension bits 15:12 clear | Branch on less-than-or-equal | `98e1` matches the predicate of `d8e1`. At `0x9001bc4e`, `98f1` loops while the index is at most 31, complementing the `bgtd` against 31 at `0x9001bc18`. |
| `36xx` / `76xx`, `72xx`, `7exx`, `7fxx` | In-place pair shift by bits 4:0, delayed pair increment, and delayed pair shifts by two or three | At `0x900121b2`, `36a3` scales an index by eight for a table of two-word entries. At `0x90013e7c`, `7e66` scales a dispatch index by four. |
| `3cxx` / `7cxx` | Add four times signed bits 4:0 to the address register selected by bits 7:5 | `3cfc` at `0x9001bde2` reserves 16 bytes. The two quad restores before the return release those 16 bytes. The `3c9f` at `0x9000aeb2` selects the halfword four bytes before the current pointer. |
| `a030`–`a033`, `a400`–`a403`, `a420`–`a423` / `e420`–`e423` | Indexed quad load, halfword store, and address-register store | At `0x9000c1c8` the indexed quad supplies two pairs for a two-word comparison. At `0x9001bba4` an indexed store links an address into a free list. |
| `a110`–`a113`, `a150`–`a153`, `a490`–`a493` | Post-increment address load, byte-to-pair load, and halfword store | The formatter at `0x9001cc18` reads a variadic pointer and advances the argument cursor. At `0x9001c8ac` the numerical parser reads a byte into a pair. |
| `e130`–`e133`, `e4d0`–`e4d3` | Delayed post-increment byte load and byte store | The copy at `0x9001bd98` reads a byte and advances its source pointer. At `0x9001d3b6`, extension count `0x1f` steps backward one byte in the formatter. The delayed byte-store increment is signed. |
| `a800`, `e940`, `f090`, `f098`, `f220`, `f240`, `f280` | Low-halfword multiply, delayed signed high-word multiply, delayed register-count shifts, delayed add-with-carry, delayed pair OR, and delayed pair absolute value | `a800 1401` scales a record field by ten at `0x9000b2d2`. At `0x90013c64`, `f090 1804` builds a mask from a register count before the read-modify-write. |

`a063 0000` follows loads of the same table address in several pin-control
wrappers. The entries at `0x90009385` are the bytes 0 through 4, which
support an indexed byte read. These inputs leave the extension of bytes
with bit 7 set ambiguous.

## Nano p-code requirements

The ZSP500 and ZSP840 hardware can issue independent instructions together
while preserving sequential results. For Nano, model ordinary instructions
in program order and validate each explicitly encoded control-flow or data
effect against the target ISA. [BDTI ZSP500 pipeline](https://www.bdti.com/MyBDTI/pubs/zsp500_summary_report.pdf#page=2) · [ZSP840 §5.1](https://picture.iczhiku.com/resource/eetop/sykEaAzddZhzrBmN.pdf#page=81)

| Feature to verify on Nano | Required p-code behavior |
| --- | --- |
| Delayed branches, calls, and returns | Determine the delay instruction count and path behavior for each form. Capture the predicate or indirect target when the opcode samples it. Emit slot effects before the transfer and give calls the correct link address. |
| Conditional execution and branches | Decode the real flag or register predicate. If Nano uses a `cexe`-style block, sample the predicate at its architectural boundary and preserve any specified flag snapshot. |
| Hardware loops | Model the counter width, test/decrement order, and back edge so the decompiler can recover the loop. |
| Stack and memory instructions | Emit the memory access and address writeback in the specified order. Model operand widths, signed offsets, and stack and return-address effects. |
| MAC, SIMD, and arithmetic | Preserve register-pair aliasing, old input values for multi-result operations, guard bits, saturation and rounding, and flags that later code reads. |

The current Nano spec recovers selected branch targets and delay forms.
Its `zsp_condition` and `zsp_unmodeled` operations leave unresolved
conditions and data effects visible.

Headless Ghidra verified that the current constructors emit a four-byte
delay instruction before the indirect call at `0x9000a3dc`, with `rpc`
pointing to `0x9000a3e4`. It also verified that a six-byte literal move
executes before the return at `0x9000b544` in emitted p-code. These checks
cover Ghidra's lifting of the selected encodings. The target's complete
delay-slot rules remain unverified.
