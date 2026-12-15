"""Build the Nano ISA reference PDF with Python 3 and Ghostscript."""

from collections import defaultdict
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
import textwrap

docs_dir = Path(__file__).resolve().parent
repo = docs_dir.parent
spec = repo / 'Ghidra/Processors/ZSP/data/languages/zsp-nano.slaspec'
raw = spec.read_text()
source = re.sub(r'(?m)#.*$', '', raw)
fields = {}
for token in re.finditer(r'define token \w+\(\d+\)([^;]+);', source):
    for name, lo, hi in re.findall(r'(\w+)=\((\d+),(\d+)\)', token[1]):
        fields[name] = (int(lo), int(hi))

constructors = []
for match in re.finditer(r'(?m)^:([^\n]+?)\s+is\s+([^\{]+)\{', source):
    name = match[1].split()[0]
    pattern = ' '.join(match[2].split())
    pattern = pattern.split(' [', 1)[0]
    first, sep, rest = pattern.partition(';')
    constraints = []
    for text in re.findall(r'\([^()]+\)|[^&]+', first):
        alternatives = []
        for field, comparator, value in re.findall(r'(\w+)\s*(=|!=|>)\s*(0x[0-9a-f]+|[0-9]+)\b', text):
            if field not in fields:
                continue
            lo, hi = fields[field]
            if hi < 16:
                alternatives.append((lo, hi, field, comparator, int(value, 0)))
        if alternatives:
            constraints.append(alternatives)
    constructors.append((name, first, rest.strip(), constraints))

def matches(word, constraints):
    def test(record):
        lo, hi, _, cmp, expected = record
        value = (word >> lo) & ((1 << (hi - lo + 1)) - 1)
        return value == expected if cmp == '=' else value != expected if cmp == '!=' else value > expected
    return all(any(test(alt) for alt in group) for group in constraints)

def family(name, first):
    if name.startswith('op16') or name.startswith('op32'):
        return 'Opaque boundary rules'
    if name.startswith(('br', 'bc', 'bz', 'bnz', 'bg', 'bl', 'call', 'ret', 'enter', 'nop')):
        return 'Control flow'
    if name.startswith(('ld', 'st')) or name.startswith('lea'):
        return 'Memory and addresses'
    if name.startswith(('mov', 'zext', 'sext', 'bitc', 'bits', 'bitt')):
        return 'Register and control transfers'
    return 'Arithmetic, comparison and selection'

groups = defaultdict(list)
maps = [set(), set()]
for name, first, second, constraints in constructors:
    category = family(name, first)
    groups[category].append((name, first, second))
    if constraints:
        for word in range(65536):
            if matches(word, constraints):
                maps[category == 'Opaque boundary rules'].add(word)

ink = (0.09, 0.16, 0.23)
muted = (0.29, 0.35, 0.39)
accent = (0.03, 0.36, 0.42)
light = (0.91, 0.96, 0.96)
rule = (0.78, 0.84, 0.85)
white = (1, 1, 1)
stock = (0.96, 0.96, 0.94)
opaque = (0.99, 0.91, 0.76)
pages = []
outline = []
ops = []
y = 0
page_title = ''
FONT = {'normal': 'Helvetica', 'bold': 'Helvetica-Bold', 'mono': 'Courier', 'mono-bold': 'Courier-Bold'}

def rgb(value):
    return ' '.join(str(v) for v in value)

def esc(value):
    return value.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')

def text(x, y, value, size=10, style='normal', color=ink):
    ops.append(f'{rgb(color)} setrgbcolor /{FONT[style]} findfont {size} scalefont setfont '
               f'{x} {y} moveto ({esc(value)}) show')

def box(x, y, w, h, color):
    ops.append(f'{rgb(color)} setrgbcolor {x} {y} {w} {h} rectfill')

def line(x, y, end, color=rule):
    ops.append(f'{rgb(color)} setrgbcolor 0.65 setlinewidth newpath {x} {y} moveto {end} {y} lineto stroke')

def page(title, section):
    global y, ops, page_title
    if ops:
        pages.append(ops)
    ops = []
    page_title = title
    outline.append(title)
    n = len(pages) + 1
    box(0, 752, 612, 40, ink)
    text(52, 767, 'ZSP NANO / INSTRUCTION SET REFERENCE', 10, 'bold', white)
    text(477, 767, 'ZSP:LE:32:Nano', 9, 'mono', white)
    text(52, 720, section.upper(), 9, 'bold', accent)
    text(52, 690, title, 25, 'bold')
    line(52, 667, 558)
    line(52, 52, 558)
    text(52, 32, 'Ghidra ZSP Nano  |  Firmware-derived encodings', 9, color=muted)
    text(530, 32, f'{n:02d}', 10, 'mono', muted)
    y = 643

def para(value, width=94):
    global y
    for item in textwrap.wrap(value, width):
        text(52, y, item, 10.5)
        y -= 15
    y -= 8

def heading(value):
    global y
    y -= 6
    text(52, y, value, 13, 'bold', accent)
    y -= 21

def example(value):
    global y
    box(52, y - 13, 506, 26, light)
    text(64, y - 3, value, 10, 'mono')
    y -= 39

def table(headers, rows, widths, continuation=None):
    global y
    positions = [52]
    for width in widths:
        positions.append(positions[-1] + width)
    def head():
        global y
        box(52, y-6, sum(widths), 22, accent)
        for x, value in zip(positions, headers):
            text(x+7, y+2, value, 9, 'bold', white)
        y -= 17
    head()
    for i, row in enumerate(rows):
        blocks = [textwrap.wrap(value, max(10, (width-13)//5), break_on_hyphens=False)
                  or [''] for width, value in zip(widths, row)]
        row_height = 12 * max(map(len, blocks)) + 8
        if y-row_height < 68:
            page((continuation or page_title) + ' (continued)', 'Opcode allocation')
            head()
        if i % 2 == 0:
            box(52, y-row_height+4, sum(widths), row_height, stock)
        for x, block in zip(positions, blocks):
            for j, value in enumerate(block):
                text(x+7, y-8-j*12, value, 8.7, 'mono' if continuation else 'normal')
        y -= row_height
    y -= 14

page('ZSP Nano instruction set', 'Overview')
para('Reference for the ZSP:LE:32:Nano language in Ghidra. It describes the instructions recovered from the firmware sample and the encoding boundaries the decoder currently recognizes. Architectural details that lack firmware evidence are labeled as inferred or unresolved.')
heading('Architectural model')
table(('Component', 'Representation in Ghidra'), [
    ('Instruction stream', 'Little-endian 16-bit halfwords. Instructions begin at even byte addresses. The decoder supports 2-, 4-, and 6-byte forms.'),
    ('Operand registers', 'Sixteen 16-bit registers r0-r15. Even-indexed pairs alias the original registers. The even member holds the low 16 bits. Four consecutive registers can form a 64-bit quad.'),
    ('Address registers', 'Eight 32-bit byte addresses a0-a7. a7 is the ABI stack pointer. a4 and a5 carry the first two typed pointer arguments in the compiler spec. Even-indexed address pairs hold two 32-bit addresses.'),
    ('Program control', 'pc is the program counter, rpc holds the link for a subroutine call, and tpc holds the trap return address.'),
    ('Accumulator guards', 'Eight separate 8-bit guards g0-g7 extend the operand pairs to 40 bits for a subset of shifts.'),
    ('Conditions and system state', 'z is zero, ge is greater than or equal, and gt is greater than. cy chains pair arithmetic and is clear when subtraction borrows. Control operands use c0-c31 selectors. Several condition codes and frame operations use opaque p-code.')], (145, 361))
heading('Firmware and identification')
para('The local specimen is 07_green_v3_G_type08_off0047e280.bin, imported at 0x90002a00. Firmware strings identify the ZSP family. G5/ZSPNano is the leading attribution. The G1 ZSP400 and G3 ZSP840 manuals provide comparison evidence for operations and registers.')
para('Decoder source is Ghidra/Processors/ZSP/data/languages/zsp-nano.slaspec. Firmware examples and the related-core references are in Ghidra/Processors/ZSP/opcode-reference.md.')

page('Instruction formatting', 'Encoding')
para('Bits are numbered from bit 0 at the least significant end of a halfword. A hexadecimal halfword is shown in numeric order. The firmware stores its low byte first.')
example('Bytes 04 c8  81 91  00 24   ->   Halfwords c804 9181 2400')
table(('Format', 'Fields and interpretation'), [
    ('Compact operand', 'The first halfword carries the opcode and small fields. For a 13xy move, x names the destination rX and y names source rY.'),
    ('Compact pair immediate', 'Bits 7:5 name the operand pair. The 34xx/35xx moves combine bit 8 with bits 4:0 as a signed six-bit value. The 30xx comparison uses unsigned bits 4:0. The 31xx add uses signed bits 4:0.'),
    ('Operand or control extension', 'The first halfword identifies the family. The next halfword can carry an immediate, two or three register indices, or a numeric control selector. The detailed ranges appear in the source spec.'),
    ('Literal move', 'The 48-bit form stores immediate bits 15:0 in the second halfword, 17:16 in opcode bits 4:3, and 31:18 in the third halfword bits 13:0. Opcode bit 5 selects address register or operand pair.'),
    ('Relative transfer', 'The short form uses signed 8- or 9-bit displacement in the first halfword. The 32-bit branch and call format has a signed 23-bit displacement split over the low 7 opcode bits and the next halfword. Targets are opcode address plus twice the displacement.'),
    ('Base plus displacement', 'Long memory forms use extension bits 14:12 for a0-a7, bits 11:0 for signed byte displacement, and bit 15 for the even or odd destination lane where applicable.')], (147, 359))
heading('Delay behavior')
para('Delayed control transfers can execute one or more subsequent instructions before changing pc. The delay span is expressed in bytes in SLEIGH and includes the complete last instruction. Delayed loads and register moves capture inputs before the next instruction and commit the register result afterward where modeled.')
para('Several Nano data operations use bit 14 for a delayed form. Control-flow encodings use family-specific patterns. The related G3 manual documents word-based delay sections and provides the architectural comparison for this model.')

page('Operand field layouts', 'Encoding')
para('The examples use the bit numbering and register aliases defined by the Nano SLEIGH source. Hexadecimal masks fix the opcode bits. Every row describes the field positions for the stated example.')
heading('32-bit register ALU')
example('b270 24e0  ->  add r9,r0,r7')
table(('Operand halfword bits', 'Field'), [
    ('15:14, 9, 4', 'Zero in the plain 16-bit three-register add form. Other operation families can reuse high bits for a predicate.'),
    ('13:10', 'Destination operand register index.'),
    ('8:5', 'Second operand register index.'),
    ('3:0', 'First operand register index. For 32-bit pair forms the register indices have an even alignment.')], (170, 336))
heading('Indexed memory')
example('a012 8006  ->  ldd r0r1,[a5+r6r7]')
table(('Halfword and bits', 'Field'), [
    ('Opcode 15:2', 'Transfer family. a010-a013 load an operand pair and a410-a413 store one.'),
    ('Opcode 1:0, extension 15', 'Address register selection. Join the two opcode bits and the extension bit as (opcode low bits * 2) + extension bit 15.'),
    ('Extension 3:1', 'Operand pair index for the byte offset.'),
    ('Extension 13:11', 'Operand pair index for the value in this example. Address transfers and 16-bit transfers use their own destination field.')], (170, 336))
para('For post-increment forms the transfer uses the old base. In a4c3 2008 the source is r8r9r10r11 and the base a6 advances eight bytes afterward.')

page('Reading the opcode map', 'Allocation')
para('The grid summarizes the first halfword only. Each cell is a high byte. A decoder match can depend on later halfwords, register restrictions, and specific observed encodings. Consult the constructor tables and SLEIGH source for those checks.')
tiles = [
    (accent, white, 'D', 'At least one decoded constructor and no opaque family'),
    (light, ink, 'M', 'Decoded constructors and one or more opaque boundaries'),
    (opaque, ink, 'U', 'Only opaque boundary rules match this high byte'),
    (stock, muted, '-', 'No matching first-halfword rule'),
]
for i, (background, foreground, symbol, value) in enumerate(tiles):
    yy = 598 - i*18
    box(52, yy-4, 17, 15, background)
    text(57, yy, symbol, 9, 'mono-bold', foreground)
    text(78, yy, value, 9, color=muted)
for low in range(16):
    text(92 + 29*low, 511, f'{low:X}', 9, 'mono-bold', muted)
for high in range(16):
    yy = 490 - 22*high
    text(55, yy, f'{high:X}x', 9, 'mono-bold', muted)
    for low in range(16):
        prefix = high*16 + low
        lexical = range(prefix*256, (prefix+1)*256)
        present = [any(word in selected for word in lexical) for selected in maps]
        symbol = 'M' if all(present) else 'D' if present[0] else 'U' if present[1] else '-'
        background, foreground, _, _ = next(tile for tile in tiles if tile[2] == symbol)
        xx = 85 + 29*low
        box(xx, yy-6, 28, 20, background)
        text(xx+11, yy, symbol, 9, 'mono-bold', foreground)
y = 115
para('Opaque instructions preserve an inferred width or target. Undecoded space may contain data, reserved encodings, or instructions whose format is still unknown.')

def clean(value):
    return re.sub(r'\b(comparison impossible)\b', '', value).replace(' ; ', '; ')

for title in ('Control flow', 'Register and control transfers',
              'Arithmetic, comparison and selection', 'Memory and addresses',
              'Opaque boundary rules'):
    if title not in groups:
        continue
    page(title, 'Constructor patterns')
    if title == 'Opaque boundary rules':
        para('These patterns emit op16 or op32 and a zsp_unmodeled p-code operation. They overlap decoded families where a specific constructor takes precedence. The grid also leaves blanks for bytes without a constructor.')
    else:
        para('Each row is a constructor from zsp-nano.slaspec. Field names match the source. A blank extension column can still mean the constructor uses a complete multi-halfword token such as a literal or a long memory operation.')
    rows = [(name, clean(first), clean(second)) for name, first, second in groups[title]]
    table(('Mnemonic', 'Primary pattern / token', 'Extension constraint'),
          rows, (85, 213, 208), title)

page('Firmware examples and open areas', 'Evidence')
heading('Assertion-path evidence')
table(('Address and bytes', 'Recovered effect'), [
    ('90012310  81c8 000f', 'Clear bit 15 of 16-bit control selector c8. The paired instruction clears bit 14.'),
    ('9000d9f6  7804', 'Return through rpc after the flag load, pair comparison, and conditional select.'),
    ('9000ef92  3804', 'Return through rpc after setting the address and storing the watchdog timeout pair.'),
    ('9000a52c  41e7', 'Delayed backward branch. The slot writes a quad to the snapshot and advances a6.'),
    ('9000bc44  23e5', 'Load the format argument into a5 from [a7+0x10] in the logger wrapper.'),
    ('9000bc54  3dc5', 'Set a6 to [a7+0x14] as the start address of the variadic arguments.'),
    ('9001d88e  8022 ff00', 'Construct the high-half floating-point classification mask 0xff000000 in r2r3.'),
    ('9001248a  a013 0006', 'Load a dispatch-table target through a6 plus the byte index in r6r7.'),
    ('9001053e  b029 9846', 'Select one of two address values in operand pairs. The following return packet uses the selected address.'),
    ('900199ea  b228 1940', 'Subtract low words before the high-word subtraction. The carry bit communicates the borrow.'),
    ('9001957a  a940 0044', 'Extract the high word of a signed reciprocal product as part of division by 20.'),
    ('9001be44  a123 a008', 'Restore a quad of operand registers from [a7] and advance a7 by eight bytes.'),

], (169, 337))
page('Compact instructions and division', 'Evidence')
table(('Address and bytes', 'Recovered effect'), [
    ('9001520c  3904', 'Branch to 0x90015214 if r0r1 is zero. The low byte is a signed halfword displacement.'),
    ('90014512  7911', 'Test the callback pointer for zero while the slot moves a0 to a4.'),
    ('90002f06  81a0 0001', 'Set zero if bit 1 of control selector c0 is clear.'),
    ('90002cdc  8121 000e', 'Set system-mode bit 14. The neighboring trap arms set bits 13 and 15.'),
    ('90002d04  80e1 0007', 'Clear system-mode bit 7. The preceding trap arm sets the same bit.'),
    ('900125de  8122 0007', 'Set timer-control bit 7. The corresponding 80e2 form clears the bit.'),
    ('90002b9c  b420 3800', 'Set c14, the trap return counter tpc, from a0.'),
    ('90002c30  0dc0', 'Write the restored r0r1 pair to control selector c4.'),
    ('9000ed7c  26e4', 'Spill pointer a4 to [a7]. Opcode 62e4 restores it at 0x9000ed82.'),
    ('90014400  7000', 'Compare r0r1 with zero and execute one delay instruction.'),
    ('9001cc56  0a30', 'Add r0r1 into r6r7. The carry bit feeds the following high-word add.'),
    ('900146d4  c326 001a', 'Compute r0r1 times 26 into r6r7, with a load in the delay slot.'),
    ('9001cd78  b2f8 0802', 'Advance unsigned division by one bit with quotient in r2, remainder in r3 and divisor in r0.'),
    ('9001d380  f2f8 0160', 'Run one divide step on r0r1 using r11 as divisor. Commit the pair after the slot.'),
], (169, 337))
para('The emulator reproduced quotients and remainders for division by 5 and 10,000 across multiple limbs by running each step 16 times per limb. The lift keeps the architecture-specific repeat setup and any additional divide flag effects unresolved.')

page('Multiply-add and register selection', 'Evidence')
heading('32-bit multiply-add')
para('For ad05 and adc1, opcode bits 2:0 select the destination pair. Extension bits 13:11 select the addend pair, and bits 3:1 and 8:6 select the factors. Double each pair selector to get the even register number.')
table(('Encoding and lift', 'Firmware evidence'), [
    ('ad05 / madd.e', 'Add the low 32 bits of the product to the addend and write r10r11. At 0x9001c70a, the formatter adds the quotient times -100,000,000 to the original limb to get its remainder.'),
    ('adc1 / maddh.e', 'Add the signed high 32 bits of the product to the addend and write r2r3. At 0x90012868, the delay routine adds the high product and then applies two unsigned sign corrections.'),
], (148, 358))
para('Both sums wrap at 32 bits. The register results are modeled. Effects on flags and accumulator guards remain unresolved.')
heading('16-bit selection and clamping')
para('These forms take the destination from extension bits 13:10 and the two inputs from bits 3:0 and 8:5. Extension bits 15:14 are zero in both forms. The sel.lt display puts the input from bits 8:5 first.')
table(('Encoding and lift', 'Firmware evidence'), [
    ('b020 / sel.lt', 'Use bits 8:5 to select the input when the previous comparison is less than. Use bits 3:0 at equality and above. At 0x90011b32, the PSRAM latency code changes from 6 to 1 at 167 MHz.'),
    ('b2c8 / minu', 'Use the smaller 16-bit input. The charger path clamps before zero-extending the result, and 0x9001d814 caps a floating-point shift count at 63.'),
], (148, 358))
para('The minimum lift compares unsigned values. The observed bounds and input ranges leave signedness unconfirmed for values with bit 15 set. The existing zero-flag select uses b020 with extension bits 15:14 equal to binary 10.')

page('Indexed byte load and delayed call', 'Evidence')
heading('a063 0000 / ldbu.e')
para('The lift loads one byte from a6 + r0r1 and zero-extends it into r0r1. The five observed uses at 0x90013da4, 0x90013de4, 0x90013e10, 0x90013f78, and 0x9001401a use a five-byte pinctrl status table at 0x90009385.')
para('The entries are 0 through 4. Zero extension and the full-pair write model the return value. The firmware examples leave the extension of bytes with bit 7 set and independent writes to r1 unresolved.')
heading('cc80 / calld2')
para('The target is the instruction address plus twice the signed 23-bit displacement. The SLEIGH delay span starts at four bytes and includes the complete last instruction. At these sites a two-byte instruction comes first, followed by a two- or four-byte instruction. The link in rpc points after both.')
table(('Call and extension', 'Target', 'Continuation'), [
    ('9001bbe2  00a8', '9001bd32', '9001bbec'),
    ('9001c40a  0077', '9001c4f8', '9001c412'),
    ('9001c48e  0035', '9001c4f8', '9001c496'),
    ('9001c546  09ab', '9001d89c', '9001c550'),
    ('9001c55a  09a1', '9001d89c', '9001c564'),
], (169, 168, 169))
para('At 0x9001c40a and 0x9001c48e, the two slots supply the significand in r0r1 and the result pointer in a5. The other calls target the heap reservation helper or the binary32 signaling NaN predicate.')
heading('Verified arithmetic and select sites')
table(('First halfword', 'Firmware addresses'), [
    ('adc1', '9000c5f8, 9000fcae, 9000fd06, 90012868, 9001c2ba, 9001c2e6, 9001c2fa'),
    ('ad05', '9000c0c0, 9000fdcc, 9001c70a, 9001c716'),
    ('b020', '9000b11a, 9000ed9e, 90011b32, 900167fa'),
    ('b2c8', '9001930c, 9001934e, 9001938a, 9001d814'),
], (128, 378))

page('Open areas and sources', 'Evidence')
para('Frame save and restore use named p-code operations and a return edge. The register-save mask and stack layout still need a matching manual or more firmware evidence. Long conditional branches can still use an opaque predicate. A few delayed writes are lifted in program order within a surrounding transfer when the observed data dependencies allow it.')
para('The opcode report script counts op16 and op32 fallbacks by first halfword and instruction width. The counts depend on the processor module and the code discovered in each Ghidra listing.')
heading('Related architecture references')
g3_y = y
para('VeriSilicon ZSP840 Digital Signal Processor Core Technical Manual, May 2009. Section 3.2 names system registers. Section 5.6 describes delayed transfers. This is a related G3 core reference.')
g1_y = y
para('ZSP400 Digital Signal Processor Architecture, December 2001. Chapter 8 documents the older G1 opcode map. See the repository opcode reference for source links and the limits of the comparison.')

for source_top, source_bottom, url in [
    (g3_y, g1_y, 'https://picture.iczhiku.com/resource/eetop/sykEaAzddZhzrBmN.pdf#page=120'),
    (g1_y, y, 'https://www.datasheetarchive.com/datasheet/ZSP400/LSI-Logic?term=ZSP400&version=1'),
]:
    ops.append(f'[ /Rect [52 {source_bottom + 10} 558 {source_top + 10}] '
               f'/Action << /Subtype /URI /URI ({esc(url)}) >> /Subtype /Link /ANN pdfmark')
pages.append(ops)
parts = ['%!PS-Adobe-3.0', '%%Title: ZSP Nano Instruction Set Reference', f'%%Pages: {len(pages)}',
         '%%BoundingBox: 0 0 612 792', '<< /PageSize [612 792] >> setpagedevice',
         '[ /Title (ZSP Nano Instruction Set Reference) /Subject (Ghidra SLEIGH encoding and firmware evidence) /DOCINFO pdfmark']
for index, title in enumerate(outline, 1):
    parts.append(f'[ /Title ({esc(title)}) /Page {index} /OUT pdfmark')
for index, commands in enumerate(pages, 1):
    parts += [f'%%Page: {index} {index}', *commands, 'showpage']
parts.append('%%EOF')
target = docs_dir / 'zsp-nano-isa-reference.pdf'
with TemporaryDirectory(dir=docs_dir) as build_dir:
    generated = Path(build_dir) / target.name
    subprocess.run(
        ['gs', '-q', '-dBATCH', '-dNOPAUSE', '-sDEVICE=pdfwrite',
         f'-sOutputFile={generated}', '-'],
        input='\n'.join(parts) + '\n',
        encoding='ascii',
        check=True,
    )
    generated.replace(target)
print(f'{len(pages)} pages; {len(constructors)} constructors; {target}')
