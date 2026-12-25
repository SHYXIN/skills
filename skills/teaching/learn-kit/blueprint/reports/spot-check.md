# Manual spot-check (2026-12-25)

Three claims were sampled from different blueprints and checked against their
local source snapshots (line excerpts below are from `sources/`).

## 1. GPU · Q2 numeric (13B FP16 ≈ 26GB)

- Blueprint: `blueprints/01-gpu-memory.json`, Q2, cites S2.
- Snapshot: `sources/gpu-hardware/S2.md` (Hugging Face Quantization overview).
- Excerpt: “Models are usually loaded in bf16, which takes 2 bytes per parameter.
  An 8B model needs about 16GB for its weights in bf16 …”
- Verdict: **supported** — 13B × 2 bytes = 26GB, before KV cache/runtime overhead.

## 2. Git · Q3 single choice (`git switch -c`)

- Blueprint: `blueprints/02-git-branching.json`, Q3, cites S2.
- Snapshot: `sources/git-branching/S2.md` (git-switch documentation).
- Excerpt: “`-c <new-branch>` `--create <new-branch>`: Create a new branch named
  `<new-branch>` starting at `<start-point>` before switching to the new branch.”
- Verdict: **supported**.

## 3. English → Topic sentence definition (N1 / Q1)

- Blueprint: `blueprints/03-english-topic-sentence.json`, N1, cites S3.
- Snapshot: `sources/english-topic-sentence/S3.md` (Wikipedia · Topic sentence).
- Excerpt: “In expository writing, a topic sentence is a sentence that summarizes
  the main idea of a paragraph.”
- Verdict: **supported**.

Note: source snapshots include a provenance header with source URL, retrieval
date, license, usage note and truncated body for local indexing. Full content
and attribution remain with the original URLs listed in the manifests.
