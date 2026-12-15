# From firmware bytes to ZSP Nano p-code

Use this workflow to recover an instruction's encoding, infer its architectural
effect, and implement it in [zsp-nano.slaspec](data/languages/zsp-nano.slaspec).
The worked example recovers the 40-bit shifts used by the interrupt handler at
`0x90002d32`.

## 1. Establish the instruction boundaries

Import `07_green_v3_G_type08_off0047e280.bin` as **Raw Binary**, with language
`ZSP:LE:32:Nano` and base address `0x90002a00`. File offset equals the
listing address minus the base. Nano instructions are aligned to two bytes.
Read each halfword little-endian. For example, the four bytes
`38 b0 00 01` at file offset `0x35a` are `b038 0100` at
`0x90002d5a`.

Start from a vector, a verified call or branch target, or a block with known
instructions on both sides. Check where surrounding instructions end and where
control transfers land. An `op16` or `op32` entry preserves a provisional
boundary. If the surrounding code stops making sense, verify its length again
from the raw bytes.

From the repository root, search all aligned halfwords for candidates. This
example finds both shift opcodes and prints the following halfword.

```sh
python3 - 07_green_v3_G_type08_off0047e280.bin <<'PY'
from pathlib import Path
from struct import unpack_from
import sys

image = Path(sys.argv[1]).read_bytes()
base = 0x90002a00
for offset in range(0, len(image) - 3, 2):
    opcode, extension = unpack_from("<HH", image, offset)
    if opcode in (0xb038, 0xb040):
        print(f"{base + offset:08x}  {offset:05x}  {opcode:04x} {extension:04x}")
PY
```

Check each hit against the listing and its control flow. Aligned matches can
also occur inside literals, jump tables, or other instructions. For compact
families with operands in the first halfword, search with a mask. For example,
`(opcode & 0xff88) == 0x0b80` finds candidates for address-register-to-pair moves.

To pick an opcode to investigate, run
[ReportNanoUnmodeledOpcodes.java](ghidra_scripts/ReportNanoUnmodeledOpcodes.java)
from Ghidra's Script Manager on an analyzed firmware image. It ranks `op16` and
`op32` instructions by count and gives the first address of each first
halfword and instruction length. With `analyzeHeadless`, pass the script with
`-postScript ReportNanoUnmodeledOpcodes.java` and an optional TSV path.

## 2. Infer operands and effects from data flow

1. Record the address, halfwords, surrounding instructions, and the values
   produced and consumed on each relevant path. Follow those values across
   delay slots and calls. For memory accesses, work out the effective address,
   transfer width, and any base writeback. For branches, check the target and
   fallthrough independently.
2. Compare examples where one operand changes. XOR the halfwords to locate the
   changed bits, then use the surrounding code to assign their roles. For
   example, `b040 0902` and `b040 0102` differ by `0x0800`, switching the
   destination from `r2r3` to `r0r1` while keeping `r2r3` as the source.
   If two fields always vary together, look for an inverse operation or another
   call site that varies them independently.
3. Write the candidate operation as a state transition and try to falsify it.
   Look for save/restore pairs, adjacent loads/stores, and known inputs such as
   literal addresses. Use manuals for related ZSP cores to identify possible
   registers and operations, then verify their encodings against the firmware.

### Worked example with the guard bytes

At `0x90002d5a`, the handler executes `b038 0100` twice. At
`0x90002d62`, it executes `b038 0902` once and masks `r3` with `0xff00`.
A 40-bit logical right shift by eight moves the guard byte into the high byte
of the odd register. A second shift moves that byte into the low byte. This
puts `g0` in the low byte of `r1` and `g1` in the high byte of `r3`.
Logical 32-bit shifts would leave both of those output bytes zero.

The restore path at `0x90002f5c` starts with the two packed guard bytes in
`r3`. `b040 0902` shifts its high byte into `g1` and brings the low byte
up. `b040 0102` shifts that byte into `g0`, writing the result to a
different accumulator. The same pattern covers the other three guard-byte
pairs.

The examples give source pair bits 3:1 and destination pair bits 13:11 in
the second halfword. The other bits match `0x0100`, consistent with an
eight-bit shift count in bits 9:5. The modeled form accepts that count only.
The full count encoding and flag effects are unknown.
[Nano accumulator shift evidence](opcode-reference.md#nano-accumulator-shifts)

## 3. Write the SLEIGH constructor

Define fields using inclusive, least-significant-bit-first ranges. Bind fields
that name architectural registers with `attach variables`. Reuse the
existing 32-bit pair aliases so writes to `r2r3` also update `r2` and
`r3`. For a guard-extended operand, attach the same selector bits separately
to the operand pair and its guard register. The pattern after `is` constrains
the opcode and operand fields. In this example, `;` places the extension
fields after the first halfword and `&` combines their constraints.
[SLEIGH tokens and fields](https://ghidra.re/ghidra_docs/languages/html/sleigh_tokens.html) ·
[SLEIGH constructors](https://ghidra.re/ghidra_docs/languages/html/sleigh_constructors.html)

The body in braces generates raw p-code. This is the existing right-shift
constructor. `AccumShift8` matches the observed fixed extension bits and exports
the count. The five-byte temporary holds the entire source before either
destination register is assigned, so an in-place shift works too.

```sleigh
:shrl.f accum_dst_pair,accum_src_pair,AccumShift8 is word=0xb038 ;
    accum_dst_pair & accum_dst_guard & accum_src_pair & accum_src_guard & AccumShift8 {
    local value:5 = (zext(accum_src_guard) << 32) | zext(accum_src_pair);
    local result:5 = value >> AccumShift8;
    accum_dst_pair = result:4;
    accum_dst_guard = result(4);
}
```

Here `>>` generates a logical shift, `result:4` takes the low four bytes,
and `result(4)` skips those bytes and takes the one-byte guard result.
For a load or store, give the dereference its architectural transfer size,
such as `*:2` for a halfword. Use `zext` or `sext` when widening a value
and truncate explicitly when storing part of a register. Keep address
calculation, memory access, and writeback in the order established by the
firmware evidence.
[SLEIGH p-code operators](https://ghidra.re/ghidra_docs/languages/html/sleigh_ref.html)

For delayed instructions, place `delayslot` between the effects sampled
before the slot and the effects committed after it. Its argument gives a
minimum byte count. SLEIGH lifts whole instructions to meet that count.
For example, `f148 2009` at `0x9001b6e6` captures `c9`, executes one
slot with `delayslot(1)`, and then writes `r8r9`. The slot store
therefore reads the old `r8r9`. For a delayed call, verify that the link
points past the slot. In the semantic body, `inst_next` includes the slot.
[SLEIGH delay-slot directives](https://ghidra.re/ghidra_docs/languages/html/sleigh_constructors.html)

Match only the encoding variants supported by the evidence. Leave unresolved
forms under the `op16` or `op32` fallback when their boundaries are known.
Use a narrowly named p-code userop for a known interface with unresolved
internals, as the control moves do with `zsp_read_control`. Record which
effects the constructor models and which still need evidence.

## 4. Compile and verify

Compile the language as described in the [ZSP README](README.md#scope).
Open a fresh import with the compiled module and check the following.

1. **Decode.** Check the exact bytes, instruction length, mnemonic, operand
   order, and the following instruction. Test nearby forms outside the
   constructor's mask. Assemble a known instruction back to bytes when the
   encoding is unique.
2. **Lift.** Inspect `Instruction.getPcode()` for widths, address spaces,
   inputs, outputs, and operation order. Check the call or branch instruction
   itself when its p-code includes a delay slot.
3. **Execute.** Seed distinct register and memory values and compare the
   outputs with an independently calculated result. Use a set sign bit to
   distinguish logical shifts from arithmetic ones. For memory, test negative
   offsets, both register lanes where applicable, and sentinel bytes around
   the accessed cell. For delayed forms, test both two- and four-byte slots
   and where execution resumes. Compare the result with the source firmware's
   surrounding data flow. Emulating the constructor validates the lift against
   the model. Firmware evidence or a hardware trace validates the model
   itself.

Save this as `VerifyNanoShift.java` in a Ghidra script directory and run it
on the full firmware image for a minimal decode, assembly, and execution check.

```java
import java.util.Arrays;
import ghidra.app.emulator.EmulatorHelper;
import ghidra.app.plugin.assembler.Assemblers;
import ghidra.app.script.GhidraScript;
import ghidra.app.util.PseudoDisassembler;

public class VerifyNanoShift extends GhidraScript {
    @Override
    public void run() throws Exception {
        var address = toAddr(0x90002d5aL);
        var instruction = new PseudoDisassembler(currentProgram).disassemble(address);
        String assembly = "shrl.f r0r1,r0r1,0x8";
        if (instruction == null || instruction.getLength() != 4 ||
            !instruction.toString().equals(assembly)) {
            throw new AssertionError("Unexpected decode at " + address + ": " + instruction);
        }

        var assembler = Assemblers.getAssembler(currentProgram.getLanguage());
        if (!Arrays.equals(assembler.assembleLine(address, assembly), instruction.getBytes())) {
            throw new AssertionError("Assembly round trip failed");
        }
        for (var operation : instruction.getPcode()) {
            println(operation.toString());
        }

        var emulator = new EmulatorHelper(currentProgram);
        try {
            emulator.writeRegister("g0", 0x81);
            emulator.writeRegister("r0r1", 0x12345678);
            emulator.writeRegister(emulator.getPCRegister(), address.getOffset());
            if (!emulator.step(monitor)) {
                throw new AssertionError(emulator.getLastError());
            }
            if (emulator.readRegister("g0").longValue() != 0 ||
                emulator.readRegister("r0r1").longValue() != 0x81123456L) {
                throw new AssertionError("Expected 0x81123456 with a zero guard byte");
            }
            println("PASS Nano 40-bit logical right shift");
        } finally {
            emulator.dispose();
        }
    }
}
```

Record the mask or field layout, sample addresses and bytes, observed behavior,
and unresolved effects in the [opcode reference](opcode-reference.md).
