import trimesh, numpy as np
from trimesh.creation import cylinder, box

def adapter(kragen, stange_d=20, halter_d=30, auflage_b=25, spiel_in=0.3, spiel_aus=0.2,
            schlitz=1.2, kragen_d=34, kragen_h=2, kragen_luft=0.6, sec=128):
    innen, aussen = stange_d + spiel_in, halter_d - spiel_aus
    mitte = auflage_b + (kragen_luft if kragen else 0)
    gesamt = mitte + (2 * kragen_h if kragen else 0)
    def cyl(d, h, z0):
        c = cylinder(radius=d / 2, height=h, sections=sec); c.apply_translation([0, 0, z0 + h / 2]); return c
    body = cyl(aussen, gesamt, 0)
    if kragen:
        body = trimesh.boolean.union([body, cyl(kragen_d, kragen_h, 0), cyl(kragen_d, kragen_h, gesamt - kragen_h)])
    cut = [cyl(innen, gesamt + 2, -1)]
    # Fasen
    for z0, flip in ((0, False), (gesamt, True)):
        cone = trimesh.creation.cone(radius=(innen + 1.2) / 2, height=(innen + 1.2) / 2, sections=sec)
        if flip: cone.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]))
        cone.apply_translation([0, 0, z0 - (0.0 if not flip else 0.0)])
        cut.append(cone)
    if schlitz > 0:
        b = box([kragen_d, schlitz, gesamt + 2]); b.apply_translation([kragen_d / 2, 0, gesamt / 2]); cut.append(b)
    return trimesh.boolean.difference([body] + cut), gesamt

for name, k in (("adapter_mit_kragen", True), ("adapter_ohne_kragen", False)):
    m, h = adapter(k)
    m.export(f"{name}.stl")
    print(name, "watertight:", m.is_watertight, "Hoehe:", round(h, 2), "mm", "Bounds:", np.round(m.bounds, 2).tolist(), "Vol cm3:", round(m.volume / 1000, 2))
