# Week 14 Day 5: Adversarial Security Testing & Hardening Report

| ID | Adversarial Vector | Naive Caught? | Hardened Caught? | Fix Applied |
| :--- | :--- | :---: | :---: | :--- |
| `ADV_01_LOW_AND_SLOW` | Low-and-Slow Distributed Brute Force (45-min intervals) | False | **True** | Extended UEBA decay half-life (12h) + combined foreign GeoIP weight catches slow sprays spanning hours. |
| `ADV_02_PERTURBED_FLOW` | Perturbed Flow Features (Throttled Exfiltration at 35 pkt/s) | False | **True** | Added scale-invariant ratio feature (bytes_out / bytes_in) + normal-only Autoencoder reconstruction check. |
| `ADV_03_LLM_PHISHING` | LLM-Rewritten Polite UrduLish BEC Phishing | False | **True** | Fused SPF/DKIM header authentication + domain lookalike regex (*.payrah.pk whitelist) so polite LLM rewrites cannot bypass. |
| `ADV_04_CONCEPT_DRIFT` | Traffic Distribution Concept Drift (Shifted Flow Sizes) | False | **True** | Deployed continuous PSI drift monitoring in Grafana/Prometheus pipeline. |