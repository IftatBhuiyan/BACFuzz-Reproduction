# BACFuzz quad-chart images

Upload the PNG files. They are 2700 x 1800 and use the same poster-safe visual system.

1. `01_bacfuzz_pipeline.png`  
   Caption: BACFuzz combines role-specific request collection, LLM-guided reference analysis, cross-role and object-level replay, SQL effect checking, and permission-aware validation.

2. `02_deepseek_reference_coverage.png`  
   Caption: DeepSeek reanalysis completed for 1,776 eligible saved requests with zero model-call failures; 139 files contained 264 reference-parameter occurrences.

3. `03_checker_alerts_by_target.png`  
   Caption: The ten updated checker runs produced 29 alerts (24 BFLA and 5 BOLA) with zero tracebacks. Alerts are candidates, not automatically confirmed vulnerabilities.

4. `04_validation_outcomes.png`  
   Caption: Permission, source, SQL-effect, and clean-replay review separated four newly verified reproductions and one earlier validated case from incomplete or unconfirmed alerts.

The matching SVG files are included for lossless resizing. Do not change “alerts” to “vulnerabilities” in figures 3 or 4; that would overstate the experimental evidence.
