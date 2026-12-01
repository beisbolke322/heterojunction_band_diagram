import json, sys
from pathlib import Path
from dataclasses import dataclass
from enums import Enum
import numpy as np


class AlignmentType(Enum): 
    TYPE_I = "Type I (Nested / Straddling)" 
    TYPE_II = "Type II (Staggered)" 
    TYPE_III = "Type III (Broken-Gap)"


@dataclass
class BulkMaterialState:
    name: str
    chi: float  # Electron affinity [eV]
    Eg: float   # Band gap [eV]
    Ec: float   # Conduction band minimum [eV]
    Ev: float   # Valence band edge vs vacuum [eV]
    # Ef: float   # Bulk Fermi level [eV]
    Ei: float   # Intrinsic Fermi level [eV]
    is_degenerate: bool  


# Constants
k_B = 8.617333262145e-5  # Boltzmann constant [eV/K]
k_B_J = 1.380649e-23  # Boltzmann constant [J/K]
q = 1.602176634e-19  # Elementary charge [C]
m0 = 9.10938356e-31  # Electron rest mass [kg]
epsilon_0 = 8.854187817e-12  # Vacuum permittivity [F/m]
c_light = 2.99792458e8  # Speed of light [m/s]
h_bar = 6.582119569e-16  # Reduced Planck's constant [eV*s]
h_bar_J = 1.054571817e-34  # Reduced Planck's constant [J*s]
h = 4.135667696e-15  # Planck's constant [eV*s]
h_J = 6.62607015e-34  # Planck's constant [J*s]


def load_material_data(material_name, json_path=Path("mat_database/materials.json")):
    with open(json_path, "r") as f:
        material_data = json.load(f)
    if material_name not in material_data:
        raise ValueError(f"Material '{material_name}' not found in the materials database.")
    return material_data[material_name]

def doping_type(doping_conc, material):
    if doping_conc > material['Nc_300K']:
        return 'n'
    elif doping_conc < material['Nv_300K']:
        return 'p'
    else:
        return 'intrinsic'

def is_degenerate(doping_conc, Nc, Nv):
    if doping_conc > 10*Nc or doping_conc > 10*Nv:
        return True
    else:
        return False

def calc_bulk_state(material_data, doping_type, doping_conc, T=300.0):
    chi = material_data['chi']
    Eg  = material_data['Eg_300K']
    Nc  = material_data['Nc_300K']
    Nv  = material_data['Nv_300K']

    Ec = chi
    Ev = Ec - Eg
    Ei = (Ev + Eg) / 2 + (k_B * T / 2) * np.log(Nv / Nc)    # [eV]
    
    # if is_degenerate(doping_conc, Nc, Nv) == True:
    #     Ef = Ec + k_B * T * (np.log(doping_conc / Nc) + 1/np.sqrt(8)*(doping_conc/Nc) + (3/16 - np.sqrt(3)/9)*(doping_conc/Nc)**2)  # [eV]
    # elif is_degenerate(doping_conc, Nc, Nv) == False:
    #     if doping_type == 'n':
    #         Ef = Ec - k_B * T * np.log(Nc / Nd)  # [eV]
    #     elif doping_type == 'p':
    #         Ef = Ev + k_B * T * np.log(Nv / Na)  # [eV]
    #     else:
    #         raise ValueError("Invalid doping type. Must be 'n' or 'p'.")
    
    return BulkMaterialState(
        name=material_data["name"],
        chi=chi,
        Eg=Eg,
        Ec=Ec,
        Ev=Ev,
        # Ef=Ef,
        Ei=Ei,
        is_degenerate=is_degenerate(doping_conc, Nc, Nv),
    )

def calculate_band_offsets(mat1_state, mat2_state, custom_delta_Ev=None):
    delta_Ec = mat2_state.Ec - mat1_state.Ec
    delta_Ev = mat2_state.Ev - mat1_state.Ev

    input_data = input("Do you want to provide a custom valence band offset (delta_Ev)? (y/n): ")
    if input_data == 'y':
        custom_delta_Ev = float(input("Enter the custom valence band offset (delta_Ev) in eV: "))
        delta_Ev = custom_delta_Ev
        new_delta_Ec = (mat2_state.Eg - mat1_state.Eg) - delta_Ev
        delta_Ec = new_delta_Ec
    elif input_data == 'n':
        pass

def classify_alignment_type(mat1_state, mat2_state):
    # Check if one bandgap sits entirely inside the other (Type I)
    if (mat1_state.Ec >= mat2_state.Ec and mat1_state.Ev <= mat2_state.Ev) or (mat2_state.Ec >= mat1_state.Ec and mat2_state.Ev <= mat1_state.Ev): 
        return AlignmentType.TYPE_I

    # Check if conduction band of one falls below valence band of the other (Type III) 
    elif mat1_state.Ec < mat2_state.Ev or mat2_state.Ec < mat1_state.Ev: 
        return AlignmentType.TYPE_III

    # Otherwise, staggered alignment (Type II) 
    else: 
        return AlignmentType.TYPE_II

def calculate_builtin_potential(mat1_state, mat2_state):
    Ef1 = mat1_state.Ef
    Ef2 = mat2_state.Ef

    # Calculate built-in potential (V_bi) using the formula:
    V_bi = (Ef1 - Ef2) / q  # [V]
    return V_bi

def main():
    if len(sys.argv) != 3:
        print("Usage: python band_alignment.py <material> <json_path>")
        exit(1)

    material_name = sys.argv[1]
    json_path = Path(sys.argv[2])

    material_data = load_material_data(material_name, json_path)
    
    # Calculate bulk state for the specified material
    doping_conc = 1e17
    T = 300
    doping = doping_type(doping_conc, material_data)
    bulk_state = calc_bulk_state(material_data, doping, doping_conc, T)

    print(f"Material: {material_name}")
    print(f"Doping: {doping}")
    print(f"Ei at 300K and {doping_conc} cm-3: {bulk_state.Ei}")

if __name__ == "__main__":
    main()
