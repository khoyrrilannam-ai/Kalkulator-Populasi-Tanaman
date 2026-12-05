import tkinter as tk
from tkinter import messagebox, filedialog
from datetime import datetime


class AplikasiPopulasiTanaman:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Penghitung Populasi Tanaman (Ha / m2)")
        self.root.geometry("680x640")
        self.root.resizable(False, False)

        self.hasil_teks_terakhir = ""
        self._bangun_antarmuka()

    def _bangun_antarmuka(self):
        frame_header = tk.Frame(self.root, padx=16, pady=12)
        frame_header.pack(fill="x")

        tk.Label(
            frame_header,
            text="Kalkulator Populasi Tanaman",
            font=("Segoe UI", 16, "bold"),
            anchor="w",
        ).pack(fill="x")
        tk.Label(
            frame_header,
            text="Hitung estimasi populasi per hektar dan total luasan berdasarkan jarak tanam.",
            font=("Segoe UI", 9),
            fg="#555555",
            anchor="w",
        ).pack(fill="x")

        frame_input = tk.LabelFrame(
            self.root, text="Parameter Lahan & Jarak Tanam", padx=14, pady=10
        )
        frame_input.pack(fill="x", padx=16, pady=(4, 10))

        tk.Label(frame_input, text="Nama Komoditas / Blok:").grid(
            row=0, column=0, sticky="w", pady=5
        )
        self.entry_komoditas = tk.Entry(frame_input, width=28)
        self.entry_komoditas.insert(0, "Tanaman Utama")
        self.entry_komoditas.grid(row=0, column=1, sticky="w", padx=6, pady=5)

        tk.Label(frame_input, text="Luas Lahan:").grid(
            row=1, column=0, sticky="w", pady=5
        )
        frame_luas = tk.Frame(frame_input)
        frame_luas.grid(row=1, column=1, columnspan=2, sticky="w", padx=6, pady=5)

        self.entry_luas = tk.Entry(frame_luas, width=16)
        self.entry_luas.insert(0, "1.0")
        self.entry_luas.pack(side="left")

        self.var_satuan_luas = tk.StringVar(value="ha")
        tk.Radiobutton(
            frame_luas, text="Hektar (ha)", variable=self.var_satuan_luas, value="ha"
        ).pack(side="left", padx=(10, 6))
        tk.Radiobutton(
            frame_luas, text="Meter persegi (m2)", variable=self.var_satuan_luas, value="m2"
        ).pack(side="left")

        tk.Label(frame_input, text="Jarak Tanam (Antar Baris):").grid(
            row=2, column=0, sticky="w", pady=5
        )
        self.entry_jarak_1 = tk.Entry(frame_input, width=16)
        self.entry_jarak_1.insert(0, "80")
        self.entry_jarak_1.grid(row=2, column=1, sticky="w", padx=6, pady=5)

        tk.Label(frame_input, text="Jarak Tanam (Dalam Baris):").grid(
            row=3, column=0, sticky="w", pady=5
        )
        self.entry_jarak_2 = tk.Entry(frame_input, width=16)
        self.entry_jarak_2.insert(0, "40")
        self.entry_jarak_2.grid(row=3, column=1, sticky="w", padx=6, pady=5)

        frame_satuan_jt = tk.Frame(frame_input)
        frame_satuan_jt.grid(row=2, column=2, rowspan=2, sticky="w", padx=6)
        tk.Label(frame_satuan_jt, text="Satuan Jarak:").pack(anchor="w")
        self.var_satuan_jt = tk.StringVar(value="cm")
        tk.Radiobutton(
            frame_satuan_jt, text="cm", variable=self.var_satuan_jt, value="cm"
        ).pack(anchor="w")
        tk.Radiobutton(
            frame_satuan_jt, text="m", variable=self.var_satuan_jt, value="m"
        ).pack(anchor="w")

        tk.Label(frame_input, text="Tanaman per Lubang Tanam:").grid(
            row=4, column=0, sticky="w", pady=5
        )
        self.entry_per_lubang = tk.Entry(frame_input, width=16)
        self.entry_per_lubang.insert(0, "1")
        self.entry_per_lubang.grid(row=4, column=1, sticky="w", padx=6, pady=5)

        tk.Label(frame_input, text="Faktor Koreksi / Pengurangan (%):").grid(
            row=5, column=0, sticky="w", pady=5
        )
        self.entry_koreksi = tk.Entry(frame_input, width=16)
        self.entry_koreksi.insert(0, "0")
        self.entry_koreksi.grid(row=5, column=1, sticky="w", padx=6, pady=5)
        tk.Label(
            frame_input,
            text="(misal: 10 untuk jalan/saluran/sulam)",
            font=("Segoe UI", 8),
            fg="#666666",
        ).grid(row=5, column=2, sticky="w", padx=4)

        frame_tombol = tk.Frame(self.root, padx=16, pady=4)
        frame_tombol.pack(fill="x")

        tk.Button(
            frame_tombol,
            text="Hitung Populasi",
            command=self.hitung_populasi,
            bg="#1f6feb",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            padx=14,
            pady=6,
        ).pack(side="left", padx=(0, 8))

        tk.Button(
            frame_tombol,
            text="Simpan Hasil (.txt)",
            command=self.simpan_hasil,
            padx=12,
            pady=6,
        ).pack(side="left", padx=(0, 8))

        tk.Button(
            frame_tombol,
            text="Reset",
            command=self.reset_form,
            padx=12,
            pady=6,
        ).pack(side="left")

        frame_output = tk.LabelFrame(
            self.root, text="Ringkasan Hasil Perhitungan", padx=12, pady=8
        )
        frame_output.pack(fill="both", expand=True, padx=16, pady=(6, 16))

        self.text_output = tk.Text(
            frame_output, font=("Consolas", 10), wrap="word", state="disabled"
        )
        self.text_output.pack(fill="both", expand=True)

    def _parse_angka_positif(self, raw_value: str, nama_field: str, boleh_nol: bool = False) -> float:
        bersih = raw_value.strip().replace(",", ".")
        if not bersih:
            raise ValueError(f"{nama_field} tidak boleh kosong.")
        nilai = float(bersih)
        if boleh_nol:
            if nilai < 0:
                raise ValueError(f"{nama_field} tidak boleh bernilai negatif.")
        else:
            if nilai <= 0:
                raise ValueError(f"{nama_field} harus lebih besar dari 0.")
        return nilai

    def hitung_populasi(self):
        try:
            komoditas = self.entry_komoditas.get().strip() or "Tanaman Utama"
            luas_input = self._parse_angka_positif(self.entry_luas.get(), "Luas lahan")
            jarak_1_input = self._parse_angka_positif(
                self.entry_jarak_1.get(), "Jarak tanam antar baris"
            )
            jarak_2_input = self._parse_angka_positif(
                self.entry_jarak_2.get(), "Jarak tanam dalam baris"
            )
            per_lubang = self._parse_angka_positif(
                self.entry_per_lubang.get(), "Tanaman per lubang tanam"
            )
            koreksi_persen = self._parse_angka_positif(
                self.entry_koreksi.get(), "Faktor koreksi (%)", boleh_nol=True
            )

            if koreksi_persen >= 100:
                raise ValueError("Faktor koreksi (%) harus kurang dari 100%.")

            if self.var_satuan_luas.get() == "ha":
                luas_ha = luas_input
                luas_m2 = luas_input * 10000.0
            else:
                luas_m2 = luas_input
                luas_ha = luas_input / 10000.0

            if self.var_satuan_jt.get() == "cm":
                j1_m = jarak_1_input / 100.0
                j2_m = jarak_2_input / 100.0
            else:
                j1_m = jarak_1_input
                j2_m = jarak_2_input

            luas_per_rumpun_m2 = j1_m * j2_m
            faktor_efektif = 1.0 - (koreksi_persen / 100.0)

            pop_per_m2_kotor = (1.0 / luas_per_rumpun_m2) * per_lubang
            pop_per_ha_kotor = pop_per_m2_kotor * 10000.0
            pop_total_kotor = pop_per_m2_kotor * luas_m2

            pop_per_m2_efektif = pop_per_m2_kotor * faktor_efektif
            pop_per_ha_efektif = pop_per_ha_kotor * faktor_efektif
            pop_total_efektif = pop_total_kotor * faktor_efektif

            waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            laporan = (
                f"Waktu Hitung   : {waktu}\n"
                f"Komoditas/Blok : {komoditas}\n"
                f"------------------------------------------------------------\n"
                f"Luas Lahan     : {luas_ha:,.4f} ha  ({luas_m2:,.2f} m2)\n"
                f"Jarak Tanam    : {j1_m:.2f} m x {j2_m:.2f} m  "
                f"(luas/titik = {luas_per_rumpun_m2:.4f} m2)\n"
                f"Tanaman/Lubang : {per_lubang:g}   |   Koreksi: {koreksi_persen:g}%\n"
                f"------------------------------------------------------------\n"
                f"[POPULASI TEORETIS / TANPA KOREKSI]\n"
                f"  - Per m2       : {pop_per_m2_kotor:,.2f} tanaman/m2\n"
                f"  - Per Hektar   : {pop_per_ha_kotor:,.0f} tanaman/ha\n"
                f"  - Total Luasan : {pop_total_kotor:,.0f} tanaman\n\n"
                f"[POPULASI EFEKTIF / SETELAH KOREKSI {koreksi_persen:g}%]\n"
                f"  - Per m2       : {pop_per_m2_efektif:,.2f} tanaman/m2\n"
                f"  - Per Hektar   : {pop_per_ha_efektif:,.0f} tanaman/ha\n"
                f"  - Total Luasan : {pop_total_efektif:,.0f} tanaman\n"
            )

            self.hasil_teks_terakhir = laporan
            self._tampilkan_output(laporan)

        except ValueError as err:
            messagebox.showwarning("Input Kurang Tepat", str(err))
        except Exception as err:
            messagebox.showerror("Terjadi Kesalahan", f"Detail error: {err}")

    def _tampilkan_output(self, teks: str):
        self.text_output.config(state="normal")
        self.text_output.delete("1.0", tk.END)
        self.text_output.insert(tk.END, teks)
        self.text_output.config(state="disabled")

    def simpan_hasil(self):
        if not self.hasil_teks_terakhir:
            messagebox.showinfo(
                "Belum Ada Hasil", "Klik \x27Hitung Populasi\x27 terlebih dahulu sebelum menyimpan."
            )
            return

        path_file = filedialog.asksaveasfilename(
            title="Simpan Hasil Perhitungan Populasi",
            defaultextension=".txt",
            filetypes=[("Text File (*.txt)", "*.txt"), ("All Files (*.*)", "*.*")],
        )
        if path_file:
            with open(path_file, "w", encoding="utf-8") as f:
                f.write(self.hasil_teks_terakhir)
            messagebox.showinfo("Berhasil", f"Hasil tersimpan di:\n{path_file}")

    def reset_form(self):
        self.entry_komoditas.delete(0, tk.END)
        self.entry_komoditas.insert(0, "Tanaman Utama")

        self.entry_luas.delete(0, tk.END)
        self.entry_luas.insert(0, "1.0")
        self.var_satuan_luas.set("ha")

        self.entry_jarak_1.delete(0, tk.END)
        self.entry_jarak_1.insert(0, "80")

        self.entry_jarak_2.delete(0, tk.END)
        self.entry_jarak_2.insert(0, "40")
        self.var_satuan_jt.set("cm")

        self.entry_per_lubang.delete(0, tk.END)
        self.entry_per_lubang.insert(0, "1")

        self.entry_koreksi.delete(0, tk.END)
        self.entry_koreksi.insert(0, "0")

        self.hasil_teks_terakhir = ""
        self._tampilkan_output("")


if __name__ == "__main__":
    root = tk.Tk()
    app = AplikasiPopulasiTanaman(root)
    root.mainloop()
