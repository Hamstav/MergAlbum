import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path

class MusicCombinerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Fusion Musicale - Sélection par cases à cocher")
        self.root.geometry("600x700")

        self.artist_path = None
        self.album_vars = {}  # Stocke les variables des cases à cocher {chemin: variable_tkinter}

        self.setup_ui()

    def setup_ui(self):
        main_frame = ttk.Frame(self.root, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # --- SECTION HAUT : SÉLECTION ARTISTE ---
        top_frame = ttk.Frame(main_frame)
        top_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(top_frame, text="1. Dossier Artiste :", font=("Arial", 10, "bold")).pack(side=tk.LEFT)
        ttk.Button(top_frame, text="Parcourir...", command=self.load_albums).pack(side=tk.LEFT, padx=10)
        
        self.lbl_artist = ttk.Label(main_frame, text="Aucun artiste sélectionné", foreground="gray")
        self.lbl_artist.pack(fill=tk.X, pady=(0, 10))

        # --- SECTION MILIEU : LISTE À COCHER AVEC SCROLLBAR ---
        ttk.Label(main_frame, text="2. Cochez les albums à combiner :").pack(anchor=tk.W)
        
        # Container pour la zone de défilement
        list_container = ttk.Frame(main_frame, relief="sunken", borderwidth=1)
        list_container.pack(fill=tk.BOTH, expand=True, pady=5)

        self.canvas = tk.Canvas(list_container, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(list_container, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = ttk.Frame(self.canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # --- SECTION BAS : LOGS ET ACTION ---
        self.log_text = tk.Text(main_frame, height=5, state='disabled', background="#f0f0f0", font=("Consolas", 9))
        self.log_text.pack(fill=tk.X, pady=10)

        self.run_btn = ttk.Button(main_frame, text="COMBINER DANS LE PREMIER DOSSIER COCHÉ", command=self.process_fusion)
        self.run_btn.pack(fill=tk.X, ipady=10)

    def log(self, message):
        self.log_text.config(state='normal')
        self.log_text.insert(tk.END, f"> {message}\n")
        self.log_text.see(tk.END)
        self.log_text.config(state='disabled')

    def load_albums(self):
        path = filedialog.askdirectory(title="Sélectionner le répertoire de l'artiste")
        if not path:
            return

        self.artist_path = Path(path)
        self.lbl_artist.config(text=str(self.artist_path), foreground="black")
        
        # Nettoyage de la liste précédente
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        self.album_vars.clear()

        # Récupération des sous-répertoires
        try:
            albums = sorted([d for d in self.artist_path.iterdir() if d.is_dir()])
            for album in albums:
                var = tk.BooleanVar()
                chk = ttk.Checkbutton(self.scrollable_frame, text=album.name, variable=var)
                chk.pack(anchor=tk.W, padx=5, pady=2)
                self.album_vars[album] = var
            
            self.log(f"{len(albums)} albums chargés.")
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de lire le dossier : {e}")

    def get_unique_path(self, dest_folder, filename):
        path = Path(dest_folder) / filename
        name, suffix = path.stem, path.suffix
        counter = 1
        while path.exists():
            path = Path(dest_folder) / f"{name}_{counter}{suffix}"
            counter += 1
        return path

    def process_fusion(self):
        # Récupérer les dossiers cochés
        selected = [path for path, var in self.album_vars.items() if var.get()]

        if len(selected) < 2:
            messagebox.showwarning("Attention", "Veuillez cocher au plus moins deux albums.")
            return

        dest = selected[0]
        sources = selected[1:]

        if not messagebox.askyesno("Confirmation", f"Voulez-vous déplacer les fichiers de {len(sources)} dossiers vers :\n{dest.name} ?"):
            return

        total_moved = 0
        self.log(f"Fusion vers : {dest.name}")

        for src in sources:
            try:
                for item in src.iterdir():
                    if item.is_file():
                        target = self.get_unique_path(dest, item.name)
                        shutil.move(str(item), str(target))
                        total_moved += 1
                
                # Supprimer le dossier source s'il est vide
                if not any(src.iterdir()):
                    src.rmdir()
                    self.log(f"Dossier vidé et supprimé : {src.name}")
            except Exception as e:
                self.log(f"Erreur avec {src.name} : {e}")

        self.log(f"Opération terminée : {total_moved} fichiers déplacés.")
        messagebox.showinfo("Succès", f"{total_moved} fichiers ont été regroupés dans {dest.name}")
        
        # Rafraîchir la liste après fusion
        self.load_albums()

if __name__ == "__main__":
    root = tk.Tk()
    app = MusicCombinerApp(root)
    root.mainloop()