#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-only
# Relance tous les controles L10. Code de sortie non nul si un controle echoue. Duree : environ une heure.
cd "$(dirname "$0")" || exit 2
echo "" > sortie_codes.txt
lance() { nom=$1; shift; "$@" > "sortie_$nom.txt" 2>&1; echo "$nom $?" >> sortie_codes.txt; }
lance mutations python3 -u test_mutations.py
lance montage_mutations python3 -u test_montage_mutations.py
lance cinematique python3 -u cinematique.py
for m in tournage alesage fraisage; do lance controle_$m python3 -u controle.py $m; done
for m in fraisage tournage alesage; do lance montage_$m python3 -u montage_l10.py $m; done
lance controle_tournage_D63 env L10_MANDRIN=63 python3 -u controle.py tournage
lance controle_tournage_T1 env L10_PIECE=T1 python3 -u controle.py tournage
for m in alesage fraisage; do lance controle_${m}_T1 env L10_PIECE=T1 python3 -u controle.py $m; done
for m in alesage fraisage; do lance controle_${m}_D63 env L10_MANDRIN=63 python3 -u controle.py $m; done
lance raideur python3 -u raideur_l10.py
cat sortie_codes.txt
! grep -qv -e ' 0$' -e '^$' sortie_codes.txt
