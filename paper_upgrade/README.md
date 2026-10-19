---
title: README
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/readme
---

# Paper Upgrade Workspace

## Objective

Upgrade the rejected CSoNet paper into a substantially stronger
research paper suitable for submission to a higher-ranked conference.

This is NOT only a manuscript-editing task.

The project must be scientifically re-audited and may require:
- redesigning experiments,
- modifying research code,
- rerunning experiments,
- correcting methodology,
- adding statistical validation,
- strengthening novelty,
- and rewriting the manuscript based only on verified evidence.

---

## Important Files

### Original submitted paper
`paper_upgrade/CURRENT_PAPER.pdf`

This is the paper that received the reviewer comments.

### Reviewer comments
`paper_upgrade/REVIEWERS.md`

Treat the reviewer comments as primary requirements to investigate,
not merely text-editing requests.

### Existing revised manuscript

Search the repository for the manuscript revised by the previous team member.

Do NOT assume that this revision correctly resolves the reviews.

Compare:

Original paper
→ Reviewer criticism
→ Existing revision
→ Actual code/data/experiments

### Research code and data

The relevant implementation and datasets are located elsewhere in this
repository.

Inspect the complete repository before deciding which files are relevant.

Do NOT copy or reorganize datasets/code unless necessary.

---

## Roles

### Codex
Principal Researcher / Research Lead / Scientific Reviewer

Responsibilities:
- audit scientific validity;
- audit reviewer issues;
- inspect code/data;
- design experiments;
- assign implementation tasks to Gemini;
- verify Gemini's results;
- decide whether evidence supports paper claims;
- approve final manuscript content.

### Gemini
Research Engineer

Responsibilities:
- inspect and modify code when instructed;
- implement experiments;
- execute experiments;
- produce reproducible artifacts;
- report results to Codex;
- correct implementation when Codex identifies problems.

Gemini must NOT independently declare that the paper is scientifically ready.

---

## Core Rule

DO NOT optimize the manuscript before validating the research.

The required workflow is:

Paper
→ Reviews
→ Code/Data Audit
→ Research Questions
→ Experiment Design
→ Implementation
→ Experiments
→ Scientific Review
→ Iteration
→ Evidence Freeze
→ Paper Rewrite

Never fabricate:
- results,
- experiments,
- metrics,
- citations,
- statistical significance,
- or methodological details.

Every final quantitative claim must be traceable to an actual experiment.