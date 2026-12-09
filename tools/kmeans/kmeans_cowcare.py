"""
Peragaan K-means CowCare (sama persis dengan fungsi kmeans() di web/scoring.js).

Jalankan di VS Code:  python kmeans_cowcare.py
Tidak butuh library tambahan (hanya Python 3).

Setiap pemeriksaan di riwayat diubah jadi titik 2 dimensi:
    x = skor S / 100        (0 sampai 1)
    y = jarak dekat         (1 = dekat/tidak tahu, 0 = jauh)
Lalu dikelompokkan jadi K = 3 kelompok (Aman / Waspada / Suspek Tinggi).
"""

# Contoh riwayat 8 pemeriksaan (urutan terbaru dulu, seperti di aplikasi).
# Silakan ganti angkanya untuk mencoba.
riwayat = [
    {"sapi": "Sapi A", "S": 73.8, "jarak": "dekat"},
    {"sapi": "Sapi B", "S": 14.3, "jarak": "dekat"},
    {"sapi": "Sapi C", "S": 0.0,  "jarak": "jauh"},
    {"sapi": "Sapi D", "S": 59.5, "jarak": "jauh"},
    {"sapi": "Sapi E", "S": 33.3, "jarak": "tidak_tahu"},
    {"sapi": "Sapi F", "S": 85.7, "jarak": "dekat"},
    {"sapi": "Sapi G", "S": 7.1,  "jarak": "jauh"},
    {"sapi": "Sapi H", "S": 42.9, "jarak": "dekat"},
]

MERAH, KUNING = 60, 30  # batas status, sama dengan scoring.js


def label_kelompok(s_persen):
    if s_persen >= MERAH:
        return "Suspek Tinggi"
    if s_persen >= KUNING:
        return "Waspada"
    return "Aman"


def jarak2(a, b):
    """Kuadrat jarak Euclidean: (x1-x2)^2 + (y1-y2)^2."""
    return sum((a[j] - b[j]) ** 2 for j in range(len(a)))


def kmeans(points, k=3, iters=50, cetak=True):
    if len(points) < k:
        k = len(points)

    # 1) Centroid awal deterministik: urutkan titik menurut S, ambil titik di tengah tiap sepertiga.
    urut = sorted(points, key=lambda p: p[0])
    C = [list(urut[int((i + 0.5) * len(urut) / k)]) for i in range(k)]
    if cetak:
        print("Centroid awal:", [[round(v, 3) for v in c] for c in C])

    assign = [0] * len(points)
    for it in range(iters):
        # 2) Assignment: tiap titik masuk ke centroid terdekat.
        changed = False
        for p, pt in enumerate(points):
            d = [jarak2(pt, c) for c in C]
            best = d.index(min(d))
            if assign[p] != best:
                assign[p] = best
                changed = True

        # 3) Update: centroid baru = rata-rata anggota kelompoknya.
        for c in range(k):
            mem = [points[i] for i in range(len(points)) if assign[i] == c]
            if mem:
                C[c] = [sum(m[j] for m in mem) / len(mem) for j in range(len(C[c]))]

        if cetak:
            print(f"Iterasi {it + 1}: kelompok = {assign}, centroid = {[[round(v, 3) for v in c] for c in C]}")

        # 4) Berhenti bila tidak ada titik yang pindah kelompok.
        if not changed and it > 0:
            break
    return C, assign


if __name__ == "__main__":
    titik = [[e["S"] / 100, 0 if e["jarak"] == "jauh" else 1] for e in riwayat]
    print("Titik (S/100, jarakDekat):")
    for e, t in zip(riwayat, titik):
        print(f"  {e['sapi']}: S = {e['S']:5.1f}%  jarak = {e['jarak']:10s} -> {t}")
    print()

    C, assign = kmeans(titik, 3)
    print()
    for c in range(len(C)):
        anggota = [riwayat[i]["sapi"] for i in range(len(riwayat)) if assign[i] == c]
        s_rata = C[c][0] * 100
        print(f"Kelompok {c}: rata-rata S = {s_rata:5.1f}% -> {label_kelompok(s_rata):13s} anggota: {', '.join(anggota)}")

    # Yang ditampilkan aplikasi: kelompok tempat pemeriksaan TERBARU (indeks 0) berada.
    c0 = assign[0]
    print()
    print(f"Kartu 'Kelompok risiko kandang' di aplikasi: {label_kelompok(C[c0][0] * 100)} "
          f"(rata-rata S {C[c0][0] * 100:.1f}%, {assign.count(c0)} dari {len(riwayat)} pemeriksaan)")
