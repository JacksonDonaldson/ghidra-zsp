Ghidra implementation for the Ring video doorbell's ZSP-based coprocessor.

I'm fairly sure that's the ZSPNano, a G5 ZSP digital signal processing chip.

I couldn't find a reference guide for anything past ZSP G3 though; there are some
decent public sources for G1, and I think the bot managed to scrape up most of the G3 docs,
but none of those quite match the firmware I wanted to decompile. Fortunately, these days a hint is good enough.

We managed to decode control-transfer instructions in the reset vector of the firmware
and found some mov instructions referencing by searching for embedded literals referencing the right addresses
- I think some of those matched up at least somewhat with the encoding of the earlier generations.
    (And I had a base address from the datastructure containing the firmware image)
From there, we just recursively guessed at instruction encodings from surrounding context. Identifying a few 
functions early (assert failure) was a big help. 

Obviously though all of the instruction decodings in this repo are speculative, and there are big coverage gaps.
