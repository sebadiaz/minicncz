# SPDX-License-Identifier: GPL-3.0-only
"""Empreinte de ce qui est réellement maillé (solides des deux chaînes de la r6) : lie les résultats à la géométrie."""
import hashlib
import json
import machine as M

R6 = M.ICI.parent


def empreintes():
    h = lambda o: hashlib.sha256(json.dumps(o, sort_keys=True).encode()).hexdigest()[:12]
    return dict(outil=h(M.outil(R6, 0, 0, 20)),
                piece=h([M.piece(R6, A, 0, brut=c) for c in (50, 100, 200) for A in (0, 90)]))


if __name__ == "__main__":
    print(json.dumps(empreintes()))
