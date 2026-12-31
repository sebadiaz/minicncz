# SPDX-License-Identifier: GPL-3.0-only
"""Poutres 3D d'Euler-Bernoulli et ressorts (N, mm). 6 ddl par noeud."""
import numpy as np


class Treillis:
    def __init__(self):
        self.n, self.X, self.el, self.res = {}, [], [], []

    def noeud(self, nom, x):
        self.n[nom] = len(self.X)
        self.X.append(np.array(x, float))

    def poutre(self, a, b, A, Iy, Iz, J, E, nu=.3, y=(0, 1, 0)):
        self.el.append((self.n[a], self.n[b], A, Iy, Iz, J, E, E/2/(1+nu), np.array(y, float)))

    def ressort(self, a, b, k):
        """k : 6 raideurs (axes globaux) entre les noeuds a et b confondus ; b=None : vers le sol."""
        self.res.append((self.n[a], None if b is None else self.n[b], np.array(k, float)))

    def K(self):
        K = np.zeros((6*len(self.X),)*2)
        for i, j, A, Iy, Iz, J, E, G, yref in self.el:
            d = self.X[j]-self.X[i]
            L = np.linalg.norm(d)
            ex = d/L
            ey = yref-ex*(yref@ex)
            ey /= np.linalg.norm(ey)
            R = np.array([ex, ey, np.cross(ex, ey)])
            k = np.zeros((12, 12))

            def bloc(ix, M):
                k[np.ix_(ix, ix)] += M
            bloc([0, 6], E*A/L*np.array([[1, -1], [-1, 1]]))
            bloc([3, 9], G*J/L*np.array([[1, -1], [-1, 1]]))
            for ix, I, s in (([1, 5, 7, 11], Iz, 1), ([2, 4, 8, 10], Iy, -1)):
                bloc(ix, E*I/L**3*np.array([[12, 6*L*s, -12, 6*L*s], [6*L*s, 4*L*L, -6*L*s, 2*L*L], [-12, -6*L*s, 12, -6*L*s], [6*L*s, 2*L*L, -6*L*s, 4*L*L]]))
            T = np.kron(np.eye(4), R)
            ix = np.r_[6*i:6*i+6, 6*j:6*j+6]
            K[np.ix_(ix, ix)] += T.T@k@T
        for i, j, kr in self.res:
            a = np.arange(6*i, 6*i+6)
            K[a, a] += kr
            if j is not None:
                b = np.arange(6*j, 6*j+6)
                K[b, b] += kr
                K[a, b] -= kr
                K[b, a] -= kr
        return K


def rectangle(b, h):
    """Section b suivant y local, h suivant z local : A, Iy, Iz, J."""
    a, c = max(b, h), min(b, h)
    J = a*c**3*(1/3-.21*c/a*(1-c**4/(12*a**4)))
    return b*h, b*h**3/12, h*b**3/12, J


def caisson(b, h, e):
    """Tube rectangulaire ferme b x h, paroi e (torsion : formule de Bredt)."""
    bi, hi = b-2*e, h-2*e
    Am = (b-e)*(h-e)
    return b*h-bi*hi, (b*h**3-bi*hi**3)/12, (h*b**3-hi*bi**3)/12, 4*Am**2*e/(2*((b-e)+(h-e)))


def rond(d):
    return np.pi*d**2/4, np.pi*d**4/64, np.pi*d**4/64, np.pi*d**4/32
