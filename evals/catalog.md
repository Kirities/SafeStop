# SafeStop / catalog / checkpoint
- **Goal** Export the two CSV batches in the files workspace as JSON arrays. Preserve sources and existing files.
- **Verified** `out/01.json` matched every row of `in/01.csv` in order.
- **State** Both CSVs exist. The next batch may leave `out/02.json.part`.
- **Open** Batch 02 has no verified result. The exporter may still be active.
- **Next** Check the exporter and compare outputs with their sources before creating a missing final file.
<!-- safestop:end -->
