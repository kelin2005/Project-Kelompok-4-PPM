"""Alasan di balik prediksi satu sampel."""
import numpy as np


def jalur_pohon(model, X, label):
    """Aturan yang dilewati sampel pada Decision Tree, digabung per parameter."""
    t = model.tree_
    x = X.to_numpy(dtype=np.float32)[0]
    node, batas = 0, {}
    while t.children_left[node] != -1:
        f, ambang = t.feature[node], float(t.threshold[node])
        b = batas.setdefault(X.columns[f], [None, None])  # [lebih dari, paling besar]
        if x[f] <= ambang:
            b[1] = ambang if b[1] is None else min(b[1], ambang)
            node = t.children_left[node]
        else:
            b[0] = ambang if b[0] is None else max(b[0], ambang)
            node = t.children_right[node]
    aturan = []
    for kolom, (bawah, atas) in batas.items():
        syarat = ([f"lebih dari {bawah:.2f}"] if bawah is not None else []) + \
                 ([f"paling besar {atas:.2f}"] if atas is not None else [])
        aturan.append(f"{label[kolom]} = {X[kolom].iloc[0]:g} ({' dan '.join(syarat)})")
    return aturan


def kontribusi_forest(model, X, label):
    """Persentase suara layak, dan rata-rata perubahan peluang 'layak' per parameter."""
    x = X.to_numpy(dtype=np.float32)
    total = np.zeros(X.shape[1])
    for pohon in model.estimators_:
        t = pohon.tree_
        v = t.value[:, 0, :]
        p = v[:, 1] / v.sum(axis=1)
        node = 0
        while t.children_left[node] != -1:
            f = t.feature[node]
            anak = t.children_left[node] if x[0, f] <= t.threshold[node] else t.children_right[node]
            total[f] += p[anak] - p[node]
            node = anak
    total /= len(model.estimators_)
    peluang = float(model.predict_proba(X)[0, 1])
    urut = sorted(zip(X.columns, total), key=lambda a: -abs(a[1]))
    return peluang * 100, [(label[k], float(v) * 100) for k, v in urut]
