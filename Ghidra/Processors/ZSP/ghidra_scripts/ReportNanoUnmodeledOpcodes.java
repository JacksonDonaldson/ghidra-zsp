// SPDX-License-Identifier: Apache-2.0
// Rank Nano's op16 and op32 fallback instructions by first halfword and length.
// @category Processor.ZSP

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Comparator;
import java.util.HashMap;
import java.util.Map;

import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;

public class ReportNanoUnmodeledOpcodes extends GhidraScript {
    private record Opcode(int word, int length) {}

    private static class Occurrences {
        final Address firstAddress;
        long count;

        Occurrences(Address firstAddress) {
            this.firstAddress = firstAddress;
        }
    }

    @Override
    public void run() throws Exception {
        if (currentProgram == null ||
            !currentProgram.getLanguageID().getIdAsString().equals("ZSP:LE:32:Nano")) {
            throw new IllegalStateException("Open a program analyzed as ZSP:LE:32:Nano.");
        }
        String[] args = getScriptArgs();
        if (args.length > 1) {
            throw new IllegalArgumentException("Expected at most one argument, the output TSV path.");
        }

        Map<Opcode, Occurrences> counts = new HashMap<>();
        var instructions = currentProgram.getListing().getInstructions(true);
        monitor.setMessage("Counting unmodeled Nano instructions");
        long total = 0;
        while (instructions.hasNext()) {
            monitor.checkCancelled();
            var instruction = instructions.next();
            switch (instruction.getMnemonicString()) {
                case "op16", "_op16", "op32", "_op32" -> {
                    byte[] bytes = instruction.getBytes();
                    int word = Byte.toUnsignedInt(bytes[0]) | (Byte.toUnsignedInt(bytes[1]) << 8);
                    var opcode = new Opcode(word, instruction.getLength());
                    counts.computeIfAbsent(opcode,
                        key -> new Occurrences(instruction.getAddress())).count++;
                    total++;
                }
                default -> {
                    // Only count instructions emitted by the Nano fallback constructors.
                }
            }
        }

        var ranked = counts.entrySet().stream()
            .sorted(Comparator.<Map.Entry<Opcode, Occurrences>>comparingLong(row ->
                row.getValue().count).reversed()
                .thenComparingInt(row -> row.getKey().word())
                .thenComparingInt(row -> row.getKey().length()))
            .toList();
        var report = new StringBuilder("count\topcode\tbytes\tfirst_address\n");
        for (var row : ranked) {
            var opcode = row.getKey();
            var occurrences = row.getValue();
            report.append("%d\t0x%04x\t%d\t%s\n".formatted(
                occurrences.count, opcode.word(), opcode.length(), occurrences.firstAddress));
        }

        println("%s has %,d unmodeled instructions across %,d opcode/length combinations."
            .formatted(currentProgram.getName(), total, counts.size()));
        if (args.length == 0) {
            println(report.toString());
        }
        else {
            Path output = Path.of(args[0]);
            Files.writeString(output, report);
            println("Wrote " + output.toAbsolutePath());
        }
    }
}
