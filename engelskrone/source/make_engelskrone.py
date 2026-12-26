"""Schlichte Engelskrone. Aufruf im Modellordner: python source/make_engelskrone.py"""
import numpy as np, trimesh

N = 6            # Zacken
WAND = 3.0       # Wandstärke
TAL, SPITZE = 8.0, 18.0   # Höhe zwischen den Zacken / an den Spitzen
RUND = 1.0       # Verrundung von Spitzen und Tälern
FASE = 0.5       # Fase an allen Kanten
SEG = 720

def krone(aussen_d):
    ra = aussen_d / 2; ri = ra - WAND
    th = np.linspace(0, 2*np.pi, SEG, endpoint=False)
    # Oberkante: geglättete Dreieckswelle
    h = np.abs(((th*N/(2*np.pi)) % 1) - 0.5) * 2
    s = th*ra; L = 2*np.pi*ra; d = np.minimum(s, L-s)
    g = np.exp(-0.5*(d/RUND)**2); g /= g.sum()
    h = np.fft.ifft(np.fft.fft(h)*np.fft.fft(g)).real
    h = TAL + (SPITZE-TAL)*(h-h.min())/(h.max()-h.min())
    # Querschnitt je Winkel (Rechteck mit Fasen), gegen den Uhrzeigersinn
    f, o = FASE, np.zeros(SEG)
    prof = [(ri+f, o), (ra-f, o), (ra, o+f), (ra, h-f), (ra-f, h), (ri+f, h), (ri, h-f), (ri, o+f)]
    V = np.concatenate([np.c_[r*np.cos(th), r*np.sin(th), z] for r, z in prof])
    P = len(prof); i = np.arange(SEG); j = (i+1) % SEG; F = []
    for p in range(P):
        a, b = p*SEG, ((p+1) % P)*SEG
        F += [np.c_[a+i, b+j, b+i], np.c_[a+i, a+j, b+j]]
    m = trimesh.Trimesh(V, np.concatenate(F))
    if m.volume < 0: m.invert()
    return m

if __name__ == "__main__":
    for name, d in [("Engelskrone_aussen40mm", 40.0), ("Engelskrone_innen40mm", 40.0+2*WAND)]:
        m = krone(d)
        assert m.is_watertight and m.is_winding_consistent
        print(name, m.extents.round(2), "innen", d-2*WAND, "Vol cm3", round(m.volume/1000, 2))
        m.export(f"models/{name}.3mf"); m.export(f"models/{name}.stl")
