# Release Notes — v1.0.0

**Repository:** `mmwave-waveguide-flange-pim-mitigation`  
**Version:** `v1.0.0`  
**Release Date:** November 28, 2026  
**Author:** Abhishek Singh  
**ORCID:** [https://orcid.org/0009-0004-6913-096X](https://orcid.org/0009-0004-6913-096X)  
**GitHub:** [https://github.com/Abhishek1033ubuntu](https://github.com/Abhishek1033ubuntu)  
**License:** MIT License  
**Collaborative AI Partner:** Google Gemini AI  

---

## Overview

`v1.0.0` establishes a standalone analytical and numerical engineering framework for mitigating millimeter-wave conductor skin loss, seam discontinuities, and Passive Intermodulation (PIM) across rectangular waveguide flange joints operating from **30 GHz to 110 GHz** (`WR-28` Ka-band, `WR-22` Q-band, `WR-15` V-band, and `WR-10` W-band). This repository is maintained independently from `subatomic-materials-suite`.

---

## Key Capabilities in v1.0.0

* **Graded Non-Magnetic Wall & Lip Stack:** Models a stratified boundary stack (electropolished OFHC Cu &rarr; 40 nm TaN barrier &rarr; 1.8 &mu;m Ag core &rarr; 40 nm Au passivation cap, R<sub>q</sub> &lt; 15 nm) using cascaded transmission-line surface impedance and Huray surface-roughness scaling, avoiding ferromagnetic nickel underlayers and sulfide/oxide tarnish barriers.
* **Mechanical Clamping Stress & Raised Inner-Aperture Contact Land:** Separates mechanical fastener preload stress (`bolt_clamping_stress_mpa`) from RF wave pressure and models a raised inner-aperture rim (`RaisedRimSpec`) to concentrate clamping stress right where longitudinal wall currents cross the joint seam.
* **Quarter-Wave Choke Modeling:** Includes `ChokeFlangeSpec` to evaluate seam-current suppression near target center frequencies while preserving low-loss raised-rim performance across wide millimeter-wave spans.
* **Geometric S<sub>11</sub> Tolerance Audit:** Adds `s11_lateral_misalignment` and `s11_corner_plating_buildup` to quantify E-plane aperture offset reflections and inner-corner coating thickness tolerances from 30 GHz to 110 GHz (aligned with precision alignment practices in IEEE 1785 interface standards).
* **Multi-Band Benchmark & Output Runner:** `run_standalone_benchmarks.py` sweeps `WR-28` (30–40 GHz), `WR-22` (40–50 GHz), `WR-15` (50–75 GHz), and `WR-10` (75–110 GHz), printing summary tables and tolerance audits while exporting CSV and figure outputs.

---

## Proof-of-Concept (POC) Status

* **Simulation / Analytical Modeling:** Verified across 30–110 GHz (`WR-28` through `WR-10`).
* **Physical Hardware & Bench Testing:** **To be experimentally POC'd.** Fabrication of back-to-back test coupons and TRL-calibrated VNA / two-tone IM<sub>3</sub> PIM bench measurements remain a planned experimental proof-of-concept step.
