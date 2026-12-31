"""SPDX-License-Identifier: GPL-3.0-only
Ordre de grandeur paramétrique; PAS une analyse EF ou une propriété matériau mesurée.
Deux montants Z idéalisés, en parallèle, et poupée fixe en série. Un effort transversal,
un moment dû au bras de levier et la rotation de la section sont couplés analytiquement.
"""
import csv, pathlib
def inertia_rect(width,depth,axis):
    return depth*width**3/12 if axis=="X" else width*depth**3/12
def compliance(L,e,E,I,n=1):
    return (L**3/3+e*L**2+e**2*L)/(n*E*I) # mm/N
def run():
    rows=[]
    for z in [-100,0,100]:
        # Z0=180; traverse basse à z=70; L équivalent entre appui et tablier.
        L=180+z-70
        for direction in ["X","Y"]:
            Iz=inertia_rect(66,32,direction)
            If=inertia_rect(130,124,direction)
            for E in [1000,3000,10000,70000,200000]: # MPa, paramètres de sensibilité purement hypothétiques
                c_fixed=compliance(275,40,E,If)
                c_z=compliance(L,135,E,Iz,2)
                for F in [5,10,20]:
                    rows.append(dict(z=z,direction=direction,E_effective_MPa=E,force_N=F,
                       deflection_fixed_um=round(1000*F*c_fixed,4),deflection_Z_um=round(1000*F*c_z,4),
                       relative_two_idealisations_um=round(1000*F*(c_fixed+c_z),4),
                       stiffness_N_mm=round(1/(c_fixed+c_z),3),
                       full_machine="BLOCKED"))
    return rows
if __name__=="__main__":
    rows=run()
    assert len(rows)==90
    assert compliance(200,20,1000,1000)>compliance(100,20,1000,1000)
    assert compliance(100,20,1000,1000)==2*compliance(100,20,2000,1000)
    with open(pathlib.Path(__file__).with_name("structure.csv"),"w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    for r in rows:
        if r["z"]==100 and r["force_N"]==5 and r["direction"]=="Y":print(r)
