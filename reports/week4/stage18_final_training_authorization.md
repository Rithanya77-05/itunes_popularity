# ArtistPulse Stage 1.8 - Final Training Authorization

**Decision date:** 2026-12-03

## Independent decisions

- Technical readiness: `TECHNICALLY_READY_WITH_REDUCED_GENRES`
- Rights authorization: `NOT_AUTHORIZED_FOR_NEW_TRAINING`
- Overall: `HISTORICAL FEATURES ONLY — RIGHTS CLARIFICATION REQUIRED`

## Seven-genre feasibility

- Candidate tracks: 268
- Candidate artists: 169
- Candidate tracks already represented in existing features: 268
- Candidate tracks not represented: 0
- Existing feature coverage: 100.00%
- Artist overlap among candidate historical splits: train/validation 0, train/test 0, validation/test 0
- Authorized for new training: 0

The existing 75-feature matrix is technically complete enough for a separate seven-genre plan, and the historical train/validation/test candidates show no artist overlap. This does not establish rights authorization. Stage 1.8 therefore preserves the Week 3 benchmark and prohibits new training.


## Protected-file integrity

Before-and-after hashes are equal: True.

| Protected file | Before SHA-256 | After SHA-256 | Unchanged |
|---|---|---|---|
| data/processed/fma_features.csv | 060f4c61de894fe6b33ba24b59357919fdfaa5cc781ec2717ea36e680210e394 | 060f4c61de894fe6b33ba24b59357919fdfaa5cc781ec2717ea36e680210e394 | YES |
| data/processed/fma_train_features.csv | dbc59c93b937290967fcb6550217beab56c9eea731c42243d6b84a41656f68db | dbc59c93b937290967fcb6550217beab56c9eea731c42243d6b84a41656f68db | YES |
| data/processed/fma_val_features.csv | 1b0733845e42fd95ab74beb3860c8e466783e415c0647523141ce2bf7fb2cb03 | 1b0733845e42fd95ab74beb3860c8e466783e415c0647523141ce2bf7fb2cb03 | YES |
| data/processed/fma_test_features.csv | 7f29988633712b25bdaf6b9e72ab0bbdb1ec2156747b27f8c01b217cffdea438 | 7f29988633712b25bdaf6b9e72ab0bbdb1ec2156747b27f8c01b217cffdea438 | YES |
| data/processed/fma_feature_extraction_manifest.json | c4a0fc5fe095d3272af1f522d49971984d66a5dda0048cfce6b11294532d8c6f | c4a0fc5fe095d3272af1f522d49971984d66a5dda0048cfce6b11294532d8c6f | YES |
| data/manifests/fma_selected_3000.csv | af1e3bcbe641f25b0bca5df04869247686a8322b2c25532a72e3dd3c91e87bd4 | af1e3bcbe641f25b0bca5df04869247686a8322b2c25532a72e3dd3c91e87bd4 | YES |
| data/manifests/fma_train.csv | e68acc870c48d3de05fec872d3b427ce93659e5a2bd04edcba21f8d46ce119a9 | e68acc870c48d3de05fec872d3b427ce93659e5a2bd04edcba21f8d46ce119a9 | YES |
| data/manifests/fma_val.csv | 4b47d305587c3a49d913fdd86e00d47dbe057934302ba5dd0a4c8ce1b8f9d382 | 4b47d305587c3a49d913fdd86e00d47dbe057934302ba5dd0a4c8ce1b8f9d382 | YES |
| data/manifests/fma_test.csv | 0542437dba42f631fa4e67d8f9666f3e5bf0824ecacaef47d32ae0fb2e317393 | 0542437dba42f631fa4e67d8f9666f3e5bf0824ecacaef47d32ae0fb2e317393 | YES |
| data/manifests/fma_stage153_corrected_license_register.csv | 6d5fe74b5fecca69d5e63fb0a90e96137278d857e70b36227a006b6becba2c94 | 6d5fe74b5fecca69d5e63fb0a90e96137278d857e70b36227a006b6becba2c94 | YES |
| data/manifests/fma_stage152_candidate_validation.csv | f52b4fc2e02ea799463359c0bcf30f5dde3bae722fa6a3b0fd3ec56d9d3daa5a | f52b4fc2e02ea799463359c0bcf30f5dde3bae722fa6a3b0fd3ec56d9d3daa5a | YES |
| data/manifests/stage17_experiment_dataset_plan.csv | 9a766c8e0f654d4de9d884a266c0d7f8bc39319862728483a960aba324bb1896 | 9a766c8e0f654d4de9d884a266c0d7f8bc39319862728483a960aba324bb1896 | YES |
| models/genre_classifier_metadata.json | a5a6ead6ece55fcb202265d1f783159c7d8e5b83527962124456c9a9044f5f77 | a5a6ead6ece55fcb202265d1f783159c7d8e5b83527962124456c9a9044f5f77 | YES |
| models/genre_classifier.joblib | db601782976d623bb5da48404c2192d6fc6ca54e37409f0aeb91c4371b396542 | db601782976d623bb5da48404c2192d6fc6ca54e37409f0aeb91c4371b396542 | YES |
| experiments/week3_final_model_selection.json | 5535315605cd9220f5895c35bfb550301b546c6fa369a11808e1073a18fb8741 | 5535315605cd9220f5895c35bfb550301b546c6fa369a11808e1073a18fb8741 | YES |
| experiments/week3_final_evaluation.json | 597cbf7feb95b4d4dc09bd83e9b0020280df182b4bfd88cc179af6ee2d0cdd3e | 597cbf7feb95b4d4dc09bd83e9b0020280df182b4bfd88cc179af6ee2d0cdd3e | YES |
| reports/week2/fma_full_feature_integrity_report.md | e6e99ec9775a0d5dac12d9b193d19fb7601b4c3616ca88de2f716010a8238f4b | e6e99ec9775a0d5dac12d9b193d19fb7601b4c3616ca88de2f716010a8238f4b | YES |
| reports/week3/final_model_report.md | f566ad1b98c5990f793a988f1342c8c32605cf2d46f9df75ab3f7702e378da79 | f566ad1b98c5990f793a988f1342c8c32605cf2d46f9df75ab3f7702e378da79 | YES |
| reports/week4/stage153_corrected_license_policy.md | 6f4512e7918a03a0c9fd04ab027a3a483eccf763c5f0471541efe99f1f736ba9 | 6f4512e7918a03a0c9fd04ab027a3a483eccf763c5f0471541efe99f1f736ba9 | YES |
| reports/week4/stage153_rights_and_ml_use_assessment.md | a2ce58c7df911d29270c9557022f1cda2b011d903834dd8371073a3c7eb29def | a2ce58c7df911d29270c9557022f1cda2b011d903834dd8371073a3c7eb29def | YES |
| reports/week4/stage153_final_readiness_decision.md | 8d61eadf93f553945ee75c70fd25b0ade01aee77cd92f87c1514856ad38880de | 8d61eadf93f553945ee75c70fd25b0ade01aee77cd92f87c1514856ad38880de | YES |
| reports/week4/stage17_genre_selection.md | 798cd262e301078c7cc194248130c03f82806dce3a44fffa6b04c6fca0e85a73 | 798cd262e301078c7cc194248130c03f82806dce3a44fffa6b04c6fca0e85a73 | YES |
| reports/week4/stage17_experiment_dataset_decision.md | 5f7f25e8deec5fedbc6de61ce790695028ea69cf805c1a4dd4c795308f68cf2d | 5f7f25e8deec5fedbc6de61ce790695028ea69cf805c1a4dd4c795308f68cf2d | YES |
| reports/week4/stage17_final_readiness_decision.md | fdac9d002e5bcdbde1abb2195225a02fc7d48bc8a867c857f09faff7ac937087 | fdac9d002e5bcdbde1abb2195225a02fc7d48bc8a867c857f09faff7ac937087 | YES |
