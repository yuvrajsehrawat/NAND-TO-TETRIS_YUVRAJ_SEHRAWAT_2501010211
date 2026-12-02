#!/usr/bin/env python3
"""Two-pass Hack assembler for the Nand to Tetris capstone."""
import re, sys
from pathlib import Path
PRE={"SP":0,"LCL":1,"ARG":2,"THIS":3,"THAT":4,"SCREEN":16384,"KBD":24576}
PRE.update({f"R{i}":i for i in range(16)})
DEST={"":0,"M":1,"D":2,"MD":3,"A":4,"AM":5,"AD":6,"AMD":7}
JUMP={"":0,"JGT":1,"JEQ":2,"JGE":3,"JLT":4,"JNE":5,"JLE":6,"JMP":7}
COMP={"0":"0101010","1":"0111111","-1":"0111010","D":"0001100","A":"0110000","!D":"0001101","!A":"0110001","-D":"0001111","-A":"0110011","D+1":"0011111","A+1":"0110111","D-1":"0001110","A-1":"0110010","D+A":"0000010","D-A":"0010011","A-D":"0000111","D&A":"0000000","D|A":"0010101","M":"1110000","!M":"1110001","-M":"1110011","M+1":"1110111","M-1":"1110010","D+M":"1000010","D-M":"1010011","M-D":"1000111","D&M":"1000000","D|M":"1010101"}
def assemble(path):
    raw=Path(path).read_text(encoding="utf-8").splitlines(); clean=[]
    for n,line in enumerate(raw,1):
        s=line.split("//",1)[0].strip()
        if s: clean.append((n,s))
    symbols=dict(PRE); labels={}; warnings=[]; pc=0
    for n,s in clean:
        if s.startswith("(") and s.endswith(")"):
            label=s[1:-1]
            if label in labels:
                warnings.append(f"Line {n}: warning: duplicate label {label}")
            else: labels[label]=pc
        else: pc+=1
    symbols.update(labels); nextvar=16; out=[]
    for n,s in clean:
        try:
            if s.startswith("(") and s.endswith(")"): continue
            if s.startswith("@"):
                val=s[1:]
                if val.isdigit(): num=int(val)
                else:
                    if val not in symbols: symbols[val]=nextvar; nextvar+=1
                    num=symbols[val]
                if not 0<=num<32768: raise ValueError("A-instruction address out of range")
                out.append(f"{num:016b}"); continue
            s=s.replace(" ",""); dest=""; jump=""
            if "=" in s: dest,s=s.split("=",1)
            if ";" in s: s,jump=s.split(";",1)
            if dest not in DEST: raise ValueError("invalid destination")
            if s not in COMP: raise ValueError("invalid computation")
            if jump not in JUMP: raise ValueError("invalid jump")
            out.append("111"+COMP[s]+f"{DEST[dest]:03b}"+f"{JUMP[jump]:03b}")
        except Exception as e: raise ValueError(f"Line {n}: invalid instruction ({e})") from e
    if int(Path(__file__).with_name("K.txt").read_text().strip())%3==0:
        Path(path).with_name("symbols.txt").write_text("\n".join(f"{k}\t{v}" for k,v in sorted(symbols.items(),key=lambda x:(x[1],x[0])))+"\n",encoding="utf-8")
    if int(Path(__file__).with_name("K.txt").read_text().strip())%3==2:
        for w in warnings: print(w)
    return out
if __name__=="__main__":
    src=sys.argv[1] if len(sys.argv)>1 else "Box.asm"
    try:
        words=assemble(src); Path(src).with_suffix(".hack").write_text("\n".join(words)+"\n",encoding="utf-8"); print(f"Assembled {len(words)} instructions -> {Path(src).with_suffix('.hack')}")
    except ValueError as e: print(e,file=sys.stderr); sys.exit(1)
