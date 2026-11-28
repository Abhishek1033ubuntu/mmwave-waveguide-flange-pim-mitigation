# Millimeter-Wave Waveguide & Flange Boundary / PIM Optimizer (30 &ndash; 110 GHz)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0004--6913--096X-A6CE39?logo=orcid&logoColor=white)](https://orcid.org/0009-0004-6913-096X)
[![Frequency Band](https://img.shields.io/badge/Band-30--110%20GHz%20(WR--28%20to%20WR--10)-007EC6)](https://standards.ieee.org/ieee/1785.1/11485/)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Status](https://img.shields.io/badge/Hardware%20POC-To%20Be%20Experimentally%20POC'd-orange)](#)
[![AI Collaboration](https://img.shields.io/badge/AI%20Partner-Google%20Gemini-4285F4?logo=googlegemini&logoColor=white)](https://gemini.google.com/)

**Author:** Abhishek Singh  
**ORCID:** [https://orcid.org/0009-0004-6913-096X](https://orcid.org/0009-0004-6913-096X)  
**GitHub:** [https://github.com/Abhishek1033ubuntu](https://github.com/Abhishek1033ubuntu)  
**License:** MIT License  
**Collaborative AI Partner:** Google Gemini AI

---

## 1. The Case Study: Problem Above 30 GHz

In millimeter-wave rectangular waveguides operating from **30 GHz to 110 GHz** (WR-28 Ka-band, WR-22 Q-band, WR-15 V-band, and WR-10 W-band), electromagnetic skin depth &delta; shrinks into the sub-micron range:

&delta; = &radic;(2 / (&omega; &mu;<sub>0</sub> &mu;<sub>r</sub> &sigma;))

At these frequencies, two coupled boundary effects degrade transmission loss and signal linearity:

1. **Surface-Roughness Skin Loss:** Microscopic surface asperities and rough finishes comparable to or larger than &delta; increase conductor attenuation above smooth-wall predictions.
2. **Passive Intermodulation (PIM) &amp; Seam Discontinuities:** At bolted flange joints and inner aperture edges, ferromagnetic underlayers (such as nickel in ENIG), sulfide/oxide tarnish films on silver, non-linear metal-oxide-metal (MOM) micro-contacts, and mechanical bolt-torque variation or lateral pin misalignment introduce reflection (S<sub>11</sub>) and third-order intermodulation (IM<sub>3</sub>).

---

## 2. Mitigation Architecture

* **Graded Non-Magnetic Wall &amp; Rim Stack:** Electropolished OFHC Cu &rarr; TaN diffusion barrier (40 nm) &rarr; high-conductivity Ag core (1.8 &mu;m) &rarr; ultrathin Au passivation cap (40 nm) with low surface roughness (R<sub>q</sub> &lt; 15 nm). This avoids ferromagnetic nickel hysteresis and oxide/sulfide tunneling barriers while carrying RF currents in a high-conductivity noble/non-magnetic boundary stack.
* **Mechanical Bolt Clamping Stress &amp; Raised Inner-Aperture Contact Land:** Models mechanical fastener preload stress (`bolt_clamping_stress_mpa` on the mating land, distinct from RF wave pressure) and concentrates clamping stress onto a raised inner-aperture rim right where wall currents cross the joint.
* **Quarter-Wave Choke Geometry:** Models seam-current suppression near a target frequency (`design_freq_hz`) to decouple outer mechanical contact points from peak millimeter-wave fields within the choke passband.
* **Geometric S<sub>11</sub> Tolerance Model:** Quantifies E-plane lateral flange misalignment and inner-corner coating thickness variation across WR-28 through WR-10.

---

## 3. Experimental Proof-of-Concept (POC) Status

* **Simulation / Analytical Status:** Complete across 30 &ndash; 110 GHz (WR-28, WR-22, WR-15, and WR-10).
* **Hardware Status:** **To be experimentally POC'd.** Physical back-to-back waveguide test coupons (ENIG baseline, tarnished Ag control, graded Cu/TaN/Ag/Au raised-rim, and choke variants) and calibrated VNA / two-tone IM<sub>3</sub> bench tests are planned for experimental proof-of-concept.

---

## 4. International Reference Links

* [A Review of the IEEE 1785 Standards for Rectangular Waveguides (NIST)](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=922798)
* [IEEE 1785.1 Standard Overview (IEEE SA)](https://standards.ieee.org/ieee/1785.1/11485/)
* [Passive-Intermodulation Analysis Between Rough Rectangular Waveguide Flanges (ResearchGate / IEEE MTT)](https://www.researchgate.net/publication/3131016_Passive-intermodulation_analysis_between_rough_rectangular_waveguide_flanges)
* [What is a Choke Flange? (RF Essentials)](https://rfessentials.com/resources/rf-glossary/choke-flange/)
* [What is Gold Plating (Waveguide)? (RF Essentials)](https://rfessentials.com/resources/rf-glossary/gold-plating-waveguide/)
* [Why Use Waveguide Components in Millimeter Wave Systems (Dolph Microwave)](https://www.dolphmicrowave.com/default/why-use-waveguide-components-in-millimeter-wave-systems/)

---

## 5. Repository Structure

## Repository Structure

```text
mmwave-waveguide-flange-pim-mitigation/
├── LICENSE                                  # MIT License (Copyright (c) 2026 Abhishek Singh)
├── CITATION.cff                             # Author metadata, ORCID, and software citation file
├── README.md                                # Case study, boundary stack, tolerance budget, and POC plan
├── waveguide_flange_optimizer.py            # Core 30-110 GHz surface impedance, raised-rim, choke & S11 engine
├── run_standalone_benchmarks.py             # Multi-band sweep runner (WR-28 to WR-10) & tolerance audit
└── results/
    ├── broadband_mmwave_flange_results.csv  # 340-point sweep data (joint loss & IM3 across 30-110 GHz)
    └── broadband_mmwave_flange_30_110ghz.png # Two-panel insertion loss & IM3 comparison plot
```

## ⚡ Support

| Platform | Link |
| :--- | :--- |
| **PayPal** | [![PayPal](https://img.shields.io/badge/Donate-PayPal-blue.svg?logo=paypal)](https://www.paypal.me/Abhishek1033ubuntu) |
| **GitHub Sponsors** | [![GitHub Sponsors](https://img.shields.io/badge/Sponsor-GitHub-ea4aaa.svg?logo=github)](https://github.com/sponsors/Abhishek1033ubuntu) |
