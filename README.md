# Automated Parking Lot System

This module provides a simple `ParkingLot` implementation with a limited capacity and vehicle objects (`Car`, `Bike`).

Features:
- `park_vehicle(vehicle)` assigns the nearest empty slot (lowest slot number).
- `remove_vehicle(slot_id)` removes the vehicle and calculates the fee at $2/hour (rounded up).
- `remove_vehicle_by_license(license_plate)` removes by license plate.
- Raises `ParkingFullError` when trying to park while the lot is full.
- `status()` returns current occupancy information.

Quick run (PowerShell / Command Prompt):

```powershell
cd C:\Heckathiyon\Intermediate_Level
python parking_lot.py
```

The demo will park a few vehicles, simulate elapsed time for one, and print fees and statuses.

If you'd like unit tests or an expanded CLI interface, tell me and I will add them.

Streamlit frontend
-------------------

There's also a Streamlit frontend at `parking_lot_streamlit.py`.

Install Streamlit and run:

```powershell
# activate your venv first
pip install streamlit
streamlit run parking_lot_streamlit.py
```

The Streamlit UI allows parking into specific slots by clicking slot buttons, parking to the nearest free slot, removing by license, and downloading the session log.
