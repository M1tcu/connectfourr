import math
import random
import tkinter as tk

BARIS = 6
KOLOM = 7

WARNA_TINTA = {
    "Biru": ("#1B4965", "#C5D1D9", "#7C9BB0"),
    "Hijau": ("#2D6A4F", "#C7D9D0", "#82AE9B"),
}


class Permainan:
    def __init__(self):
        self.papan = [["" for _ in range(KOLOM)] for _ in range(BARIS)]
        self.giliran = "Biru"
        self.juara = None
        self.garis_juara = []

    def ulang(self):
        self.papan = [["" for _ in range(KOLOM)] for _ in range(BARIS)]
        self.giliran = "Biru"
        self.juara = None
        self.garis_juara = []

    def penuh(self):
        return all(self.papan[0][k] != "" for k in range(KOLOM))

    def baris_kosong(self, k):
        if self.juara is not None or not (0 <= k < KOLOM):
            return None
        for b in range(BARIS - 1, -1, -1):
            if self.papan[b][k] == "":
                return b
        return None

    def boleh_jalan(self, k):
        return self.baris_kosong(k) is not None

    def taruh(self, b, k, tanda):
        self.papan[b][k] = tanda
        arah = [(0, 1), (1, 0), (1, 1), (1, -1)]
        for db, dk in arah:
            deret = [(b, k)]

            nb, nk = b + db, k + dk
            while 0 <= nb < BARIS and 0 <= nk < KOLOM and self.papan[nb][nk] == tanda:
                deret.append((nb, nk))
                nb += db
                nk += dk

            nb, nk = b - db, k - dk
            while 0 <= nb < BARIS and 0 <= nk < KOLOM and self.papan[nb][nk] == tanda:
                deret.insert(0, (nb, nk))
                nb -= db
                nk -= dk

            if len(deret) >= 4:
                self.juara = tanda
                self.garis_juara = deret
                break


class KanvasKertas(tk.Canvas):
    def __init__(self, induk, lebar=580, tinggi=512):
        super().__init__(
            induk, width=lebar, height=tinggi, bg="#DFD6C5", highlightthickness=0
        )
        self.lebar = lebar
        self.tinggi = tinggi
        self.pinggir_kertas = 18
        self.margin_x = 46
        self.margin_atas = 56
        self.margin_bawah = 36

        area_w = lebar - 2 * self.margin_x
        area_h = tinggi - self.margin_atas - self.margin_bawah
        self.ukuran_kotak = min(area_w / KOLOM, area_h / BARIS)

        total_w = self.ukuran_kotak * KOLOM
        total_h = self.ukuran_kotak * BARIS
        self.x0 = (lebar - total_w) / 2.0
        self.y0 = self.margin_atas + (area_h - total_h) / 2.0
        self.x1 = self.x0 + total_w
        self.y1 = self.y0 + total_h

        self.bibit = {}
        self.gambar_kertas()

    def titik_garis(self, x1, y1, x2, y2, bibit=0, langkah=18):
        pts = []
        dx, dy = x2 - x1, y2 - y1
        pjg = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / pjg, dx / pjg

        for i in range(langkah + 1):
            t = i / langkah
            goyang = (
                math.sin(t * math.pi + bibit) * 1.15 + math.sin(t * 5 + bibit) * 0.35
            )
            pts.extend([x1 + dx * t + nx * goyang, y1 + dy * t + ny * goyang])
        return pts

    def gores(self, pts, warna, bayangan, tebal, tag="papan"):
        if len(pts) < 4:
            return
        bay = [v + (1.5 if i % 2 == 0 else 2.0) for i, v in enumerate(pts)]
        self.create_line(
            *bay,
            fill=bayangan,
            width=tebal + 0.5,
            capstyle=tk.ROUND,
            joinstyle=tk.ROUND,
            smooth=True,
            tags=tag,
        )
        self.create_line(
            *pts,
            fill=warna,
            width=tebal,
            capstyle=tk.ROUND,
            joinstyle=tk.ROUND,
            smooth=True,
            tags=tag,
        )

    def gambar_kertas(self):
        self.delete("all")
        self.bibit = {
            (b, k): random.uniform(0, 2 * math.pi)
            for b in range(BARIS)
            for k in range(KOLOM)
        }

        m = self.pinggir_kertas
        w, h = self.lebar, self.tinggi
        self.create_rectangle(
            m + 5, m + 6, w - m + 5, h - m + 6, fill="#C5B9A5", outline=""
        )
        self.create_rectangle(
            m, m, w - m, h - m, fill="#FAF6ED", outline="#E5DEC9", width=1.5
        )

        acak = random.Random(42)
        for _ in range(340):
            px = acak.randint(m + 8, w - m - 8)
            py = acak.randint(m + 8, h - m - 8)
            pjg = acak.randint(2, 6)
            sdt = acak.uniform(0, math.pi)
            nada = acak.choice(["#EFE9DA", "#E8E0CE", "#F2EDE0"])
            self.create_line(
                px,
                py,
                px + math.cos(sdt) * pjg,
                py + math.sin(sdt) * pjg,
                fill=nada,
                width=1,
            )

        self.create_line(m + 18, m + 22, w - m - 18, m + 22, fill="#E3C6C1", width=1)

        for k in range(KOLOM + 1):
            px = self.x0 + k * self.ukuran_kotak
            tebal = 4.2 if k in (0, KOLOM) else 3.0
            self.gores(
                self.titik_garis(px, self.y0 - 2, px, self.y1 + 2, k * 11, 20),
                "#3A352F",
                "#DDD6C7",
                tebal,
            )

        for b in range(BARIS + 1):
            py = self.y0 + b * self.ukuran_kotak
            tebal = 4.5 if b == BARIS else (2.4 if b == 0 else 2.8)
            self.gores(
                self.titik_garis(self.x0 - 3, py, self.x1 + 3, py, b * 23, 22),
                "#3A352F",
                "#DDD6C7",
                tebal,
            )

    def kolom_dari_x(self, x):
        if not (self.x0 <= x <= self.x1):
            return None
        return min(KOLOM - 1, max(0, int((x - self.x0) // self.ukuran_kotak)))

    def tengah(self, b, k):
        return (
            self.x0 + (k + 0.5) * self.ukuran_kotak,
            self.y0 + (b + 0.5) * self.ukuran_kotak,
        )

    def titik_keping(self, cx, cy, sd):
        r = self.ukuran_kotak * 0.34
        lingkar = []
        awal = -math.pi / 2 + 0.15
        akhir = awal + 2 * math.pi + 0.22
        for i in range(29):
            t = i / 28
            th = awal + (akhir - awal) * t
            goyang = math.sin(2 * th + sd) * 1.4 + math.cos(3 * th - sd) * 0.8
            tutup = -1.8 * t if t > 0.85 else 0.0
            rr = r + goyang + tutup
            lingkar.extend([cx + math.cos(th) * rr, cy + math.sin(th) * rr])

        arsir = []
        for idx, frac in enumerate((-0.42, -0.14, 0.14, 0.42)):
            dy = frac * r * 1.45
            bentang = math.sqrt(max(0.0, (r * 0.78) ** 2 - dy**2))
            if idx % 2 == 0:
                p1 = (cx - bentang, cy + dy - 2.5)
                p2 = (cx + bentang, cy + dy + 2.5)
            else:
                p1 = (cx + bentang, cy + dy - 2.5)
                p2 = (cx - bentang, cy + dy + 2.5)
            arsir.append(self.titik_garis(p1[0], p1[1], p2[0], p2[1], sd + idx * 1.7, 8))

        return lingkar, arsir

    def gambar_keping_di(self, cx, cy, sd, tanda, tag):
        warna, bayangan, warna_arsir = WARNA_TINTA[tanda]
        lingkar, arsir = self.titik_keping(cx, cy, sd)
        for g in arsir:
            self.create_line(
                *g,
                fill=warna_arsir,
                width=3.2,
                capstyle=tk.ROUND,
                smooth=True,
                tags=tag,
            )
        self.gores(lingkar, warna, bayangan, 5.2, tag)

    def intip(self, b, k, tanda):
        self.delete("intip")
        cx, cy = self.tengah(b, k)
        sd = self.bibit.get((b, k), 0.0)
        lingkar, _ = self.titik_keping(cx, cy, sd)
        self.create_line(
            *lingkar,
            fill="#DDD5C5",
            width=4.5,
            capstyle=tk.ROUND,
            smooth=True,
            tags="intip",
        )

        ax, ay = cx, self.y0 - 11
        panah = self.titik_garis(ax, ay - 6, ax, ay + 4, sd, 6)
        sayap1 = self.titik_garis(ax - 5, ay - 1, ax, ay + 4, sd + 1, 5)
        sayap2 = self.titik_garis(ax + 5, ay - 1, ax, ay + 4, sd + 2, 5)
        warna = WARNA_TINTA[tanda][0]
        for g in (panah, sayap1, sayap2):
            self.create_line(
                *g, fill=warna, width=2.8, capstyle=tk.ROUND, smooth=True, tags="intip"
            )

    def animasi_jatuh(self, b, k, tanda, masih_aktif, selesai):
        self.delete("intip")
        cx, cy_akhir = self.tengah(b, k)
        cy_awal = self.y0 - self.ukuran_kotak * 0.42
        sd = self.bibit.get((b, k), 0.0)
        tag = f"isi_{b}_{k}"
        total_frame = max(6, 5 + b * 2)

        def jalan(frame):
            if not masih_aktif():
                return
            self.delete(tag)
            t = frame / total_frame
            cy = cy_awal + (cy_akhir - cy_awal) * (t * t)
            self.gambar_keping_di(cx, cy, sd, tanda, tag)

            if frame < total_frame:
                self.after(15, lambda: jalan(frame + 1))
            else:
                selesai()

        jalan(1)

    def coret_juara(self, pola, masih_aktif):
        x1, y1 = self.tengah(*pola[0])
        x2, y2 = self.tengah(*pola[-1])
        dx, dy = x2 - x1, y2 - y1
        pjg = math.hypot(dx, dy) or 1.0
        ux, uy = dx / pjg, dy / pjg
        pts = self.titik_garis(
            x1 - ux * 28, y1 - uy * 28, x2 + ux * 28, y2 + uy * 28, 99, 18
        )

        def jalan(frame):
            if not masih_aktif():
                return
            self.delete("coret_juara")
            pot = pts[: max(4, int(len(pts) * (frame / 8)) // 2 * 2)]
            self.gores(pot, "#C1121F", "#E6B8BC", 7.0, "coret_juara")
            if frame < 8:
                self.after(18, lambda: jalan(frame + 1))

        jalan(1)


class LayarUtama(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Connect Four")
        self.configure(bg="#DFD6C5")
        self.resizable(False, False)

        self.main = Permainan()
        self.kunci = False
        self.sesi = 0
        self.target_intip = None

        bar_menu = tk.Menu(self)
        self.config(menu=bar_menu)
        sub_menu = tk.Menu(bar_menu, tearoff=0)
        sub_menu.add_command(label="Main Lagi", command=self.main_lagi)
        sub_menu.add_separator()
        sub_menu.add_command(label="Keluar", command=self.destroy)
        bar_menu.add_cascade(label="Permainan", menu=sub_menu)

        atas = tk.Frame(self, bg="#DFD6C5")
        atas.pack(fill=tk.X, padx=18, pady=(14, 4))

        self.tulisan = tk.Label(
            atas,
            text=f"Giliran {self.main.giliran}",
            font=("Georgia", 18, "bold"),
            bg="#DFD6C5",
            fg=WARNA_TINTA[self.main.giliran][0],
        )
        self.tulisan.pack(pady=(0, 8))

        self.kanvas = KanvasKertas(self, 580, 512)
        self.kanvas.pack(padx=12, pady=(4, 14))
        self.kanvas.bind("<Button-1>", self.klik_kanvas)
        self.kanvas.bind("<Motion>", self.gerak_kursor)
        self.kanvas.bind("<Leave>", lambda _e: self.keluar_kursor())

    def info(self, teks, warna="#2B2620"):
        self.tulisan.config(text=teks, fg=warna)

    def gerak_kursor(self, ev):
        if self.kunci:
            self.kanvas.config(cursor="")
            return
        k = self.kanvas.kolom_dari_x(ev.x)
        b = self.main.baris_kosong(k) if k is not None else None
        if b is not None:
            self.kanvas.config(cursor="hand2")
            if self.target_intip != (b, k):
                self.target_intip = (b, k)
                self.kanvas.intip(b, k, self.main.giliran)
        else:
            self.keluar_kursor()
            self.kanvas.config(cursor="")

    def keluar_kursor(self):
        self.target_intip = None
        self.kanvas.delete("intip")

    def klik_kanvas(self, ev):
        if self.kunci:
            return
        k = self.kanvas.kolom_dari_x(ev.x)
        b = self.main.baris_kosong(k) if k is not None else None
        if b is not None:
            self.target_intip = None
            self.kanvas.config(cursor="")
            self.eksekusi_langkah(b, k)

    def eksekusi_langkah(self, b, k):
        self.kunci = True
        sesi_ini = self.sesi
        tanda = self.main.giliran

        def beres():
            if sesi_ini != self.sesi:
                return
            self.main.taruh(b, k, tanda)

            if self.main.juara:
                self.info(
                    f"Pemain {self.main.juara} Menang!", WARNA_TINTA[tanda][0]
                )
                self.kanvas.coret_juara(
                    self.main.garis_juara, lambda: sesi_ini == self.sesi
                )
            elif self.main.penuh():
                self.info("Permainan Seri!", "#B54434")
            else:
                self.main.giliran = "Hijau" if self.main.giliran == "Biru" else "Biru"
                self.kunci = False
                self.info(
                    f"Giliran {self.main.giliran}", WARNA_TINTA[self.main.giliran][0]
                )

        self.kanvas.animasi_jatuh(b, k, tanda, lambda: sesi_ini == self.sesi, beres)

    def main_lagi(self):
        self.sesi += 1
        self.kunci = False
        self.target_intip = None
        self.main.ulang()
        self.kanvas.gambar_kertas()
        self.info(
            f"Giliran {self.main.giliran}", WARNA_TINTA[self.main.giliran][0]
        )


if __name__ == "__main__":
    app = LayarUtama()
    app.mainloop()