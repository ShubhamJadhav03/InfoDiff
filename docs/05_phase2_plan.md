# Phase 2 — Real Data and EDA Plan

**Status: in progress.**

1. **Confirm access and provenance:** record the exact source release, checksum,
   retrieval date, citation, and usage terms.
2. **Inspect the raw source:** validate column structure, identifiers, path syntax,
   counts, and timestamp values without presuming undocumented units.
3. **Ingest cascades:** parse records incrementally and preserve raw values and path
   ordering.
4. **Validate and report:** surface malformed records, compare declared counts with all
   path entries (including root markers), and investigate repeated endpoints.
5. **Explore the data:** summarize cascade sizes, path depths, and user counts; defer
   temporal analysis until timestamp semantics are confirmed.
6. **Define downstream data products:** document any reproducible transformations
   before feature engineering or model-ready splits.

The parser, structural scanner, validation helpers, EDA tables, and sample/full-file
inspection commands are implemented. Dataset provenance, timestamp interpretation,
semantics of repeated endpoints/counts, and real-data reruns are outstanding. No
diffusion model has been trained or evaluated.
