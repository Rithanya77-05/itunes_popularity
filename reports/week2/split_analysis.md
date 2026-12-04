# Artist-Aware Split Analysis

Generated: 2026-11-28T04:04:46.430140+00:00
Splitting method: `StratifiedGroupKFold`
Random seed: `42`

Post-audio-validation adjustment: tracks 99134, 108925, and 133297 were
excluded as invalid source audio. They were all in Train; no replacements
were added. The split CSVs below reflect the filtered dataset.

## Split Sizes

| Split | Tracks | Artists | % of Total |
|:------|-------:|--------:|-----------:|
| Train | 2139 | 1305 | 71.4% |
| Val   | 429 | 260 | 14.3% |
| Test  | 429 | 261 | 14.3% |
| **Total** | **2997** | **1826** | 100.0% |

## Artist Overlap Verification

- Train ∩ Val : **0 artists** ✅
- Train ∩ Test: **0 artists** ✅
- Val ∩ Test  : **0 artists** ✅
- **Overlap-free: True**

> **Why artist-aware splitting matters:** If the same artist appears in both
> training and test sets, the model may learn artist-specific acoustic
> signatures (voice timbre, production style) rather than genre patterns.
> This would inflate test accuracy and produce a model that cannot
> generalise to unseen artists.

## Genre Distribution by Split

| Genre | Total | Train | Val | Test |
|:------|------:|------:|----:|-----:|
| Electronic | 374 | 266 | 54 | 54 |
| Experimental | 374 | 266 | 54 | 54 |
| Folk | 375 | 268 | 54 | 53 |
| Hip-Hop | 375 | 268 | 53 | 54 |
| Instrumental | 375 | 267 | 54 | 54 |
| International | 375 | 269 | 53 | 53 |
| Pop | 375 | 268 | 53 | 54 |
| Rock | 374 | 267 | 54 | 53 |

## Design Notes

- Groups are defined by **artist_id**. Artists with `NaN` ID are treated as
  their own group (group = -1).
- `StratifiedGroupKFold(n_splits=7)` stratifies on `genre_top` while
  keeping all tracks of one artist in the same fold.
- Genre proportions may deviate slightly from 375/375/375 because artist
  boundaries take priority over exact class balance.
- **Never** use validation or test data for feature selection, threshold
  tuning, or preprocessing decisions.