"""
Caja para cables de controladora 48/72V 45A + tapa con cuna para tubo.
Generador 2.5D exacto (sin dependencias CAD): celdas en rejilla XY con
z_bot / z_top por celda -> malla estanca -> STL binario.

Ejes (caja): X = ancho (84), Y = largo (a lo largo del tubo), Z = alto.
Z=0 es la cara exterior (la que NO toca el tubo). La tapa va arriba (lado tubo).
"""
import numpy as np, struct, math, sys

# ---------------- PARÁMETROS ----------------
W = 84.0          # ancho controladora (mm)
H_TOTAL = 44.0    # alto controladora (mm) = caja + espesor mínimo de tapa
L = 112.0         # 3/4 de iPhone 17 (149.6 mm)
WALL = 2.8        # pared lateral
FLOOR = 2.8       # suelo
LID_MIN = 2.4     # espesor de la tapa en el fondo del ondulado
H_BOX = H_TOTAL - LID_MIN   # 41.6

# ventanas para cables (abiertas por arriba, la tapa las cierra)
NOTCH_CTRL_HALF = 34.0  # lado controladora: 68 mm de ancho
NOTCH_CTRL_Z = 6.0      # fondo de la ventana (desde la base)
NOTCH_FAR_HALF = 26.0   # lado salida: 52 mm
NOTCH_FAR_Z = 18.0

# canales para velcro/brida en los laterales
STRAP_BANDS = [(15.0, 41.0), (71.0, 97.0)]
STRAP_DEPTH = 0.8

# ranuras para bridas en el suelo (sirven también de drenaje)
SLOT_X = 7.0; SLOT_W = 2.5; SLOT_LEN = 5.0
SLOT_Y = [35.0, 77.0]

# tapa
CLEAR = 0.3       # holgura por lado del tapón
PLUG_D = 4.0      # profundidad del tapón que entra en la caja
RIB_PROUD = 0.4   # costillas de presión (crush ribs)
RIB_BANDS = [(24.0, 26.0), (55.0, 57.0), (86.0, 88.0)]
R_TUBE = 30.0     # radio del ondulado (vale para tubos hasta ~60 mm)
GROOVE_DEPTH = 10.0
R_FILLET = 3.0
R_OUTER = 2.0

# ---------------- MALLADOR 2.5D ----------------
class Mesher:
    def __init__(self, xs, ys, solid, zb, top):
        self.xs, self.ys = xs, ys
        self.solid, self.zb, self.top = solid, zb, top
        self.vid = {}; self.V = []; self.T = []
        nx, ny = len(xs), len(ys)
        # niveles críticos por nodo
        self.lev = {}
        for i in range(nx - 1):
            for j in range(ny - 1):
                if not solid[i, j]:
                    continue
                for a in (i, i + 1):
                    for b in (j, j + 1):
                        s = self.lev.setdefault((a, b), set())
                        s.add(self.k(zb[i, j])); s.add(self.k(top(i, j, a, b)))

    @staticmethod
    def k(z):
        return round(float(z), 6)

    def v(self, a, b, z):
        key = (a, b, self.k(z))
        if key not in self.vid:
            self.vid[key] = len(self.V)
            self.V.append((self.xs[a], self.ys[b], key[2]))
        return self.vid[key]

    def tri(self, p, q, r, normal):
        P, Q, R = (np.array(self.V[t]) for t in (p, q, r))
        n = np.cross(Q - P, R - P)
        if np.linalg.norm(n) < 1e-12:
            return
        if np.dot(n, normal) < 0:
            q, r = r, q
        self.T.append((p, q, r))

    def column(self, node, lo, hi):
        lo, hi = self.k(lo), self.k(hi)
        return sorted(z for z in self.lev.get(node, ()) if lo - 1e-9 <= z <= hi + 1e-9)

    def zipper(self, n1, n2, lo1, hi1, lo2, hi2, normal):
        L_ = [self.v(*n1, z) for z in self.column(n1, lo1, hi1)]
        R_ = [self.v(*n2, z) for z in self.column(n2, lo2, hi2)]
        zl = [self.V[t][2] for t in L_]; zr = [self.V[t][2] for t in R_]
        i = k = 0
        while i < len(L_) - 1 or k < len(R_) - 1:
            if i == len(L_) - 1 or (k < len(R_) - 1 and zr[k + 1] < zl[i + 1]):
                self.tri(L_[i], R_[k], R_[k + 1], normal); k += 1
            else:
                self.tri(L_[i], R_[k], L_[i + 1], normal); i += 1

    def cellinfo(self, i, j):
        nx, ny = len(self.xs), len(self.ys)
        if 0 <= i < nx - 1 and 0 <= j < ny - 1 and self.solid[i, j]:
            return True
        return False

    def side(self, A, B, n1, n2, normal):
        """A en el lado negativo, B en el positivo; normal apunta de A a B."""
        sa, sb = self.cellinfo(*A), self.cellinfo(*B)
        if not sa and not sb:
            return
        nrm = np.array(normal, float)
        def iv(C, n):
            return self.zb[C], self.top(C[0], C[1], n[0], n[1])
        if sa and not sb:
            (b1, t1), (b2, t2) = iv(A, n1), iv(A, n2)
            self.zipper(n1, n2, b1, t1, b2, t2, nrm); return
        if sb and not sa:
            (b1, t1), (b2, t2) = iv(B, n1), iv(B, n2)
            self.zipper(n1, n2, b1, t1, b2, t2, -nrm); return
        # ambos sólidos: escalones abajo y arriba
        ba, bb = self.zb[A], self.zb[B]
        if abs(ba - bb) > 1e-9:
            lo, hi = min(ba, bb), max(ba, bb)
            self.zipper(n1, n2, lo, hi, lo, hi, nrm if ba < bb else -nrm)
        ta1, ta2 = self.top(*A, *n1), self.top(*A, *n2)
        tb1, tb2 = self.top(*B, *n1), self.top(*B, *n2)
        if abs(ta1 - tb1) > 1e-9 or abs(ta2 - tb2) > 1e-9:
            sign = 1 if (ta1 + ta2) > (tb1 + tb2) else -1
            self.zipper(n1, n2, min(ta1, tb1), max(ta1, tb1),
                        min(ta2, tb2), max(ta2, tb2), nrm * sign)

    def build(self):
        nx, ny = len(self.xs), len(self.ys)
        up, dn = np.array([0, 0, 1.]), np.array([0, 0, -1.])
        for i in range(nx - 1):
            for j in range(ny - 1):
                if not self.solid[i, j]:
                    continue
                z = self.zb[i, j]
                a, b, c, d = self.v(i, j, z), self.v(i + 1, j, z), self.v(i + 1, j + 1, z), self.v(i, j + 1, z)
                self.tri(a, b, c, dn); self.tri(a, c, d, dn)
                t = lambda p, q: self.top(i, j, p, q)
                a, b, c, d = (self.v(i, j, t(i, j)), self.v(i + 1, j, t(i + 1, j)),
                              self.v(i + 1, j + 1, t(i + 1, j + 1)), self.v(i, j + 1, t(i, j + 1)))
                self.tri(a, b, c, up); self.tri(a, c, d, up)
        # caras verticales normales a Y (aristas a lo largo de X)
        for i in range(nx - 1):
            for j in range(ny):
                self.side((i, j - 1), (i, j), (i, j), (i + 1, j), (0, 1, 0))
        # caras verticales normales a X
        for i in range(nx):
            for j in range(ny - 1):
                self.side((i - 1, j), (i, j), (i, j), (i, j + 1), (1, 0, 0))
        return np.array(self.V), np.array(self.T)


def check(V, T, name):
    from collections import Counter
    e = Counter()
    for a, b, c in T:
        for p, q in ((a, b), (b, c), (c, a)):
            e[(p, q)] += 1
    bad = 0
    for (p, q), n in e.items():
        if n != 1 or e.get((q, p), 0) != 1:
            bad += 1
    P = V[T]
    vol = np.sum(np.einsum('ij,ij->i', P[:, 0], np.cross(P[:, 1], P[:, 2]))) / 6
    chi = len(V) - len(e) // 2 + len(T)
    mn, mx = V.min(0), V.max(0)
    print(f"{name}: {len(T)} triángulos, aristas malas={bad}, volumen={vol/1000:.1f} cm3, "
          f"Euler={chi}, bbox={np.round(mx-mn,2)}")
    return bad == 0 and vol > 0


def write_stl(path, V, T, header):
    P = V[T].astype(np.float32)
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    with open(path, 'wb') as f:
        f.write(header.encode()[:80].ljust(80, b' '))
        f.write(struct.pack('<I', len(T)))
        for k in range(len(T)):
            f.write(struct.pack('<12fH', *n[k], *P[k].ravel(), 0))


def grid(vals):
    v = sorted(set(round(x, 6) for x in vals))
    out = [v[0]]
    for x in v[1:]:
        if x - out[-1] > 1e-4:
            out.append(x)
    return np.array(out)


def inside(c, lo, hi):
    return lo - 1e-9 <= c <= hi + 1e-9

# ---------------- CAJA ----------------
def make_box():
    hx = W / 2; ix = hx - WALL
    xs = [-hx, -hx + STRAP_DEPTH, -ix, -NOTCH_CTRL_HALF, -NOTCH_FAR_HALF,
          -SLOT_X - SLOT_W / 2, -SLOT_X + SLOT_W / 2, SLOT_X - SLOT_W / 2, SLOT_X + SLOT_W / 2,
          NOTCH_FAR_HALF, NOTCH_CTRL_HALF, ix, hx - STRAP_DEPTH, hx]
    ys = [0, WALL, L - WALL, L]
    for a, b in STRAP_BANDS: ys += [a, b]
    for y in SLOT_Y: ys += [y - SLOT_LEN / 2, y + SLOT_LEN / 2]
    xs, ys = grid(xs), grid(ys)
    nx, ny = len(xs), len(ys)
    solid = np.zeros((nx - 1, ny - 1), bool)
    zb = np.zeros((nx - 1, ny - 1)); zt = np.zeros((nx - 1, ny - 1))
    for i in range(nx - 1):
        cx = (xs[i] + xs[i + 1]) / 2
        for j in range(ny - 1):
            cy = (ys[j] + ys[j + 1]) / 2
            side_wall = abs(cx) > ix
            end0 = cy < WALL; end1 = cy > L - WALL
            solid[i, j] = True
            if side_wall or end0 or end1:
                z = H_BOX
                if end0 and abs(cx) < NOTCH_CTRL_HALF: z = NOTCH_CTRL_Z
                if end1 and abs(cx) < NOTCH_FAR_HALF: z = NOTCH_FAR_Z
                zt[i, j] = z
                if abs(cx) > hx - STRAP_DEPTH and any(inside(cy, a, b) for a, b in STRAP_BANDS):
                    solid[i, j] = False
            else:
                zt[i, j] = FLOOR
                for y in SLOT_Y:
                    if abs(cy - y) < SLOT_LEN / 2 and abs(abs(cx) - SLOT_X) < SLOT_W / 2:
                        solid[i, j] = False
    m = Mesher(xs, ys, solid, zb, lambda i, j, a, b: zt[i, j])
    return m.build()

# ---------------- TAPA ----------------
def lid_profile():
    g0 = LID_MIN; R = R_TUBE; D = g0 + GROOVE_DEPTH; rf = R_FILLET; ro = R_OUTER
    zc = g0 + R
    xf = math.sqrt((R + rf) ** 2 - (zc - (D - rf)) ** 2)
    xt = R * xf / (R + rf)
    hx = W / 2
    def f(x):
        x = abs(x)
        if x <= xt + 1e-12: return zc - math.sqrt(max(R * R - x * x, 0))
        if x <= xf: return (D - rf) + math.sqrt(max(rf * rf - (x - xf) ** 2, 0))
        if x <= hx - ro: return D
        return (D - ro) + math.sqrt(max(ro * ro - (x - (hx - ro)) ** 2, 0))
    xs = []
    for phi in np.linspace(0, math.asin(xt / R), 26): xs.append(R * math.sin(phi))
    th0 = math.atan2(zc - (D - rf), -xf)
    for th in np.linspace(th0, math.pi / 2, 10): xs.append(xf + rf * math.cos(th))
    for th in np.linspace(math.pi / 2, 0, 10): xs.append(hx - ro + ro * math.cos(th))
    xs = xs + [-x for x in xs]
    return f, xs, D, xt, xf

def make_lid():
    f, xprof, D, xt, xf = lid_profile()
    hx = W / 2; ix = hx - WALL
    px = ix - CLEAR; rx = px + RIB_PROUD
    py0, py1 = WALL + CLEAR, L - WALL - CLEAR
    xs = xprof + [-hx, -hx + STRAP_DEPTH, -rx, -px, px, rx, hx - STRAP_DEPTH, hx]
    ys = [0, py0, py1, L]
    for a, b in STRAP_BANDS + RIB_BANDS: ys += [a, b]
    xs, ys = grid(xs), grid(ys)
    nx, ny = len(xs), len(ys)
    solid = np.ones((nx - 1, ny - 1), bool); zb = np.zeros((nx - 1, ny - 1))
    for i in range(nx - 1):
        cx = (xs[i] + xs[i + 1]) / 2
        for j in range(ny - 1):
            cy = (ys[j] + ys[j + 1]) / 2
            in_plug = abs(cx) < px and py0 < cy < py1
            in_rib = px < abs(cx) < rx and any(inside(cy, a, b) for a, b in RIB_BANDS)
            if in_plug or in_rib: zb[i, j] = -PLUG_D
            if abs(cx) > hx - STRAP_DEPTH and any(inside(cy, a, b) for a, b in STRAP_BANDS):
                solid[i, j] = False
    fx = {i: f(xs[i]) for i in range(nx)}
    m = Mesher(xs, ys, solid, zb, lambda i, j, a, b: fx[a])
    V, T = m.build()
    return V, T, D, xt, xf


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    Vb, Tb = make_box()
    ok1 = check(Vb, Tb, 'caja')
    Vl, Tl, D, xt, xf = make_lid()
    ok2 = check(Vl, Tl, 'tapa')
    print(f"tapa: alas a {D:.1f} mm sobre el borde de la caja, ondulado de {2*xf:.1f} mm de ancho arriba")
    # tapa en orientación de impresión: tapón abajo (z = 0 en la cama)
    Vl_print = Vl.copy(); Vl_print[:, 2] += PLUG_D
    write_stl(f'{out}/caja_cables_controladora.stl', Vb, Tb, 'Caja cables controladora 84x44x112')
    write_stl(f'{out}/tapa_caja_cables.stl', Vl_print, Tl, 'Tapa con cuna tubo R30')
    np.save(f'{out}/_box_V.npy', Vb); np.save(f'{out}/_box_T.npy', Tb)
    np.save(f'{out}/_lid_V.npy', Vl); np.save(f'{out}/_lid_T.npy', Tl)
    print('OK' if ok1 and ok2 else 'HAY ERRORES')
