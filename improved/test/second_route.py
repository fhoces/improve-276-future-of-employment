"""A second computation that shares no code with code/: pandas for the tables, its own Expectation Propagation in numpy,
its own search for the hyperparameters of the main specification, employment from the matrix file (Matrix.txt).

usage: second_route.py <db_17_0.zip> <bls 2010-20.zip> <appendix_a.csv> <out folder of code/>"""
import sys, io, zipfile
import numpy as np, pandas as pd
from scipy.optimize import minimize

onet, bls, app, out = sys.argv[1:5]
A = pd.read_csv(app, dtype=str).set_index("soc")
zo, zb = zipfile.ZipFile(onet), zipfile.ZipFile(bls)
rd = lambda n: pd.read_csv(io.BytesIO(zo.read([m for m in zo.namelist() if m.endswith("/" + n)][0])), sep="\t", encoding="cp1252", quoting=3, dtype=str)
long = pd.concat([rd(n) for n in ("Abilities.txt", "Knowledge.txt", "Skills.txt", "Work Activities.txt", "Work Context.txt")])
long["v"] = long["Data Value"].astype(float)
el = {"1.A.2.a.3": 1, "1.A.2.a.2": 2, "4.C.2.b.1.e": 3, "1.A.1.b.2": 4, "2.C.7.c": 5, "2.B.1.a": 6, "2.B.1.d": 7, "2.B.1.c": 8, "4.A.4.a.5": 9}
long = long[long["Element ID"].isin(el) & long["Scale ID"].isin(["LV", "CX"])].copy()
long["x"] = np.where(long["Scale ID"] == "LV", long.v / 7, (long.v - 1) / 4) * 100
long.loc[(long["Scale ID"] == "LV") & (long["Not Relevant"] == "Y"), "x"] = 0
wide = long.pivot(index="O*NET-SOC Code", columns="Element ID", values="x")[list(el)].dropna()
cw = pd.read_excel(io.BytesIO(zb.read([m for m in zb.namelist() if m.endswith("nem_onet_to_soc_crosswalk.xls")][0])), header=None, skiprows=5, dtype=str)
cw = cw.set_index(cw[0].str.strip())[2].str.strip()
key = pd.Series([cw[c] if c in cw.index else c[:7] for c in wide.index], index=wide.index)
X = wide.groupby(key).mean().loc[A.index].to_numpy()
y = A.label.map({"1": 1, "0": -1}); lab = y.notna().to_numpy(); t = y[lab].to_numpy(float)

gh, gw = np.polynomial.hermite.hermgauss(61); gw = gw / np.sqrt(np.pi)
def moments(y, m, v):
    f = m + np.sqrt(2 * v) * gh; l = 1 / (1 + np.exp(-y * f)) * gw
    Z = l.sum(); mu = (l * f).sum() / Z
    return Z, mu, (l * (f - mu) ** 2).sum() / Z
def kern(a, b, ell, sf2):
    d = ((a[:, None, :] / ell - b[None, :, :] / ell) ** 2).sum(-1); return sf2 * np.exp(-d / 2)
def ep(K, y, tol=1e-8):
    n = len(y); tau = np.zeros(n); nu = np.zeros(n); S = K.copy(); m = np.zeros(n); old = np.inf
    for sweep in range(200):
        for i in range(n):
            tn, nn = 1 / S[i, i] - tau[i], m[i] / S[i, i] - nu[i]
            Z, mu, v = moments(y[i], nn / tn, 1 / tn)
            tau_new = max(1 / v - tn, 0); d = tau_new - tau[i]; tau[i] = tau_new; nu[i] = mu / v - nn
            s = S[:, i].copy(); S -= d / (1 + d * s[i]) * np.outer(s, s); m = S @ nu
        B = np.eye(n) + np.sqrt(tau)[:, None] * K * np.sqrt(tau)[None, :]
        L = np.linalg.cholesky(B); V = np.linalg.solve(L, np.sqrt(tau)[:, None] * K); S = K - V.T @ V; m = S @ nu
        tn, nn = 1 / np.diag(S) - tau, m / np.diag(S) - nu
        lz = np.array([np.log(moments(y[i], nn[i] / tn[i], 1 / tn[i])[0]) for i in range(n)])
        mc = nn / tn; vc = 1 / tn
        # sum log Z_i + log N terms of the sites (Rasmussen and Williams, 2006, eq. 3.65)
        lml = lz.sum() - np.log(np.diag(L)).sum() + .5 * np.log(1 + tau * vc).sum() + .5 * nu @ S @ nu \
            - .5 * (nu ** 2 / (tau + tn)).sum() + .5 * (mc * tn * (tau * mc - 2 * nu) / (tau + tn)).sum()
        if abs(lml - old) < tol: break
        old = lml
    return -lml, tau, nu
def predict(ell, sf2, Z):
    K = kern(X[lab], X[lab], ell, sf2); nl, tau, nu = ep(K, t); s = np.sqrt(tau)
    L = np.linalg.cholesky(np.eye(len(t)) + s[:, None] * K * s[None, :]); ks = kern(Z, X[lab], ell, sf2)
    a = nu - s * np.linalg.solve(L.T, np.linalg.solve(L, s * (K @ nu))); V = np.linalg.solve(L, s[:, None] * ks.T)
    mean, var = ks @ a, sf2 - (V ** 2).sum(0)
    f = mean[:, None] + np.sqrt(2 * var)[:, None] * gh[None, :]
    return nl, (gw / (1 + np.exp(-f))).sum(1)

M = pd.read_csv(io.BytesIO(zb.read([m for m in zb.namelist() if m.endswith("Matrix.txt")][0])), sep="\t", header=None, dtype=str)
M = M[M[3].str.strip() == "TE1000"]; M = M.set_index(M[2].str.strip())[4].str.replace(",", "").astype(float)
emp = np.array([M["45-3000"] - M["45-3011"] if c == "45-3021" else M[c] for c in A.index], float)
print(f"employment of the 702 occupations, from Matrix.txt: {emp.sum()/1000:.4f} million")
def report(name, p, ref=None):
    print(f"{name}: high {100*emp[p>.7].sum()/emp.sum():.2f} medium {100*emp[(p>=.3)&(p<=.7)].sum()/emp.sum():.2f} low {100*emp[p<.3].sum()/emp.sum():.2f}"
          + ("" if ref is None else f" | largest difference from code/: {np.abs(p-ref).max():.5f}"))
report("printed probabilities", A.probability.astype(float).to_numpy())
get = lambda n: pd.read_csv(f"{out}/probabilities_{n}.csv").set_index("soc").probability.loc[A.index].to_numpy()
r = min((minimize(lambda h: ep(kern(X[lab], X[lab], np.exp(h[0]), np.exp(2 * h[1])), t)[0], s, method="Nelder-Mead", options=dict(xatol=1e-4, fatol=1e-6)) for s in ([3., 0.], [5., 1.5])), key=lambda r: r.fun)
print("main, own search: negative log marginal likelihood %.4f, log hyperparameters %.4f %.4f" % (r.fun, *r.x))
report("main", predict(np.exp(r.x[0]), np.exp(2 * r.x[1]), X)[1], get("main"))
h = np.loadtxt(f"{out}/hyperparameters_ard.txt"); nl, p = predict(np.exp(h[:9]), np.exp(2 * h[9]), X)
print(f"one length scale per variable, at the hyperparameters of code/: negative log marginal likelihood {nl:.4f}")
report("one length scale per variable", p, get("ard"))
