## Commands

Tool discovery checklist:

```bash
command -v mafft prank clipkit trimal iqtree3 iqtree2
command -v conda && conda env list
command -v mamba && mamba env list
conda run -n ENV_NAME sh -lc 'command -v mafft'
conda run -n ENV_NAME sh -lc 'command -v prank'
conda run -n ENV_NAME sh -lc 'command -v clipkit'
conda run -n ENV_NAME sh -lc 'command -v trimal'
conda run -n ENV_NAME sh -lc 'command -v iqtree3'
mamba run -n ENV_NAME sh -lc 'command -v mafft'
mamba run -n ENV_NAME sh -lc 'command -v prank'
mamba run -n ENV_NAME sh -lc 'command -v clipkit'
mamba run -n ENV_NAME sh -lc 'command -v trimal'
mamba run -n ENV_NAME sh -lc 'command -v iqtree3'
```

Use the relevant `conda run -n ENV_NAME ...` or `mamba run -n ENV_NAME ...` prefix in executable commands if the required software is only available inside that environment.

SSU or conserved LSU with MAFFT L-INS-i:

```bash
mafft --localpair --maxiterate 1000 SSU.fasta > SSU.linsi.fa
clipkit SSU.linsi.fa -m smart-gap -o SSU.linsi.clipkit.fa
iqtree3 -s SSU.linsi.clipkit.fa -m MFP -B 1000 -alrt 1000 -T AUTO --prefix SSU_linsi_clipkit
```

ITS with PRANK:

```bash
prank -d=ITS.fasta -o=ITS_prank -F
clipkit ITS_prank.best.fas -m smart-gap -o ITS_prank.clipkit.fa
iqtree3 -s ITS_prank.clipkit.fa -m MFP -B 1000 -alrt 1000 -T AUTO --prefix ITS_prank_clipkit
```

ITS, variable SSU, or variable LSU with MAFFT E-INS-i:

```bash
mafft --genafpair --maxiterate 1000 --ep 0 ITS.fasta > ITS.einsi.fa
clipkit ITS.einsi.fa -m smart-gap -o ITS.einsi.clipkit.fa
iqtree3 -s ITS.einsi.clipkit.fa -m MFP -B 1000 -alrt 1000 -T AUTO --prefix ITS_einsi_clipkit
```

Concatenated rDNA:

```bash
iqtree3 -s rDNA_concat.fa -p partitions.nex -m MFP+MERGE -B 1000 -alrt 1000 -T AUTO --prefix rDNA_concat
```

Partition file example:

```text
DNA, SSU = 1-1700
DNA, ITS = 1701-2400
DNA, LSU = 2401-3400
```

