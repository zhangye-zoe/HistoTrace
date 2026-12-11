# Conditional PathSCAN dataset

The source CoT file supplied by the project owner is distinct from the immutable `../original_anotation.json`. The migrated full JSON and three split files were generated locally from that exact source and are distributed separately. No original or v5/v6 data files are replaced. Recreate using:

```bash
node build_conditional.mjs /path/to/spdr_2671_cot_qa_chain_v3.json data/conditional/generated
```

See [template and supervision notes](../../templates/conditional/README.md) and [aggregate validation](../../statistics/conditional_validation.json).
