import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from parking_lot import ParkingLot, Car, Bike, ParkingFullError
from datetime import datetime


class ParkingGUI:
    def __init__(self, root, capacity=5):
        self.root = root
        self.root.title('Automated Parking Lot')
        self.lot = ParkingLot(capacity)
        self.slot_buttons = {}
        self.log = []

        # top controls
        ctrl = ttk.Frame(root, padding=8)
        ctrl.pack(fill='x')

        ttk.Label(ctrl, text='Vehicle type:').pack(side='left')
        self.vtype = tk.StringVar(value='Car')
        ttk.Combobox(ctrl, textvariable=self.vtype, values=['Car', 'Bike'], width=8, state='readonly').pack(side='left', padx=6)

        ttk.Label(ctrl, text='License:').pack(side='left')
        self.license_var = tk.StringVar()
        ttk.Entry(ctrl, textvariable=self.license_var, width=18).pack(side='left', padx=6)

        ttk.Button(ctrl, text='Park (nearest)', command=self.park_nearest).pack(side='left', padx=6)
        ttk.Button(ctrl, text='Remove by license', command=self.remove_by_license).pack(side='left', padx=6)
        ttk.Button(ctrl, text='Save Log', command=self.save_log).pack(side='right')

        # slots grid
        slots_frame = ttk.Frame(root, padding=10)
        slots_frame.pack(fill='both', expand=True)

        cols = min(5, capacity)
        for i in range(1, capacity + 1):
            r = (i - 1) // cols
            c = (i - 1) % cols
            b = tk.Button(slots_frame, text=f'Slot {i}', width=18, height=3, bg='#e6ffed', command=lambda i=i: self.slot_clicked(i))
            b.grid(row=r, column=c, padx=6, pady=6, sticky='nsew')
            self.slot_buttons[i] = b
            slots_frame.grid_columnconfigure(c, weight=1)

        # bottom: receipt/log
        self.logbox = tk.Text(root, height=8, font=('Courier', 10))
        self.logbox.pack(fill='x', padx=8, pady=(0, 8))

        self.update_slots()

    def slot_clicked(self, slot_id: int):
        rec = self.lot.slots[slot_id]
        if rec is None:
            # try park with current inputs
            self.park_into_slot(slot_id)
        else:
            # prompt to remove
            if messagebox.askyesno('Remove', f'Remove vehicle from slot {slot_id}?'):
                res = self.lot.remove_vehicle(slot_id)
                self.append_log(f"Removed {res['vehicle']} from slot {slot_id} — hours={res['hours']} fee=${res['fee']}")
                self.update_slots()

    def park_into_slot(self, slot_id: int):
        license_plate = self.license_var.get().strip()
        if not license_plate:
            messagebox.showerror('Input', 'Enter license plate')
            return
        v = Car(license_plate) if self.vtype.get() == 'Car' else Bike(license_plate)
        # assign to the specific slot by inserting directly into lot.slots
        if self.lot.slots[slot_id] is not None:
            messagebox.showerror('Occupied', f'Slot {slot_id} is occupied')
            return
        self.lot.slots[slot_id] = {'vehicle': v, 'entry': datetime.now()}
        self.append_log(f'Parked {v} in slot {slot_id}')
        self.update_slots()

    def park_nearest(self):
        license_plate = self.license_var.get().strip()
        if not license_plate:
            messagebox.showerror('Input', 'Enter license plate')
            return
        v = Car(license_plate) if self.vtype.get() == 'Car' else Bike(license_plate)
        try:
            slot = self.lot.park_vehicle(v)
            self.append_log(f'Parked {v} in slot {slot}')
            self.update_slots()
        except ParkingFullError:
            messagebox.showwarning('Full', 'Parking lot is full')

    def remove_by_license(self):
        license_plate = self.license_var.get().strip()
        if not license_plate:
            messagebox.showerror('Input', 'Enter license plate')
            return
        try:
            res = self.lot.remove_vehicle_by_license(license_plate)
            self.append_log(f"Removed {res['vehicle']} — hours={res['hours']} fee=${res['fee']}")
            self.update_slots()
        except ValueError as e:
            messagebox.showinfo('Not found', str(e))

    def update_slots(self):
        for slot_id, btn in self.slot_buttons.items():
            rec = self.lot.slots[slot_id]
            if rec is None:
                btn.config(text=f'Slot {slot_id}\n(Empty)', bg='#e6ffed')
            else:
                v = rec['vehicle']
                t = rec['entry'].strftime('%H:%M')
                btn.config(text=f'{slot_id}: {v.license_plate}\n{v.__class__.__name__} @ {t}', bg='#ffdede')

    def append_log(self, text: str):
        ts = datetime.now().strftime('%H:%M:%S')
        line = f'[{ts}] {text}\n'
        self.log.append(line)
        self.logbox.insert('end', line)
        self.logbox.see('end')

    def save_log(self):
        if not self.log:
            messagebox.showinfo('No log', 'Nothing to save')
            return
        fn = filedialog.asksaveasfilename(defaultextension='.txt', filetypes=[('Text', '*.txt')])
        if fn:
            with open(fn, 'w', encoding='utf-8') as f:
                f.writelines(self.log)
            messagebox.showinfo('Saved', f'Log saved to {fn}')


def main():
    root = tk.Tk()
    app = ParkingGUI(root, capacity=5)
    root.mainloop()


if __name__ == '__main__':
    main()
