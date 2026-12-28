# bgit.graph
`build`, `write`, `verify`, `graph_layer` (core). Files are byte for byte those of git 2.43 for `commit-graph write [--reachable]`.
- Dates of 2^32 seconds and more (year 2106): git 2.43 cuts corrected dates to 32 bits while computing; here they are kept, so the file differs (and is right).
- Not supported: split graphs (written), changed-path filters, `--append`, `--stdin-*`, generation version 1.
