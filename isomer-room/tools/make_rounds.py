"""Generate the eight original teaching models and verify formula, identity and valence."""
import json
from pathlib import Path
import numpy as np
from rdkit import Chem
from rdkit.Chem import AllChem, rdMolDescriptors

ROUNDS = [
    ("Alcohols", "Find the end-chain alcohol.", "Which molecule has its oxygen attached to an end carbon?", "The oxygen is on carbon 1 in propan-1-ol. In propan-2-ol it is attached to the middle carbon.", "C3H8O",
     ("Propan-1-ol", "CCCO"), ("Propan-2-ol", "CC(O)C")),
    ("Ethers", "Find the oxygen bridge.", "Which molecule has oxygen bonded to two carbons?", "Ethoxyethane has a C–O–C bridge. The oxygen in butan-1-ol bonds to one carbon and one hydrogen.", "C4H10O",
     ("Ethoxyethane", "CCOCC"), ("Butan-1-ol", "CCCCO")),
    ("Carbonyls", "Find the terminal carbonyl.", "Which molecule has its C=O at the end of the chain?", "Propanal has a terminal C=O and a hydrogen on the carbonyl carbon. Propanone has a carbon on each side of its C=O.", "C3H6O",
     ("Propanal", "CCC=O"), ("Propanone", "CC(=O)C")),
    ("Esters", "Find the ethyl ester.", "Trace the single-bonded oxygen. Which alkyl side has two carbons?", "Ethyl ethanoate has two carbons beyond its single-bonded oxygen on the alkyl side. Methyl propanoate has one.", "C4H8O2",
     ("Ethyl ethanoate", "CC(=O)OCC"), ("Methyl propanoate", "CCC(=O)OC")),
]

def build_model(name, smiles):
    structure = Chem.MolFromSmiles(smiles)
    molecule = Chem.AddHs(structure)
    settings = AllChem.ETKDGv3()
    settings.randomSeed = 147
    if AllChem.EmbedMolecule(molecule, settings) != 0:
        raise ValueError(f'Could not embed {name}')
    if AllChem.MMFFOptimizeMolecule(molecule, maxIters=1000) != 0:
        raise ValueError(f'Could not minimize {name}')
    xyz = molecule.GetConformer().GetPositions()
    heavy = [a.GetIdx() for a in molecule.GetAtoms() if a.GetSymbol() != 'H']
    xyz -= xyz[heavy].mean(axis=0)
    _, _, axes = np.linalg.svd(xyz[heavy], full_matrices=False)
    if np.linalg.det(axes) < 0:
        axes[-1] *= -1
    xyz = xyz @ axes.T
    return dict(name=name, smiles=smiles, atoms=[[a.GetSymbol(), *xyz[a.GetIdx()].round(4)] for a in molecule.GetAtoms()],
                bonds=[[b.GetBeginAtomIdx(), b.GetEndAtomIdx(), int(b.GetBondTypeAsDouble())] for b in molecule.GetBonds()])

def main():
    result = []
    for group, prompt, clue, reason, formula, first, second in ROUNDS:
        structures = [Chem.MolFromSmiles(pair[1]) for pair in (first, second)]
        assert all(rdMolDescriptors.CalcMolFormula(x) == formula for x in structures)
        assert Chem.MolToSmiles(structures[0]) != Chem.MolToSmiles(structures[1])
        result.append(dict(group=group, prompt=prompt, clue=clue, reason=reason, formula=formula,
                           models=[build_model(*first), build_model(*second)]))
    Path(__file__).resolve().parents[1].joinpath("rounds.json").write_text(json.dumps(result, indent=1) + "\n")

if __name__ == "__main__":
    main()
