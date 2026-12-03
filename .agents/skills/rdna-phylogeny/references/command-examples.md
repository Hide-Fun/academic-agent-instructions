# Command Examples

Check `PATH` and `conda`/`mamba` environments first; prefix commands with `conda run -n ENV` or `mamba run -n ENV` when tools live inside a named environment.

SSU or conserved LSU (MAFFT L-INS-i):

```bash
mafft --localpair --maxiterate 1000 SSU.fasta > SSU.linsi.fa
clipkit SSU.linsi.fa -m smart-gap -o SSU.linsi.clipkit.fa
iqtree3 -s SSU.linsi.clipkit.fa -m MFP -B 1000 -alrt 1000 -T AUTO --prefix SSU_linsi_clipkit
```

ITS (PRANK `-F`):

```bash
prank -d=ITS.fasta -o=ITS_prank -F
clipkit ITS_prank.best.fas -m smart-gap -o ITS_prank.clipkit.fa
iqtree3 -s ITS_prank.clipkit.fa -m MFP -B 1000 -alrt 1000 -T AUTO --prefix ITS_prank_clipkit
```

Variable SSU/LSU or ITS with MAFFT E-INS-i:

```bash
mafft --genafpair --maxiterate 1000 --ep 0 ITS.fasta > ITS.einsi.fa
clipkit ITS.einsi.fa -m smart-gap -o ITS.einsi.clipkit.fa
iqtree3 -s ITS.einsi.clipkit.fa -m MFP -B 1000 -alrt 1000 -T AUTO --prefix ITS_einsi_clipkit
```

Concatenated rDNA with partitions (`partitions.nex`: `DNA, SSU = 1-1700` etc.):

```bash
iqtree3 -s rDNA_concat.fa -p partitions.nex -m MFP+MERGE -B 1000 -alrt 1000 -T AUTO --prefix rDNA_concat
```
