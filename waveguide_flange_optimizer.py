"""
Millimeter-Wave Waveguide & Flange Boundary / PIM Optimizer (30 - 110 GHz)
Standalone Repository Module (MIT License)
Author: Abhishek Singh
ORCID: https://orcid.org/0009-0004-6913-096X
GitHub: https://github.com/Abhishek1033ubuntu
Collaborative AI Partner: Google Gemini AI
Copyright (c) 2026 Abhishek Singh. Licensed under the MIT License.
"""

from dataclasses import dataclass
import numpy as np

MU_0 = 4.0 * np.pi * 1e-7        # Vacuum permeability (H/m)
EPS_0 = 8.8541878128e-12         # Vacuum permittivity (F/m)
C_0 = 299792458.0                # Speed of light in vacuum (m/s)
ETA_0 = np.sqrt(MU_0 / EPS_0)    # Free-space wave impedance (~376.73 Ohms)


@dataclass
class CoatingLayer:
    """Physical and electromagnetic transport parameters for a waveguide wall layer."""
    name: str
    thickness_m: float           # Layer thickness (m); np.inf for bulk substrate
    conductivity_s_m: float      # Electrical conductivity (S/m)
    rel_permeability: float      # Relative magnetic permeability mu_r (1.0 = non-magnetic)
    mag_susceptibility: float    # Volume magnetic susceptibility chi_m
    oxide_barrier_ev: float      # Surface oxide/tarnish barrier height (eV); 0.0 = noble/clean


@dataclass
class WaveguideGeometry:
    """Standard rectangular waveguide dimensions (TE10 dominant mode)."""
    band_name: str
    a_m: float  # Broad wall width (m)
    b_m: float  # Narrow wall height (m)


@dataclass
class FlangeInterfaceSpec:
    """Mechanical and contact parameters for a bolted waveguide flange joint."""
    joint_name: str
    mating_gap_m: float              # Nominal/uncompressed micro-gap across seam (m)
    bolt_clamping_stress_mpa: float  # Mechanical fastener contact stress on mating land (MPa)
    contact_rq_m: float              # Mating-face RMS surface roughness (m)
    contact_hardness_mpa: float      # Effective contact layer yield/hardness (MPa)
    seam_land_width_m: float         # Radial contact land width around bore (m)


@dataclass
class ChokeFlangeSpec:
    """Quarter-wave choke parameters for seam current suppression near design_freq_hz."""
    enabled: bool
    design_freq_hz: float            # Target center frequency where choke stub is tuned (Hz)
    groove_depth_m: float            # Choke groove depth (~lambda/4 at design_freq_hz)
    fractional_bw: float = 0.25      # Effective choke suppression fractional bandwidth


@dataclass
class RaisedRimSpec:
    """Parameters for a raised inner-aperture contact land around the bore."""
    enabled: bool
    rim_width_m: float               # Radial width of raised contact land around bore (m)
    rim_height_m: float              # Axial protrusion height of raised rim above outer face (m)
    stress_concentration: float      # Effective local stress multiplier on inner rim (>= 1.0)


def skin_depth(freq_hz: np.ndarray, sigma: float, mu_r: float = 1.0) -> np.ndarray:
    """Compute electromagnetic skin depth delta = sqrt(2 / (omega * mu * sigma))."""
    omega = 2.0 * np.pi * freq_hz
    return np.sqrt(2.0 / (omega * MU_0 * mu_r * sigma))


def multilayer_surface_impedance(
    freq_hz: np.ndarray, layers_outer_to_inner: list[CoatingLayer]
) -> np.ndarray:
    """
    Compute effective surface impedance Z_s (Ohms/sq) looking into a stratified
    conductor stack using cascaded transmission-line impedance transformation.
    """
    omega = 2.0 * np.pi * freq_hz
    bulk = layers_outer_to_inner[-1]
    z_load = np.sqrt((1j * omega * MU_0 * bulk.rel_permeability) / bulk.conductivity_s_m)

    for layer in reversed(layers_outer_to_inner[:-1]):
        mu = MU_0 * layer.rel_permeability
        gamma = np.sqrt(1j * omega * mu * layer.conductivity_s_m)
        z_char = np.sqrt((1j * omega * mu) / layer.conductivity_s_m)
        tanh_gd = np.tanh(gamma * layer.thickness_m)
        z_load = z_char * (z_load + z_char * tanh_gd) / (z_char + z_load * tanh_gd)

    return z_load


def huray_roughness_factor(
    freq_hz: np.ndarray,
    rq_m: float,
    sigma_top: float,
    mu_r_top: float = 1.0,
    nodule_radius_m: float = 60e-9,
    matte_area_ratio: float = 0.35,
) -> np.ndarray:
    """Calculate Huray snowball surface-roughness loss multiplier K_SR >= 1.0."""
    delta = skin_depth(freq_hz, sigma_top, mu_r_top)
    n_spheres_per_unit = (rq_m / nodule_radius_m) ** 2 * 1.5
    sphere_term = (n_spheres_per_unit * 4.0 * np.pi * (nodule_radius_m ** 2)) / (
        1.0 + (delta / nodule_radius_m) + 0.5 * (delta / nodule_radius_m) ** 2
    )
    return 1.0 + 1.5 * matte_area_ratio * sphere_term


def te10_conductor_attenuation_db_m(
    freq_hz: np.ndarray,
    wg: WaveguideGeometry,
    r_s_eff: np.ndarray,
) -> np.ndarray:
    """Compute TE10 dominant-mode conductor attenuation alpha_c (dB/m)."""
    f_c = C_0 / (2.0 * wg.a_m)
    if np.any(freq_hz <= f_c):
        raise ValueError(f"Operating frequency must exceed TE10 cutoff {f_c / 1e9:.2f} GHz.")

    ratio = f_c / freq_hz
    numerator = r_s_eff * (1.0 + (2.0 * wg.b_m / wg.a_m) * (ratio ** 2))
    denominator = wg.b_m * ETA_0 * np.sqrt(1.0 - ratio ** 2)
    alpha_np_m = numerator / denominator
    return alpha_np_m * 8.685889638


def effective_seam_gap_m(flange: FlangeInterfaceSpec) -> float:
    """
    Compute effective residual seam gap (m) after mechanical bolt clamping stress
    compresses mating asperities relative to contact layer yield hardness.
    """
    stress_ratio = np.clip(
        flange.bolt_clamping_stress_mpa / max(flange.contact_hardness_mpa, 1.0), 0.0, 2.0
    )
    compression_factor = np.exp(-1.35 * stress_ratio)
    roughness_floor = 0.25 * flange.contact_rq_m * np.exp(-0.8 * stress_ratio)
    return max(1e-10, flange.mating_gap_m * compression_factor + roughness_floor)


def choke_seam_current_factor(
    freq_hz: np.ndarray, choke: ChokeFlangeSpec | None
) -> np.ndarray:
    """
    Return normalized seam-current factor in (0, 1] at the mating interface.
    1.0 indicates a plain/flat flange with full seam current; smaller values
    indicate quarter-wave choke virtual-short isolation near design_freq_hz.
    """
    freqs = np.asarray(freq_hz, dtype=float)
    if choke is None or not choke.enabled:
        return np.ones_like(freqs)

    elec_phase = (np.pi / 2.0) * (freqs / choke.design_freq_hz)
    detuning = np.abs(np.cos(elec_phase))
    bw_scale = max(choke.fractional_bw, 0.02)
    return np.clip(0.04 + 0.96 * (detuning / bw_scale) ** 1.5, 0.04, 1.0)


def flange_joint_loss_db(
    freq_hz: np.ndarray,
    wg: WaveguideGeometry,
    flange: FlangeInterfaceSpec,
    r_s_eff: np.ndarray,
    choke: ChokeFlangeSpec | None = None,
) -> np.ndarray:
    """Estimate single-flange insertion loss (dB) across the mating seam."""
    lam_0 = C_0 / freq_hz
    f_c = C_0 / (2.0 * wg.a_m)
    lam_g = lam_0 / np.sqrt(np.maximum(1e-6, 1.0 - (f_c / freq_hz) ** 2))

    g_eff = effective_seam_gap_m(flange)
    i_factor = choke_seam_current_factor(freq_hz, choke)

    ohmic_term = (4.0 * r_s_eff * flange.seam_land_width_m * (i_factor ** 1.4)) / (ETA_0 * wg.b_m)
    gap_term = (
        0.85
        * ((2.0 * np.pi * g_eff / lam_g) ** 1.4)
        * (flange.seam_land_width_m / wg.a_m)
        * (i_factor ** 1.2)
    )
    return (ohmic_term + gap_term) * 8.685889638


def estimate_flange_im3_dbc(
    freq_hz: np.ndarray,
    surface_layer: CoatingLayer,
    underlayer: CoatingLayer,
    flange: FlangeInterfaceSpec,
    choke: ChokeFlangeSpec | None = None,
    carrier_power_dbm: float = 43.0,
) -> np.ndarray:
    """Estimate flange-interface third-order Passive Intermodulation (IM3 in dBc)."""
    delta = skin_depth(freq_hz, surface_layer.conductivity_s_m, surface_layer.rel_permeability)
    g_eff = effective_seam_gap_m(flange)
    i_factor = choke_seam_current_factor(freq_hz, choke)
    penetration_weight = np.exp(-2.0 * surface_layer.thickness_m / delta)

    stress_relief = 1.0 / (1.0 + 0.08 * max(flange.bolt_clamping_stress_mpa, 0.0))
    mom_term = 1.5e-4 * (surface_layer.oxide_barrier_ev ** 2.2) * stress_relief
    seam_term = 1.0 + 0.6 * (((flange.contact_rq_m + g_eff) / delta) ** 1.2) * i_factor

    surf_mag = (
        max(0.0, surface_layer.mag_susceptibility) * 2.0
        + max(0.0, surface_layer.rel_permeability - 1.0) * 5e-3
    )
    under_mag = (
        max(0.0, underlayer.mag_susceptibility) * penetration_weight * 2.0
        + max(0.0, underlayer.rel_permeability - 1.0) * penetration_weight * 5e-3
    )
    mag_term = surf_mag + under_mag

    nonlinearity = np.maximum(1e-11, (1e-11 + mom_term + mag_term) * seam_term * (i_factor ** 1.6))
    im3_dbc = -125.0 + 2.0 * (carrier_power_dbm - 43.0) + 10.0 * np.log10(nonlinearity)
    return np.clip(im3_dbc, -175.0, -70.0)


def raised_rim_stress_mpa(
    flange: FlangeInterfaceSpec, rim: RaisedRimSpec | None
) -> float:
    """Compute effective mechanical compressive stress (MPa) on the inner aperture rim."""
    base_stress = max(flange.bolt_clamping_stress_mpa, 0.0)
    if rim is None or not rim.enabled:
        return base_stress
    width_ratio = max(1.0, flange.seam_land_width_m / max(rim.rim_width_m, 1e-6))
    effective_mult = min(rim.stress_concentration, 1.0 + 0.5 * (width_ratio - 1.0))
    return base_stress * effective_mult


def evaluate_raised_rim_joint(
    freq_hz: np.ndarray,
    wg: WaveguideGeometry,
    stack: list[CoatingLayer],
    flange: FlangeInterfaceSpec,
    rim: RaisedRimSpec | None,
    choke: ChokeFlangeSpec | None = None,
    carrier_power_dbm: float = 43.0,
) -> tuple[float, np.ndarray, np.ndarray]:
    """
    Evaluate effective seam gap (um), flange joint loss (dB), and IM3 (dBc)
    with a raised inner-aperture contact land applied to the flange interface.
    """
    rim_stress = raised_rim_stress_mpa(flange, rim)
    active_land = (
        min(flange.seam_land_width_m, rim.rim_width_m)
        if (rim is not None and rim.enabled)
        else flange.seam_land_width_m
    )
    extra_gap = (0.15 * rim.rim_height_m) if (rim is not None and rim.enabled) else 0.0

    effective_flange = FlangeInterfaceSpec(
        joint_name=flange.joint_name,
        mating_gap_m=flange.mating_gap_m + extra_gap,
        bolt_clamping_stress_mpa=rim_stress,
        contact_rq_m=flange.contact_rq_m,
        contact_hardness_mpa=flange.contact_hardness_mpa,
        seam_land_width_m=active_land,
    )

    z_s = multilayer_surface_impedance(freq_hz, stack)
    k_sr = huray_roughness_factor(
        freq_hz,
        effective_flange.contact_rq_m,
        stack[0].conductivity_s_m,
        stack[0].rel_permeability,
    )
    r_s_eff = np.real(z_s) * k_sr
    g_eff_um = effective_seam_gap_m(effective_flange) * 1e6
    joint_loss_db = flange_joint_loss_db(freq_hz, wg, effective_flange, r_s_eff, choke)
    im3_dbc = estimate_flange_im3_dbc(
        freq_hz, stack[0], stack[1], effective_flange, choke, carrier_power_dbm=carrier_power_dbm
    )
    return g_eff_um, joint_loss_db, im3_dbc


def s11_lateral_misalignment(
    freq_hz: np.ndarray,
    wg: WaveguideGeometry,
    offset_m: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Compute worst-case E-plane lateral flange misalignment reflection |S11|,
    return loss S11 (dB), and mismatch insertion loss (dB) for TE10 propagation.
    """
    freqs = np.asarray(freq_hz, dtype=float)
    lam_0 = C_0 / freqs
    f_c = C_0 / (2.0 * wg.a_m)
    if np.any(freqs <= f_c):
        raise ValueError(f"Operating frequency must exceed TE10 cutoff {f_c / 1e9:.2f} GHz.")

    lam_g = lam_0 / np.sqrt(1.0 - (f_c / freqs) ** 2)
    norm_step = max(0.0, offset_m) / wg.b_m
    geom_factor = np.sqrt(1.0 + (2.0 * wg.b_m / lam_g) ** 2)

    s11_mag = np.clip(0.85 * norm_step * geom_factor, 1e-9, 0.99)
    s11_db = 20.0 * np.log10(s11_mag)
    mismatch_loss_db = -10.0 * np.log10(1.0 - s11_mag ** 2)
    return s11_mag, s11_db, mismatch_loss_db


def s11_corner_plating_buildup(
    freq_hz: np.ndarray,
    wg: WaveguideGeometry,
    buildup_m: float,
    lip_length_m: float = 0.8e-3,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Compute reflection |S11|, S11 (dB), and mismatch loss (dB) caused by excess
    inner-corner coating thickness narrowing the local bore to
    (a - 2*buildup_m) x (b - 2*buildup_m) across an axial rim of lip_length_m.
    """
    freqs = np.asarray(freq_hz, dtype=float)
    dt = max(0.0, buildup_m)
    a_eff = wg.a_m - 2.0 * dt
    b_eff = wg.b_m - 2.0 * dt
    if a_eff <= 0.0 or b_eff <= 0.0:
        raise ValueError("Plating buildup exceeds waveguide aperture dimensions.")

    f_c0 = C_0 / (2.0 * wg.a_m)
    f_c1 = C_0 / (2.0 * a_eff)
    if np.any(freqs <= max(f_c0, f_c1)):
        raise ValueError("Operating frequency must exceed narrowed aperture cutoff.")

    beta_0 = (2.0 * np.pi * freqs / C_0) * np.sqrt(1.0 - (f_c0 / freqs) ** 2)
    beta_1 = (2.0 * np.pi * freqs / C_0) * np.sqrt(1.0 - (f_c1 / freqs) ** 2)

    z0 = 2.0 * (wg.b_m / wg.a_m) * ETA_0 / np.sqrt(1.0 - (f_c0 / freqs) ** 2)
    z1 = 2.0 * (b_eff / a_eff) * ETA_0 / np.sqrt(1.0 - (f_c1 / freqs) ** 2)
    gamma = (z1 - z0) / (z1 + z0)

    s11_step = np.abs(2.0 * gamma * np.sin(beta_1 * lip_length_m))
    s11_edge = 0.45 * ((dt / wg.b_m) ** 1.3) * (beta_0 * wg.b_m)
    s11_mag = np.clip(np.sqrt(s11_step ** 2 + s11_edge ** 2), 1e-9, 0.99)
    s11_db = 20.0 * np.log10(s11_mag)
    mismatch_loss_db = -10.0 * np.log10(1.0 - s11_mag ** 2)
    return s11_mag, s11_db, mismatch_loss_db
