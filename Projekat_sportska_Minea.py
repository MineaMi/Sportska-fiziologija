import tkinter as tk
from tkinter import filedialog, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import os
from edfio import read_edf  # za čitanje EDF fajlova


# Parsiranje EDF fajla
def parsiraj_edf(putanja):
    fajl = read_edf(putanja)
    nazivi_kanala = list(fajl.labels)
    podaci = {signal.label: signal.data.tolist() for signal in fajl.signals}
    return nazivi_kanala, podaci


# Parsiranje CSV fajla
def parsiraj_csv(putanja):
    with open(putanja, "r") as f:
        linije = f.readlines()

    zaglavlje = linije[0].strip().split(",")
    podaci = [linija.strip().split(",") for linija in linije[1:]]

    parsirano = {kolona: [] for kolona in zaglavlje}
    for red in podaci:
        for i, kolona in enumerate(zaglavlje):
            try:
                parsirano[kolona].append(float(red[i]))
            except ValueError:
                parsirano[kolona].append(red[i])
    return zaglavlje, parsirano


# GUI aplikacija
class Aplikacija:
    def __init__(self, koren):
        self.root = koren
        self.root.title("Pregled Signala (CSV/EDF)")

        self.putanja_fajla = None
        self.zaglavlje = []
        self.podaci = {}
        self.izbor_prom = {}

        # Dugme za učitavanje
        self.dugme_ucitaj = tk.Button(
            koren, text="UČITAJ FAJL", width=30, command=self.ucitaj_fajl,
            bg="tan", fg="black"
        )
        self.dugme_ucitaj.pack(pady=10)

        # Dugme za prikaz
        self.dugme_prikazi = tk.Button(
            koren, text="PRIKAŽI SIGNALE", width=30, command=self.prikazi_izabrane,
            bg="wheat", fg="black"
        )
        self.dugme_prikazi.pack(pady=5)

        # Dugme za čuvanje
        self.dugme_sacuvaj = tk.Button(
            koren, text="SAČUVAJ U CSV", width=30, command=self.sacuvaj_izabrane,
            bg="bisque", fg="black"
        )
        self.dugme_sacuvaj.pack(pady=5)

        # Okvir za listu signala
        self.okvir_signali = tk.LabelFrame(koren, text="Dostupni signali")
        self.okvir_signali.pack(padx=10, pady=10, fill="both")

        # Okvir za grafikon
        self.okvir_grafikon = tk.Frame(koren)
        self.okvir_grafikon.pack(padx=10, pady=10, fill="both", expand=True)

        # Matplotlib figura unutar Tkinter-a
        self.figura, self.osa = plt.subplots(figsize=(6, 4))
        self.platno = FigureCanvasTkAgg(self.figura, master=self.okvir_grafikon)
        self.platno.get_tk_widget().pack(fill="both", expand=True)

    def ucitaj_fajl(self):
        self.putanja_fajla = filedialog.askopenfilename(filetypes=[("Fajlovi koji su podržani", "*.csv *.edf")])
        if not self.putanja_fajla:
            return

        ekstenzija = os.path.splitext(self.putanja_fajla)[1].lower()

        try:
            if ekstenzija == ".csv":
                self.zaglavlje, self.podaci = parsiraj_csv(self.putanja_fajla)
            elif ekstenzija == ".edf":
                self.zaglavlje, self.podaci = parsiraj_edf(self.putanja_fajla)
            else:
                messagebox.showerror("Greška", "Ovaj format fajla nije podržan!")
                return
        except Exception as e:
            messagebox.showerror("Greška pri čitanju", str(e))
            return

        # Prikaz checkbutton-a za signale
        for widget in self.okvir_signali.winfo_children():
            widget.destroy()
        self.izbor_prom = {}
        for naziv in self.zaglavlje:
            promenljiva = tk.BooleanVar()
            dugme = tk.Checkbutton(self.okvir_signali, text=naziv, variable=promenljiva)
            dugme.pack(anchor="w")
            self.izbor_prom[naziv] = promenljiva

    def prikazi_izabrane(self):
        izabrani = [naziv for naziv, promenljiva in self.izbor_prom.items() if promenljiva.get()]
        if not izabrani:
            messagebox.showwarning("Upozorenje", "Niste odabrali nijedan signal! Molimo odaberite signal.")
            return

        # Očisti stari grafikon
        self.osa.clear()

        # Iscrtaj nove signale
        for signal in izabrani:
            self.osa.plot(self.podaci[signal], label=signal)

        self.osa.set_title("Odabrani signali")
        self.osa.set_xlabel("Vreme (s)")
        self.osa.set_ylabel("Amplituda (A)")
        self.osa.legend()
        self.osa.grid(True)

        # Osveži platno u Tkinter prozoru
        self.platno.draw()

    def sacuvaj_izabrane(self):
        izabrani = [naziv for naziv, promenljiva in self.izbor_prom.items() if promenljiva.get()]
        if not izabrani:
            messagebox.showwarning("Upozorenje", "Niste odabrali nijedan signal! Molimo odaberite signal.")
            return
        ime_fajla = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV fajl", "*.csv")])
        if ime_fajla:
            with open(ime_fajla, "w") as f:
                f.write(",".join(izabrani) + "\n")
                for i in range(len(self.podaci[izabrani[0]])):
                    red = []
                    for signal in izabrani:
                        red.append(str(self.podaci[signal][i]))
                    f.write(",".join(red) + "\n")
            messagebox.showinfo("Sačuvano", f"Podaci su sačuvani u {ime_fajla}")


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Signali (CSV/EDF)")
    root.configure(bg="lightblue")
    app = Aplikacija(root)
    root.mainloop()
