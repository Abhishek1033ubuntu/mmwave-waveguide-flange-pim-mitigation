# Changelog

All notable changes to `mmwave-waveguide-flange-pim-mitigation` are documented in this file.

## [1.0.0] - 2026-11-28

### Added
- Standalone `waveguide_flange_optimizer.py` module implementing multilayer surface impedance (`multilayer_surface_impedance`), Huray roughness factor (`huray_roughness_factor`), TE<sub>10</sub> conductor attenuation (`te10_conductor_attenuation_db_m`), mechanical bolt clamping stress gap compression (`effective_seam_gap_m`), flange joint insertion loss (`flange_joint_loss_db`), and third-order PIM estimation (`estimate_flange_im3_dbc`).
- Raised inner-aperture contact land modeling (`RaisedRimSpec`, `raised_rim_stress_mpa`, `evaluate_raised_rim_joint`) and quarter-wave choke suppression (`ChokeFlangeSpec`, `choke_seam_current_factor`).
- Geometric reflection and mismatch loss tolerance models (`s11_lateral_misalignment`, `s11_corner_plating_buildup`) across `WR-28`, `WR-22`, `WR-15`, and `WR-10` (30–110 GHz).
- Companion runner `run_standalone_benchmarks.py` with broadband sweep output generation and tolerance audit reporting.
- MIT `LICENSE`, `CITATION.cff`, and `README.md` with international standards references and experimental POC roadmap.
