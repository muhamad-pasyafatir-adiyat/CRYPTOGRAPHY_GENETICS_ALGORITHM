import random
random.seed(154)

# =====================================================================
# 1. DATASET KAMUS BAHASA DAERAH (dari dataset_bhs_daerah.xlsx)
# =====================================================================
KAMUS = [
    (1, "BANUA", "RUMAH"),
    (2, "BANUI", "CUCI"),
    (3, "BANGU", "BANGUN"),
    (4, "BANTEA", "BALAI"),
    (5, "BARI", "BANYAK"),
    (6, "BATALA", "BATAL"),
    (7, "BAWINE", "PEREMPUAN"),
    (8, "BONE", "PASIR"),
    (9, "BUTO", "BUSUK"),
    (10, "KOMPO", "PERUT"),
]

def bangun_alfabet(kamus):
    huruf = set()
    for _, kata, _ in kamus:
        huruf.update(kata.upper())
    return sorted(huruf)

ALFABET = bangun_alfabet(KAMUS)

# =====================================================================
# STATE GLOBAL (menyimpan hasil tiap tahap agar menu 4-9 saling terhubung)
# =====================================================================
state = {
    "target": None,
    "panjang_gen": 0,
    "populasi": [],      
    "fitness": [],
    "probabilitas": [],
    "kumulatif": [],
    "parent1": None,
    "parent2": None,
    "prob_co": 0.80,
    "titik_potong": None,
    "crossover_terjadi": False,
    "child1_co": None,
    "child2_co": None,
    "prob_mut": 0.25,
    "child1_final": None,
    "child2_final": None,
    "detail_mutasi": [],
    "generasi": 0,
}


# =====================================================================
# 2. FUNGSI INTI ALGORITMA GENETIKA
# =====================================================================

def cari_kata_di_kamus(kata):
    for no, k, arti in KAMUS:
        if k.upper() == kata.upper():
            return (no, k, arti)
    return None


def ambil_populasi_awal(target):
    panjang = len(target)
    return [k.upper() for _, k, _ in KAMUS if len(k) == panjang and k.upper() != target.upper()]


def hitung_fitness(individu, target):
    individu, target = individu.upper(), target.upper()
    n = len(target)
    benar = sum(1 for i in range(n) if i < len(individu) and individu[i] == target[i])
    return benar, benar / n


def evaluasi_populasi(populasi, target):
    hasil = []
    for ind in populasi:
        benar, fit = hitung_fitness(ind, target)
        hasil.append({"individu": ind, "benar": benar, "fitness": fit})
    return hasil


def hitung_probabilitas_dan_interval(hasil_fitness):
    total = sum(h["fitness"] for h in hasil_fitness)
    kumulatif = 0
    tabel = []
    for h in hasil_fitness:
        prob = (h["fitness"] / total) if total > 0 else (1 / len(hasil_fitness))
        batas_bawah = kumulatif
        kumulatif += prob
        tabel.append({
            "individu": h["individu"],
            "fitness": h["fitness"],
            "probabilitas": prob,
            "kumulatif": kumulatif,
            "interval": (batas_bawah, kumulatif),
        })
    return tabel, total


def pilih_dengan_roulette(tabel, r):
    for i, row in enumerate(tabel):
        bawah, atas = row["interval"]
        if bawah <= r < atas or (i == len(tabel) - 1 and r <= atas):
            return row
    return tabel[-1]


def crossover_satu_titik(parent1, parent2, titik_potong):
    child1 = parent1[:titik_potong] + parent2[titik_potong:]
    child2 = parent2[:titik_potong] + parent1[titik_potong:]
    return child1, child2


def mutasi_inversi(individu, prob_mut, p_acak=None, posisi_gen=None, huruf_baru=None):
    p = p_acak if p_acak is not None else random.random()
    if p < prob_mut:
        pos = posisi_gen if posisi_gen is not None else random.randrange(len(individu))
        huruf_lama = individu[pos]
        if huruf_baru is None:
            pilihan = [c for c in ALFABET if c != huruf_lama]
            huruf_baru = random.choice(pilihan)
        hasil = individu[:pos] + huruf_baru + individu[pos + 1:]
        return hasil, {"p": p, "termutasi": True, "posisi": pos + 1,
                        "huruf_lama": huruf_lama, "huruf_baru": huruf_baru}
    else:
        return individu, {"p": p, "termutasi": False}


# =====================================================================
# 3. FUNGSI MENU
# =====================================================================

def menu_1_tampilkan_kamus():
    print("\n=== 1. TAMPILKAN KAMUS BAHASA DAERAH ===")
    print(f"{'No':<5}{'Kata Bahasa Daerah':<22}{'Arti Bahasa Indonesia':<25}")
    print("-" * 52)
    for no, kata, arti in KAMUS:
        print(f"{no:<5}{kata:<22}{arti:<25}")


def menu_2_cari_kata():
    print("\n=== 2. CARI KATA (Pencarian Langsung di Kamus) ===")
    kata = input("Masukkan kata yang dicari: ").strip()
    ditemukan = cari_kata_di_kamus(kata)
    if ditemukan:
        no, k, arti = ditemukan
        print(f"Kata '{kata}' DITEMUKAN -> Individu ke-{no} = {k} (artinya: {arti})")
    else:
        print(f"Kata '{kata}' TIDAK ditemukan langsung di kamus.")
        print("Gunakan Menu 3 untuk mencarinya secara evolusioner dengan Algoritma Genetika.")


def menu_3_jalankan_ga():
    print("\n=== 3. JALANKAN ALGORITMA GENETIKA (Skenario Pencarian) ===")
    target = input("Masukkan kata target (contoh: BANUA): ").strip().upper()
    info_target = cari_kata_di_kamus(target)
    if info_target is None:
        print("Peringatan: kata target tidak ditemukan persis di kamus, tetap dilanjutkan.")

    populasi = ambil_populasi_awal(target)
    if len(populasi) < 2:
        print(f"Tidak cukup kata lain di kamus yang panjangnya sama dengan '{target}' "
              f"({len(target)} huruf) untuk membentuk populasi. Coba kata target lain.")
        return

    state["target"] = target
    state["panjang_gen"] = len(target)
    state["populasi"] = populasi
    state["generasi"] = 0

    print(f"\nTarget Kata      : {target}"
          + (f" (artinya: {info_target[2]})" if info_target else ""))
    print(f"Panjang Gen      : {len(target)} huruf")
    print(f"Populasi Awal    : diambil dari kamus dengan panjang karakter sama "
          f"({len(target)} huruf), yaitu:")
    for i, ind in enumerate(populasi, start=1):
        print(f"  Individu {i} = {ind}")

    try:
        prob_co = float(input(f"\nProbabilitas Crossover / probCO (default {state['prob_co']}): ")
          or state["prob_co"])
        prob_mut = float(input(f"Probabilitas Mutasi / probMut (default {state['prob_mut']}): ")
                          or state["prob_mut"])
    except ValueError:
        prob_co, prob_mut = state["prob_co"], state["prob_mut"]
    state["prob_co"] = prob_co
    state["prob_mut"] = prob_mut

    _langkah_fitness(cetak=True)
    _langkah_seleksi_roulette(cetak=True)
    _langkah_crossover(cetak=True)
    _langkah_mutasi(cetak=True)
    _langkah_generasi_baru(cetak=True)


def _langkah_fitness(cetak=True):
    state["fitness"] = evaluasi_populasi(state["populasi"], state["target"])
    if cetak:
        menu_5_hasil_fitness()


def _langkah_seleksi_roulette(cetak=True):
    tabel, total = hitung_probabilitas_dan_interval(state["fitness"])
    state["probabilitas"] = tabel
    state["total_fitness"] = total

    r1 = random.random()
    r2 = random.random()
    baris1 = pilih_dengan_roulette(tabel, r1)
    baris2 = pilih_dengan_roulette(tabel, r2)
    state["r1"], state["r2"] = r1, r2
    state["parent1"] = baris1["individu"]
    state["parent2"] = baris2["individu"]

    if cetak:
        menu_6_seleksi_roulette(sudah_dihitung=True)


def _langkah_crossover(cetak=True):
    p1, p2 = state["parent1"], state["parent2"]
    panjang = len(p1)
    titik = random.randint(1, panjang - 1) if panjang > 1 else 1
    p_acak = random.random()
    terjadi = p_acak < state["prob_co"]

    if terjadi:
        c1, c2 = crossover_satu_titik(p1, p2, titik)
    else:
        c1, c2 = p1, p2  
    state["titik_potong"] = titik
    state["p_crossover"] = p_acak
    state["crossover_terjadi"] = terjadi
    state["child1_co"], state["child2_co"] = c1, c2

    if cetak:
        menu_7_cross_over(sudah_dihitung=True)


def _langkah_mutasi(cetak=True):
    c1, d1 = mutasi_inversi(state["child1_co"], state["prob_mut"])
    c2, d2 = mutasi_inversi(state["child2_co"], state["prob_mut"])
    state["child1_final"], state["child2_final"] = c1, c2
    state["detail_mutasi"] = [d1, d2]
    if cetak:
        menu_8_mutasi(sudah_dihitung=True)


def _langkah_generasi_baru(cetak=True):
    state["generasi"] += 1
    if cetak:
        menu_9_generasi_baru(sudah_dihitung=True)


def menu_4_tampilkan_populasi():
    print("\n=== 4. TAMPILKAN POPULASI ===")
    if not state["populasi"]:
        print("Belum ada populasi. Jalankan Menu 3 terlebih dahulu.")
        return
    print(f"Target         : {state['target']}")
    print(f"Populasi Awal (Generasi ke-0):")
    for i, ind in enumerate(state["populasi"], start=1):
        print(f"  Individu {i} = {ind}")


def menu_5_hasil_fitness():
    print("\n=== 5. HASIL FITNESS ===")
    if not state["fitness"]:
        print("Belum ada data fitness. Jalankan Menu 3 terlebih dahulu.")
        return
    target = state["target"]
    print(f"Target = {' '.join(target)}  (Panjang = {len(target)})\n")
    print(f"{'Individu':<10}{'Kromosom':<12}{'Jumlah Benar':<15}{'Fitness':<10}")
    print("-" * 47)
    total = 0
    for i, h in enumerate(state["fitness"], start=1):
        print(f"{'I'+str(i):<10}{h['individu']:<12}{h['benar']:<15}{h['fitness']:<10.2f}")
        total += h["fitness"]
    print(f"\nTotal Fitness = {total:.2f}")


def menu_6_seleksi_roulette(sudah_dihitung=True):
    print("\n=== 6. SELEKSI ROULETTE WHEEL ===")
    if not state["probabilitas"]:
        print("Belum ada hasil seleksi. Jalankan Menu 3 (Jalankan Algoritma Genetika) terlebih dahulu.")
        return

    print(f"{'Individu':<10}{'Fitness':<10}{'Probabilitas':<14}{'Kumulatif':<12}{'Interval':<16}")
    print("-" * 62)
    for i, row in enumerate(state["probabilitas"], start=1):
        bawah, atas = row["interval"]
        print(f"{'I'+str(i):<10}{row['fitness']:<10.2f}{row['probabilitas']:<14.2f}"
              f"{row['kumulatif']:<12.2f}{f'{bawah:.2f} - {atas:.2f}':<16}")

    print(f"\nBilangan acak r1 = {state['r1']:.2f}  -> Terpilih sebagai Parent 1: {state['parent1']}")
    print(f"Bilangan acak r2 = {state['r2']:.2f}  -> Terpilih sebagai Parent 2: {state['parent2']}")


def menu_7_cross_over(sudah_dihitung=True):
    print("\n=== 7. CROSS OVER (ONE-POINT) ===")
    if state["parent1"] is None:
        print("Belum ada parent terpilih. Jalankan Menu 3 (Jalankan Algoritma Genetika) terlebih dahulu.")
        return

    p1, p2 = state["parent1"], state["parent2"]
    titik = state["titik_potong"]
    print(f"Probabilitas Crossover (probCO) = {state['prob_co']:.2f}")
    print(f"Bilangan acak = {state['p_crossover']:.2f} "
          f"{'<' if state['crossover_terjadi'] else '>='} probCO "
          f"-> Crossover {'DILAKUKAN' if state['crossover_terjadi'] else 'TIDAK dilakukan'}")
    if state["crossover_terjadi"]:
        print(f"Titik potong setelah gen ke-{titik}:")
        print(f"  Parent 1: {p1[:titik]} | {p1[titik:]}")
        print(f"  Parent 2: {p2[:titik]} | {p2[titik:]}")
        print(f"  Child 1 = {p1[:titik]} + {p2[titik:]} = {state['child1_co']}")
        print(f"  Child 2 = {p2[:titik]} + {p1[titik:]} = {state['child2_co']}")
    else:
        print(f"  Child 1 = {state['child1_co']} (salinan Parent 1)")
        print(f"  Child 2 = {state['child2_co']} (salinan Parent 2)")


def menu_8_mutasi(sudah_dihitung=True):
    print("\n=== 8. MUTASI (Inversi Huruf Acak) ===")
    if state.get("child1_final") is None:
        print("Belum ada hasil crossover/mutasi. Jalankan Menu 3 (Jalankan Algoritma Genetika) terlebih dahulu.")
        return

    print(f"Probabilitas Mutasi (probMut) = {state['prob_mut']:.2f}\n")
    for nama, asal, hasil, d in [
        ("Child 1", state["child1_co"], state["child1_final"], state["detail_mutasi"][0]),
        ("Child 2", state["child2_co"], state["child2_final"], state["detail_mutasi"][1]),
    ]:
        print(f"Mutasi pada {nama} ({asal}):")
        print(f"  Bilangan acak = {d['p']:.2f}", end="  ")
        if d["termutasi"]:
            print(f"< probMut -> mutasi DILAKUKAN")
            print(f"  Posisi gen acak terpilih: gen ke-{d['posisi']} (huruf '{d['huruf_lama']}')")
            print(f"  Huruf '{d['huruf_lama']}' diinversi menjadi huruf acak: '{d['huruf_baru']}'")
        else:
            print(f">= probMut -> mutasi TIDAK dilakukan")
        print(f"  Hasil Mutasi {nama}: {hasil}\n")


def menu_9_generasi_baru(sudah_dihitung=True):
    print("\n=== 9. HASIL GENERASI BARU (GENERASI KE-1) ===")
    if state.get("child1_final") is None:
        print("Belum ada hasil mutasi. Jalankan Menu 3 (Jalankan Algoritma Genetika) terlebih dahulu.")
        return

    target = state["target"]
    print(f"Target = {target}\n")
    terbaik_fitness = -1
    terbaik_ind = None
    for nama, kromosom in [("Child 1", state["child1_final"]), ("Child 2", state["child2_final"])]:
        benar, fit = hitung_fitness(kromosom, target)
        tanda = "  <-- TARGET DITEMUKAN!" if fit >= 1.0 else ""
        print(f"{nama}: {kromosom}  (jumlah benar={benar}, fitness={fit:.2f}){tanda}")
        if fit > terbaik_fitness:
            terbaik_fitness = fit
            terbaik_ind = kromosom

    print(f"\nKesimpulan Generasi ke-{state['generasi']}:")
    if terbaik_fitness >= 1.0:
        print(f"  Target '{target}' BERHASIL ditemukan sebagai individu: {terbaik_ind}")
    else:
        print(f"  Fitness terbaik = {terbaik_fitness:.2f} pada individu {terbaik_ind}. "
              f"Karena belum mencapai fitness = 1.0, proses dapat dilanjutkan ke generasi berikutnya "
              f"(jalankan Menu 3 kembali dengan populasi hasil generasi ini).")


# =====================================================================
# 4. MAIN PROGRAM (MENU LOOP)
# =====================================================================

def cetak_menu():
    print("\n" + "=" * 50)
    print("  GENETIC ALGORITHM - KAMUS BAHASA DAERAH")
    print("=" * 50)
    print("1. Tampilkan Kamus")
    print("2. Cari Kata")
    print("3. Jalankan Algoritma Genetika")
    print("4. Tampilkan Populasi")
    print("5. Hasil Fitness")
    print("6. Seleksi Roulette")
    print("7. Cross Over")
    print("8. Mutasi")
    print("9. Generasi Baru")
    print("10. Keluar")


def main():
    while True:
        cetak_menu()
        pilihan = input("Pilih menu (1-10): ").strip()
        aksi = {
            "1": menu_1_tampilkan_kamus,
            "2": menu_2_cari_kata,
            "3": menu_3_jalankan_ga,
            "4": menu_4_tampilkan_populasi,
            "5": menu_5_hasil_fitness,
            "6": menu_6_seleksi_roulette,
            "7": menu_7_cross_over,
            "8": menu_8_mutasi,
            "9": menu_9_generasi_baru,
        }
        if pilihan == "10":
            print("Keluar dari program. Terima kasih!")
            break
        elif pilihan in aksi:
            aksi[pilihan]()
        else:
            print("Pilihan tidak valid, silakan pilih menu 1-10.")


if __name__ == "__main__":
    main()