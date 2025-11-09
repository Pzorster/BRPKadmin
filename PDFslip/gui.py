import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from tkcalendar import DateEntry
from datetime import date
from processing import JSON_import, JSON_export, PDF_generator

class PayslipApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Lønnslipp PDF")
        self.root.geometry("800x600")

        personell_path = filedialog.askopenfilename(
            title="Select personell file",
            initialdir="./data",
            filetypes=[("JSON files", "*.json")])
        if not personell_path:
            root.destroy()
            return
        
        info_path = filedialog.askopenfilename(
            title="Select information file",
            initialdir="./data",
            filetypes=[("JSON files", "*.json")])
        if not info_path:
            root.destroy()
            return
        
        self.personell_file = JSON_import(personell_path)
        self.information_file = JSON_import(info_path)
        self.current_index = 0

        self.build_gui()
        
    def build_gui(self):
        self.build_overview_page()
        self.build_edit_page()
        self.page2.pack_forget()

        for person in self.personell_file['personell']:
            self.listbox.insert(tk.END, f"{person['name']} {person['lastName']}")

    def build_overview_page(self):
        self.page1 = tk.Frame(self.root)
        self.page1.pack(fill="both", expand=True)

        self.listbox = tk.Listbox(self.page1)
        self.listbox.pack(padx=20, pady=20, fill="both", expand=True)
        self.listbox.bind('<Double-Button-1>', self.on_person_select)

        button_frame = tk.Frame(self.page1)
        button_frame.pack(pady=10)

        tk.Button(button_frame, text="Export JSON", command=self.export_JSON).pack(side="left", padx=5)
        tk.Button(button_frame, text="Export all PDF", command=self.export_all_PDF).pack(side="left", padx=5)
        tk.Button(button_frame, text="Start", command=self.start_processing).pack(side="left", padx=5)
        tk.Button(button_frame, text="Clean JSON", comman=self.clean_JSON).pack(side="left", padx=5)

    def build_edit_page(self):
        self.page2 = tk.Frame(self.root)

        info_frame = tk.Frame(self.page2)
        info_frame.pack(pady=10, fill="x")

        self.name_label = tk.Label(info_frame, text="", font=('Arial', 12, 'bold'))
        self.name_label.pack(side="left", padx=10)
        
        self.birth_label = tk.Label(info_frame, text="", font=('Arial', 12, 'bold'))
        self.birth_label.pack(side="left", padx=10)
        
        self.konto_label = tk.Label(info_frame, text="", font=('Arial', 12, 'bold'))
        self.konto_label.pack(side="left", padx=10)

        self.work_frame = tk.Frame(self.page2)
        self.work_frame.pack(pady=10, fill="both", expand=True, padx=20)

        tk.Label(self.work_frame, text="Rolle").grid(row=0, column=0, padx=5, pady=5)
        tk.Label(self.work_frame, text="Sted").grid(row=0, column=1, padx=5, pady=5)
        tk.Label(self.work_frame, text="Gruppe").grid(row=0, column=2, padx=5, pady=5)
        tk.Label(self.work_frame, text="Sats").grid(row=0, column=3, padx=5, pady=5)
        tk.Label(self.work_frame, text="Fra").grid(row=0, column=4, padx=5, pady=5)
        tk.Label(self.work_frame, text="Til").grid(row=0, column=5, padx=5, pady=5)
        tk.Label(self.work_frame, text="Timer").grid(row=0, column=6, padx=5, pady=5)
        tk.Label(self.work_frame, text="Lønn").grid(row=0, column=7, padx=5, pady=5)
        
        self.work_rows = []
        self.next_row = 1 
        
        self.add_row_button = tk.Button(self.work_frame, text="+ Add Work Entry", command=self.add_work_row)
        self.add_row_button.grid(row=1, column=0, padx=5, pady=5)

        totals_frame = tk.Frame(self.page2)
        totals_frame.pack(pady=10, fill="x", padx=20)

        # Current payment totals
        self.utbetalt_label = tk.Label(totals_frame, text="0 kr")
        self.utbetalt_label.pack(side="right", padx=5)
        tk.Label(totals_frame, text="Utbetalt:", font=('Arial', 10, 'bold')).pack(side="right", padx=5)

        self.skatt_entry = tk.Entry(totals_frame, width=10)  # Changed to Entry
        self.skatt_entry.pack(side="right", padx=5)
        self.skatt_entry.bind('<KeyRelease>', lambda e: self.update_totals())  # Auto-update on change
        tk.Label(totals_frame, text="Skattetrekk:", font=('Arial', 10, 'bold')).pack(side="right", padx=5)

        self.total_label = tk.Label(totals_frame, text="0 kr")
        self.total_label.pack(side="right", padx=5)
        tk.Label(totals_frame, text="Total:", font=('Arial', 10, 'bold')).pack(side="right", padx=5)

        # Year totals
        totals_ar_frame = tk.Frame(self.page2)
        totals_ar_frame.pack(pady=10, fill="x", padx=20)

        self.utbetalt_ar_label = tk.Label(totals_ar_frame, text="0 kr")
        self.utbetalt_ar_label.pack(side="right", padx=5)
        tk.Label(totals_ar_frame, text="Utbetalt:", font=('Arial', 10, 'bold')).pack(side="right", padx=5)

        self.skatt_ar_label = tk.Label(totals_ar_frame, text="0 kr")
        self.skatt_ar_label.pack(side="right", padx=5)
        tk.Label(totals_ar_frame, text="Skattetrekk:", font=('Arial', 10, 'bold')).pack(side="right", padx=5)

        self.total_ar_label = tk.Label(totals_ar_frame, text="0 kr")
        self.total_ar_label.pack(side="right", padx=5)
        tk.Label(totals_ar_frame, text="Total:", font=('Arial', 10, 'bold')).pack(side="right", padx=5)

        tk.Label(totals_ar_frame, text="Hittil i år:", font=('Arial', 10, 'bold')).pack(side="right", padx=15)
            
        button_frame = tk.Frame(self.page2)
        button_frame.pack(pady=10)

        tk.Button(button_frame, text="Next", command=self.next_person).pack(side="left", padx=5)
        tk.Button(button_frame, text="Back", command=self.back_person).pack(side="left", padx=5)
        tk.Button(button_frame, text="Export PDF", command=self.make_PDF).pack(side="left", padx=5)
        tk.Button(button_frame, text="Finish", command=self.back_to_overview).pack(side="left", padx=5)

    def on_person_select(self, event):
        selection = self.listbox.curselection()
        if selection:
            self.current_index = selection[0]
            self.load_person(self.current_index)
            self.page1.pack_forget()
            self.page2.pack(fill="both", expand=True)

    def export_JSON(self):
        export_path = filedialog.asksaveasfilename(
            title="Select Export location",
            initialdir="./data",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if export_path:
            JSON_export(self.personell_file, export_path)
            messagebox.showinfo("Success", "JSON Exported.")

    def export_all_PDF(self):
        for person in self.personell_file['personell']:
            PDF_generator(person)
        messagebox.showinfo("Succcess", f"Exported {len(self.personell_file['personell'])} PDFs.")

    def start_processing(self):
        self.current_index = 0
        self.load_person(self.current_index)
        self.page1.pack_forget()
        self.page2.pack(fill="both", expand=True)

    def clean_JSON(self):
        optional_keys = ["bruttoLonnDag", "skattDag", "datoUtbetalt", "arbeid"]
        for person in self.personell_file['personell']:
            for key in optional_keys:
                if key in person:
                    del person[key]

        messagebox.showinfo("Previous work entries removed.")

    def add_work_row(self):

        rolle_options = [r['rolle'] for r in self.information_file['rolleAlternativer']]
        sted_options = [s['sted'] for s in self.information_file['stedAlternativer']]
        gruppe_options = [g['gruppe'] for g in self.information_file['gruppeAlternativer']]
        sats_options = [s['sats'] for s in self.information_file['satsAlternativer']]
    
        row_widgets = {
        'rolle': ttk.Combobox(self.work_frame, width=14, values=rolle_options),
        'sted': ttk.Combobox(self.work_frame, width=14, values=sted_options),
        'gruppe': ttk.Combobox(self.work_frame, width=18, values=gruppe_options),
        'sats': ttk.Combobox(self.work_frame, width=4, values=sats_options),
        'periodeFra': DateEntry(self.work_frame, width=10, date_pattern='yyyy-mm-dd'),
        'periodeTil': DateEntry(self.work_frame, width=10, date_pattern='yyyy-mm-dd'),
        'timer': tk.Entry(self.work_frame, width=5),
        'lønn': tk.Entry(self.work_frame, width=6)
    }
        
        col = 0
        for widget in row_widgets.values():
            widget.grid(row=self.next_row, column=col, padx=5, pady=2)
            col += 1
        
        row_widgets['timer'].bind('<KeyRelease>', lambda e: self.calculate_row(row_widgets))
        row_widgets['sats'].bind('<<ComboboxSelected>>', lambda e: self.calculate_row(row_widgets))

        self.work_rows.append(row_widgets)
        self.next_row += 1

        self.add_row_button.grid(row=self.next_row, column=0, padx=5, pady=5)

    def calculate_row(self, row_widgets):
        try:
            timer = float(row_widgets['timer'].get() or 0)
            sats = float(row_widgets['sats'].get() or 0)
            lonn = timer * sats
            
            row_widgets['lønn'].delete(0, tk.END)
            row_widgets['lønn'].insert(0, str(int(lonn)))
            
            self.update_totals()
        except ValueError:
            pass

    def update_totals(self):
        total_brutto = 0
        for row in self.work_rows:
            try:
                lonn = float(row['lønn'].get() or 0)
                total_brutto += lonn
            except ValueError:
                pass
        
        try:
            skatt_dag = float(self.skatt_entry.get() or 0)
        except ValueError:
            skatt_dag = 0
        
        utbetalt_dag = total_brutto - skatt_dag
        
        self.total_label.config(text=f"{int(total_brutto)} kr")
        self.utbetalt_label.config(text=f"{int(utbetalt_dag)} kr")

        person = self.personell_file['personell'][self.current_index]
        total_ar = person.get('bruttoLonnAr', 0) + total_brutto
        skatt_ar = person.get('skattAr', 0) + skatt_dag
        utbetalt_ar = total_ar - skatt_ar
        
        self.total_ar_label.config(text=f"{int(total_ar)} kr")
        self.skatt_ar_label.config(text=f"{int(skatt_ar)} kr")
        self.utbetalt_ar_label.config(text=f"{int(utbetalt_ar)} kr")

    def next_person(self):
        self.save_person()
        self.current_index += 1
        if self.current_index >= len(self.personell_file['personell']):
            self.current_index = 0
            self.page2.pack_forget()
            self.page1.pack(fill="both", expand=True)
        else:
            self.load_person(self.current_index)

    def back_person(self):
        self.save_person()
        self.current_index -= 1
        if self.current_index < 0:
            self.current_index = 0  # Don't go below 0
        self.load_person(self.current_index)

    def make_PDF(self):
        self.save_person()
        person = self.personell_file['personell'][self.current_index]
        PDF_generator(person)
    
    def back_to_overview(self):
        self.save_person()
        self.page2.forget()
        self.page1.pack(fill="both", expand=True)

    def load_person(self, index):
        person = self.personell_file['personell'][index]
        today = date.today().isoformat()

        # Update labels
        self.name_label.config(text=f"{person['name']} {person['lastName']}")
        self.birth_label.config(text=person['dateOfBirth'])
        self.konto_label.config(text=person['konto'])
        
        # Clear existing work rows
        for row in self.work_rows:
            for widget in row.values():
                widget.destroy()
        self.work_rows = []
        self.next_row = 1
        
        # Load existing work entries if they exist
        if 'arbeid' in person:
            for work_entry in person['arbeid']:
                self.add_work_row()
                # Populate the row with existing data
                last_row = self.work_rows[-1]
                last_row['rolle'].set(work_entry['rolle'])
                last_row['sted'].set(work_entry['sted'])
                last_row['gruppe'].set(work_entry['gruppe'])
                last_row['sats'].set(work_entry['sats'])
                last_row['periodeFra'].set_date(work_entry['periodeFra'])
                last_row['periodeTil'].set_date(work_entry['periodeTil'])
                last_row['timer'].insert(0, str(work_entry['timer']))
                last_row['lønn'].insert(0, str(work_entry['timer'] * work_entry['sats']))
        
        # Load tax amount if exists
        self.skatt_entry.delete(0, tk.END)
        if 'skattDag' in person:
            self.skatt_entry.insert(0, str(person['skattDag']))
        
        # Update totals
        self.update_totals()
        
        # Reset button position
        self.add_row_button.grid(row=self.next_row, column=0, padx=5, pady=10)

    def save_person(self):
        person = self.personell_file['personell'][self.current_index]
        
        # Collect work entries from all rows
        arbeid = []
        for row in self.work_rows:
            try:
                work_entry = {
                    'rolle': row['rolle'].get(),
                    'sted': row['sted'].get(),
                    'gruppe': row['gruppe'].get(),
                    'sats': int(row['sats'].get()),
                    'periodeFra': row['periodeFra'].get(),
                    'periodeTil': row['periodeTil'].get(),
                    'timer': float(row['timer'].get()),
                }
                # Only add if row has actual data
                if all([work_entry['rolle'], work_entry['sted'], work_entry['gruppe'], 
                        work_entry['sats'], work_entry['timer']]):
                    arbeid.append(work_entry)
            except (ValueError, tk.TclError):
                pass  # Skip invalid rows
        
        # Calculate totals
        brutto_dag = sum(w['timer'] * w['sats'] for w in arbeid)
        skatt_dag = float(self.skatt_entry.get() or 0)
        
        # Save to person object
        person['arbeid'] = arbeid
        person['bruttoLonnDag'] = int(brutto_dag)
        person['skattDag'] = int(skatt_dag)
        person['datoUtbetalt'] = date.today().isoformat()

if __name__ == "__main__":
    root = tk.Tk()
    app = PayslipApp(root)
    root.mainloop()