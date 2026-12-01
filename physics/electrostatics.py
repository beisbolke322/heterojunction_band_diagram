from dataclasses import dataclass
import numpy as np

@dataclass
class LayerConfig:
    name: str
    thickness_nm: float
    material_key: str        # e.g., "AlGaAs", "GaAs"
    doping_type: str         # 'n' or 'p' or 'intrinsic'
    doping_conc_cm3: float   # e.g., 1e18
    alloy_x: float = 0.0     # Mole fraction if applicable

@dataclass
class ElectrostaticsResult:
    x_nm: np.ndarray          # Spatial grid [nm]
    V_volt: np.ndarray        # Electrostatic potential [V]
    E_field_Vcm: np.ndarray   # Electric field [V/cm]
    charge_density: np.ndarray# Charge density rho(x) [C/cm^3]
    Ec_eV: np.ndarray         # Conduction band profile vs x [eV]
    Ev_eV: np.ndarray         # Valence band profile vs x [eV]
    Efn_eV: np.ndarray        # Electron Quasi-Fermi level [eV]
    Efp_eV: np.ndarray        # Hole Quasi-Fermi level [eV]
    xn_nm: float              # Depletion width on n-side [nm]
    xp_nm: float              # Depletion width on p-side [nm]
    Wdep_nm: float            # Total depletion width [nm]


def load_material_data(json_path: str = "mat_database/materials.json") -> dict:
    with open(json_path, "r") as f:
        return json.load(f)

def build_spatial_mesh(layers, points_per_nm=5):
    x_nm = []
    for layer in layers:
        layer_points = int(layer.thickness_nm * points_per_nm)
        if layer_points < 2:
            layer_points = 2  # Ensure at least two points per layer
        x_layer = np.linspace(0, layer.thickness_nm, layer_points, endpoint=False)
        if len(x_nm) > 0:
            x_layer += x_nm[-1] + (layer.thickness_nm / layer_points)  # Avoid overlap
        x_nm.extend(x_layer)
    return np.array(x_nm)

def solve_depletion_approximation(layers, alignment_result, V_applied=0.0, T=300.0):
    V_D = alignment_result['V_built_in'] - V_applied  # Built-in potential minus applied voltage
    