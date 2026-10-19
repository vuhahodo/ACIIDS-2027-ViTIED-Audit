---
title: TCR_RANK_PILOT_REPORT
type: note
permalink: rivf-engagement-benchmark/paper-upgrade/artifacts/tcr-rank-pilot/tcr-rank-pilot-report
---

# SOTA Phase 1: Tail-Anchored Creator Residual (TCR-Rank) Results

## 1. 5-Seed Average Metrics

```
                  pooled_spearman  creator_centered_spearman  ndcg_top10pct  precision_top10pct
model                                                                                          
Budget_B                  0.31707                    0.10494        0.69639             0.28415
Budget_D                  0.34560                    0.09738        0.69023             0.27910
PairLogit_Raw             0.22412                    0.13335        0.63965             0.20216
Tail_Classifier           0.30219                    0.08750        0.69786             0.30041
Naive_Fusion_b33          0.36310                    0.11969        0.69854             0.29504
CC_Residual               0.34560                    0.09422        0.69023             0.27910
TCR_Rank                  0.35443                    0.09516        0.68952             0.29330
TCR_Full                  0.35719                    0.09465        0.69185             0.29601
```

## 2. Paired Contrasts vs Budget D

```
           model       Delta_Pooled       Delta_Within       Delta_NDCG10          Delta_P10
        Budget_B -0.02853 (±0.0262) +0.00756 (±0.0092) +0.00615 (±0.0278) +0.00505 (±0.0294)
   PairLogit_Raw -0.12148 (±0.0429) +0.03598 (±0.0212) -0.05058 (±0.0388) -0.07694 (±0.0429)
 Tail_Classifier -0.04341 (±0.0536) -0.00988 (±0.0168) +0.00763 (±0.0425) +0.02132 (±0.0219)
Naive_Fusion_b33 +0.01750 (±0.0173) +0.02231 (±0.0156) +0.00831 (±0.0253) +0.01594 (±0.0176)
     CC_Residual +0.00000 (±0.0000) -0.00316 (±0.0057) +0.00000 (±0.0000) +0.00000 (±0.0000)
        TCR_Rank +0.00882 (±0.0075) -0.00222 (±0.0074) -0.00072 (±0.0098) +0.01420 (±0.0087)
        TCR_Full +0.01158 (±0.0131) -0.00272 (±0.0090) +0.00162 (±0.0172) +0.01691 (±0.0113)
```