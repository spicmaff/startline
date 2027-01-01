# EPIC final submission

| Deliverable | Deadline | Where |
|:---|:---|:---|
| Five prediction files | 1 Jan 2027, 23:59 AoE · 2 Jan 2027, 14:59 Moscow | [EPIC](https://epic.autosome.org/) → Submissions |
| Team questionnaire and method | 7 Jan 2027, 23:59 AoE · 8 Jan 2027, 14:59 Moscow | [Organizer form](https://docs.google.com/forms/d/e/1FAIpQLSdl3ditEJI0WUdALFkqeY_-T6HgqsTNlxvVa_qNjxMX9E6rYQ/viewform) |

**Only the last upload for each species counts.** A missing species receives the worst rank. The [organizers’ notice](https://epic.autosome.org/news/final-deadline-reminders) lists both deadlines. Use the EPIC portal to confirm which files it accepted.

## 1. Identify the five files

Use the **main** set for v2.1. The table shows compressed bytes and the first 12 characters of each gzip SHA-256. Match the full digests in [release.json](../epic_unified/release.json) before upload.

| File | Model | Rows | Bytes | SHA-256 prefix |
|:---|:---|---:|---:|:---|
| `ilPloInte3.2.txt.gz` | Deep | 113,971,908 | 57,454,627 | `be790c85eb4c` |
| `cgigas_uk_roslin_v1.txt.gz` | Bag | 198,420,888 | 91,047,707 | `d05bb63f2a58` |
| `ASM119413v2.txt.gz` | CNN | 416,885,800 | 116,677,965 | `1375ab067dc9` |
| `Ofas_2.0.txt.gz` | Bag | 328,090,834 | 104,140,611 | `ed425b487b0b` |
| `sSquSuc5.hap2.txt.gz` | Deep | 344,993,974 | 121,259,640 | `8aa60967d5e4` |

The v2 reserve differs only for dogfish. Its Bag file has the **same filename** and has SHA-256 prefix `094c06748c91`. Keep it in a separate directory.

## 2. Check the files locally

On the machine holding the private files, set `MAIN` to the directory containing exactly the five files. Run this from the Startline root.

```sh
python -m startline verify --role main "${MAIN:?Set MAIN to the v2.1 directory}"
```

Stop on a nonzero exit. The verifier checks the file set, sizes, gzip integrity, row format, row counts and both compressed and plaintext hashes. It reads the streams without extracting them. A digest match identifies the export. One column of scores alone cannot establish that the model used the right coordinates.

The [EPIC format](https://epic.autosome.org/docs/epic-submission-format) is a separate gzip file per species, one score in [0, 1] per line with up to five decimal places. Follow `template.test.bed.gz` in order, all plus rows then all minus rows, increasing coordinates within every interval on both strands. Startline writes exactly five decimals and LF.

For a second format check, run the [organizers’ validator](https://github.com/autosome-ru/EPIC_scoring) from its own directory. Use absolute paths for `MAIN` and `METRICS`, the latter pointing to EPIC’s `genome_metrics.json`. This Bash command uses `jq`.

```bash
(
  set -eu
  for assembly in ilPloInte3.2 cgigas_uk_roslin_v1 ASM119413v2 Ofas_2.0 sSquSuc5.hap2
  do
    rows=$(jq -er --arg a "$assembly" '.assemblies[$a].template.test.length' "$METRICS")
    printf '%s  ' "$assembly"
    bash ./validate "$rows" "$MAIN/$assembly.txt.gz"
  done
)
```

Expect five `ok` results. A local check does not record an upload.

## 3. Check the portal

- The team spokesperson checks the remaining quota. The [rules](https://epic.autosome.org/docs/general-rules) list ten files per team per day, counting each species separately.
- Match each file to the [correct species](https://epic.autosome.org/docs/species-and-genomes). Upload individual gzip files only. Avoid replacing a verified final file with an earlier experiment.
- Check all five latest entries for processing errors. Keep the species, local SHA-256, upload time and portal result in a private record. Allow time for the server to process corrections.

## 4. Complete the write-up

Use the [short description](method.md#short-description) for the method field. Check the actual form limits and adjust the text if the final uploads differ from v2.1.

- Confirm the leaderboard team name, member details and monitored contact email. The team decides authorship and permission to publish the write-up separately.
- Confirm the source of every training input and initial model before attesting to compliance. EPIC prohibits external annotations and experimental data. For any external pretrained model, give its name and version or checkpoint date. The [challenge paper, §2.6](https://pmc.ncbi.nlm.nih.gov/articles/PMC13621998/) also specifies publication before launch. Trace the earlier Plodia fit separately. Reusing project weights alone does not establish whether an external pretrained model was involved.
- Keep challenge data within the team under the [data agreement](https://epic.autosome.org/docs/data-usage-agreement). Describe any separate manuscript plans only if applicable.

**Reproducibility.** The current rules require medalists to supply a reproducible path from training data to predictions and a sequence-scoring tool. The paper also discusses code for consortium participation. This repository reproduces post-processing and verification. A complete handoff still needs the training pipeline, dependencies, model provenance and a working sequence scorer.
