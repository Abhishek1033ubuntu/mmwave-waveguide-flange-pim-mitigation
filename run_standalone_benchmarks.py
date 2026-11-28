"""
Companion Benchmark & Tolerance Runner for Millimeter-Wave Waveguide & Flange Optimizer
Repository: mmwave-waveguide-flange-pim-mitigation (MIT License)
Author: Abhishek Singh
ORCID: https://orcid.org/0009-0004-6913-096X
GitHub: https://github.com/Abhishek1033ubuntu
Collaborative AI Partner: Google Gemini AI
Copyright (c) 2026 Abhishek Singh. Licensed under the MIT License.
"""

import csv
import os
import numpy as np
import matplotlib.pyplot as plt
import waveguide_flange_optimizer as wfo


def build_standard_bands() -> list[tuple[str, wfo.WaveguideGeometry, float, float, float, int]]:
    """Return WR-28 (Ka), WR-22 (Q), WR-15 (V), and WR-10 (W) waveguide specs."""
    return [
        ("WR-28 (Ka)", wfo.WaveguideGeometry("WR-28", 7.112e-3, 3.556e-3), 30.0e9, 40.0e9, 35.0e9, 60),
        ("WR-22 (Q)",  wfo.WaveguideGeometry("WR-22", 5.690e-3, 2.845e-3), 40.0e9, 50.0e9, 45.0e9, 60),
        ("WR-15 (V)",  wfo.WaveguideGeometry("WR-15", 3.759e-3, 1.880e-3), 50.0e9, 75.0e9, 62.5e9, 100),
        ("WR-10 (W)",  wfo.WaveguideGeometry("WR-10", 2.540e-3, 1.270e-3), 75.0e9, 110.0e9, 92.5e9, 120),
    ]


def build_coating_stacks() -> tuple[list[wfo.CoatingLayer], list[wfo.CoatingLayer], list[wfo.CoatingLayer]]:
    """Return ENIG baseline, tarnished Ag control, and graded Cu/TaN/Ag/Au stacks."""
    enig_stack = [
        wfo.CoatingLayer("Au_flash", 50e-9, 4.10e7, 1.0, -3.4e-5, 0.02),
        wfo.CoatingLayer("Electroless_Ni", 2.0e-6, 1.43e7, 100.0, 600.0, 0.0),
        wfo.CoatingLayer("OFHC_Cu", np.inf, 5.96e7, 1.0, -9.6e-6, 0.65),
    ]
    ag_stack = [
        wfo.CoatingLayer("Ag_tarnished", 2.5e-6, 6.30e7, 1.0, -2.4e-5, 0.55),
        wfo.CoatingLayer("OFHC_Cu", np.inf, 5.96e7, 1.0, -9.6e-6, 0.65),
    ]
    champion_stack = [
        wfo.CoatingLayer("Au_passivation", 40e-9, 4.10e7, 1.0, -3.4e-5, 0.0),
        wfo.CoatingLayer("Ag_core", 1.8e-6, 6.30e7, 1.0, -2.4e-5, 0.0),
        wfo.CoatingLayer("TaN_barrier", 40e-9, 0.50e7, 1.0, 1.2e-5, 0.0),
        wfo.CoatingLayer("Electropolished_Cu", np.inf, 5.96e7, 1.0, -9.6e-6, 0.0),
    ]
    return enig_stack, ag_stack, champion_stack


def run_tolerance_audit() -> None:
    """Print lateral misalignment and inner-corner plating buildup S11 budgets."""
    budgets = [
        (wfo.WaveguideGeometry("WR-28 (Ka)", 7.112e-3, 3.556e-3), np.array([35.0e9]), 15e-6, 5e-6),
        (wfo.WaveguideGeometry("WR-22 (Q)",  5.690e-3, 2.845e-3), np.array([45.0e9]), 12e-6, 4e-6),
        (wfo.WaveguideGeometry("WR-15 (V)",  3.759e-3, 1.880e-3), np.array([62.5e9]), 8e-6,  3e-6),
        (wfo.WaveguideGeometry("WR-10 (W)",  2.540e-3, 1.270e-3), np.array([92.5e9]), 5e-6,  2e-6),
    ]
    print("\n=== Geometric Tolerance Budget (30 - 110 GHz) ===")
    for wg, f_arr, max_offset_m, max_buildup_m in budgets:
        _, s11_off, loss_off = wfo.s11_lateral_misalignment(f_arr, wg, max_offset_m)
        _, s11_bu, loss_bu = wfo.s11_corner_plating_buildup(f_arr, wg, max_buildup_m)
        print(
            f"{wg.band_name:10s} @ {f_arr[0]/1e9:4.1f} GHz | "
            f"Offset {max_offset_m*1e6:4.1f} um -> S11={s11_off[0]:5.1f} dB (Loss={loss_off[0]:.5f} dB) | "
            f"Buildup {max_buildup_m*1e6:3.1f} um -> S11={s11_bu[0]:5.1f} dB (Loss={loss_bu[0]:.5f} dB)"
        )


def run_all_benchmarks(output_dir: str = "results") -> None:
    """Execute 30-110 GHz flange sweeps, save CSV and PNG plots, and print tolerance audit."""
    os.makedirs(output_dir, exist_ok=True)
    csv_path = os.path.join(output_dir, "broadband_mmwave_flange_results.csv")
    plot_path = os.path.join(output_dir, "broadband_mmwave_flange_30_110ghz.png")

    bands = build_standard_bands()
    enig_stack, ag_stack, champion_stack = build_coating_stacks()

    enig_flange = wfo.FlangeInterfaceSpec("ENIG_Flat", 4.0e-6, 15.0, 180e-9, 2800.0, 2.5e-3)
    ag_flange = wfo.FlangeInterfaceSpec("Ag_Flat", 2.5e-6, 20.0, 120e-9, 450.0, 2.5e-3)
    champ_flange = wfo.FlangeInterfaceSpec("Champion_Joint", 1.5e-6, 20.0, 15e-9, 250.0, 2.5e-3)
    raised_rim = wfo.RaisedRimSpec(True, rim_width_m=0.8e-3, rim_height_m=0.5e-6, stress_concentration=1.8)

    rows = []
    fig, (ax_loss, ax_im3) = plt.subplots(2, 1, figsize=(11, 8.5), sharex=True, dpi=300)

    series_meta = [
        ("ENIG Flat Flange (15 MPa)", "#D9534F", "--"),
        ("Tarnished Ag Flat Flange (20 MPa)", "#F0AD4E", "-."),
        ("Graded Cu/TaN/Ag/Au Flat (20 MPa)", "#377EB8", ":"),
        ("Graded Cu/TaN/Ag/Au + Raised Rim", "#1B9E77", "-"),
        ("Graded + Raised Rim + Choke (bw=0.25)", "#7570B3", "-"),
    ]

    print("=== Broadband Waveguide Flange Benchmark (30 - 110 GHz) ===")
    for band_idx, (b_name, wg, f_start, f_stop, f_center, n_pts) in enumerate(bands):
        freqs = np.linspace(f_start, f_stop, n_pts)
        choke_wide = wfo.ChokeFlangeSpec(
            enabled=True, design_freq_hz=f_center, groove_depth_m=wfo.C_0 / (4.0 * f_center), fractional_bw=0.25
        )

        _, l_enig, im_enig = wfo.evaluate_raised_rim_joint(freqs, wg, enig_stack, enig_flange, None, None)
        _, l_ag, im_ag = wfo.evaluate_raised_rim_joint(freqs, wg, ag_stack, ag_flange, None, None)
        _, l_flat, im_flat = wfo.evaluate_raised_rim_joint(freqs, wg, champion_stack, champ_flange, None, None)
        _, l_rim, im_rim = wfo.evaluate_raised_rim_joint(freqs, wg, champion_stack, champ_flange, raised_rim, None)
        _, l_choke, im_choke = wfo.evaluate_raised_rim_joint(freqs, wg, champion_stack, champ_flange, raised_rim, choke_wide)

        band_data = [
            (l_enig, im_enig),
            (l_ag, im_ag),
            (l_flat, im_flat),
            (l_rim, im_rim),
            (l_choke, im_choke),
        ]

        for idx, (loss_arr, im3_arr) in enumerate(band_data):
            lbl, col, ls = series_meta[idx]
            legend_lbl = lbl if band_idx == 0 else None
            ax_loss.plot(freqs / 1e9, loss_arr, color=col, linestyle=ls, linewidth=2.0, label=legend_lbl)
            ax_im3.plot(freqs / 1e9, im3_arr, color=col, linestyle=ls, linewidth=2.0, label=legend_lbl)

        mid = n_pts // 2
        print(
            f"{b_name:10s} | Center {freqs[mid]/1e9:5.1f} GHz -> "
            f"ENIG: {l_enig[mid]:.5f} dB ({im_enig[mid]:.1f} dBc) | "
            f"Rim: {l_rim[mid]:.5f} dB ({im_rim[mid]:.1f} dBc) | "
            f"Rim+Choke: {l_choke[mid]:.5f} dB ({im_choke[mid]:.1f} dBc)"
        )

        for i in range(n_pts):
            rows.append([
                b_name,
                round(freqs[i] / 1e9, 4),
                round(float(l_enig[i]), 6),
                round(float(im_enig[i]), 2),
                round(float(l_ag[i]), 6),
                round(float(im_ag[i]), 2),
                round(float(l_flat[i]), 6),
                round(float(im_flat[i]), 2),
                round(float(l_rim[i]), 6),
                round(float(im_rim[i]), 2),
                round(float(l_choke[i]), 6),
                round(float(im_choke[i]), 2),
            ])

    with open(csv_path, "w", newline="", encoding="utf-8") as f_csv:
        writer = csv.writer(f_csv)
        writer.writerow([
            "Band", "Freq_GHz",
            "ENIG_Loss_dB", "ENIG_IM3_dBc",
            "Ag_Tarnished_Loss_dB", "Ag_Tarnished_IM3_dBc",
            "Champion_Flat_Loss_dB", "Champion_Flat_IM3_dBc",
            "Champion_RaisedRim_Loss_dB", "Champion_RaisedRim_IM3_dBc",
            "Champion_RimChoke_Loss_dB", "Champion_RimChoke_IM3_dBc",
        ])
        writer.writerows(rows)

    for b_freq in (40.0, 50.0, 75.0):
        ax_loss.axvline(b_freq, color="#666666", linestyle=":", linewidth=1.0)
        ax_im3.axvline(b_freq, color="#666666", linestyle=":", linewidth=1.0)

    ax_loss.set_ylabel("Single-Flange Joint Loss (dB)", fontweight="bold")
    ax_loss.set_title(
        "Broadband Millimeter-Wave Flange Loss & IM3 PIM Sweep (30 - 110 GHz)\n"
        "Author: Abhishek Singh | Collaborative AI Partner: Google Gemini AI",
        fontsize=11,
        fontweight="bold",
    )
    ax_loss.grid(True, alpha=0.3)
    ax_loss.legend(loc="upper left", fontsize=8.5, frameon=True)

    ax_im3.set_xlabel("Operating Frequency (GHz)", fontweight="bold")
    ax_im3.set_ylabel("Estimated Flange IM3 (dBc)", fontweight="bold")
    ax_im3.set_xlim(30, 110)
    ax_im3.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(plot_path, dpi=300, bbox_inches="tight")
    plt.close(fig)

    run_tolerance_audit()
    print(f"\nSaved CSV table -> {csv_path}")
    print(f"Saved figure    -> {plot_path}")


if __name__ == "__main__":
    run_all_benchmarks()
