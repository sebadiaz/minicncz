# Revue contradictoire de l'étude L1

Date : 2026-12-28. Agent `revue-independante`, sur la première version du [rapport](README.md). Ce n'est pas une revue par une personne qualifiée.

**Verdict sur la première version : FAIL** (affirmations non soutenues). Calculs reproduits sous leurs hypothèses ; aucune source vérifiée en ligne.

| Constat | Traitement |
|---|---|
| Singularité vers 53° non signalée | Ajoutée ; `cinematique/robustesse.py` |
| Courses surestimées avec C, Y et actionneurs omis, conclusion sur l'impression | Tableau refait, conclusion retirée |
| Raideurs dépendantes de k_t, rotules et h non testés | Balayage ajouté, limites écrites |
| PASS sur un jugement ; tableau d'accès inégal ; rotules mal définies | Corrigé |
| Ligne « candidates FDM » non traçable | Supprimée |
| Sûreté compensable dans le score ; D sans REQ-02 | Sûreté retirée, E3 rappelé |

**La version corrigée n'a pas été relue par le reviewer.**

Restent ouverts : marge exigée à la singularité ; balayage complet a, Rb, L, h, k_t(L) ; compliance réelle de C à 15° + 15° ; rangs sur plusieurs postures avec des repères cohérents entre les deux modules.
