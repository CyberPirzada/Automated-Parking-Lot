from datetime import datetime, timedelta
import math


class ParkingFullError(Exception):
    pass


class Vehicle:
    def __init__(self, license_plate: str):
        self.license_plate = license_plate

    def __repr__(self):
        return f"{self.__class__.__name__}({self.license_plate})"


class Car(Vehicle):
    pass


class Bike(Vehicle):
    pass


class ParkingLot:
    def __init__(self, capacity: int = 5):
        self.capacity = int(capacity)
        # slots: slot_id -> None | { 'vehicle': Vehicle, 'entry': datetime }
        self.slots = {i: None for i in range(1, self.capacity + 1)}

    def park_vehicle(self, vehicle: Vehicle) -> int:
        """Assign the nearest (lowest-numbered) empty slot to the vehicle.

        Returns the slot id. Raises ParkingFullError if no slots free.
        """
        for slot_id in range(1, self.capacity + 1):
            if self.slots[slot_id] is None:
                self.slots[slot_id] = {"vehicle": vehicle, "entry": datetime.now()}
                return slot_id
        raise ParkingFullError("Parking lot is full")

    def remove_vehicle(self, slot_id: int) -> dict:
        """Remove vehicle from slot_id and return a dict with vehicle, hours, fee.

        Fee is calculated at $2/hour, rounded up to the next whole hour.
        """
        if slot_id not in self.slots:
            raise KeyError(f"Slot {slot_id} does not exist")
        record = self.slots[slot_id]
        if record is None:
            raise ValueError(f"Slot {slot_id} is already empty")
        entry = record["entry"]
        now = datetime.now()
        elapsed = now - entry
        hours = math.ceil(elapsed.total_seconds() / 3600)
        fee = hours * 2
        vehicle = record["vehicle"]
        self.slots[slot_id] = None
        return {"vehicle": vehicle, "hours": hours, "fee": fee}

    def remove_vehicle_by_license(self, license_plate: str) -> dict:
        """Find vehicle by license and remove it. Returns same dict as remove_vehicle."""
        for slot_id, record in self.slots.items():
            if record and record["vehicle"].license_plate == license_plate:
                return self.remove_vehicle(slot_id)
        raise ValueError(f"Vehicle with license {license_plate} not found")

    def status(self) -> dict:
        """Return a snapshot dict of slot -> (occupied: bool, vehicle or None, entry time or None)"""
        out = {}
        for slot_id, record in self.slots.items():
            if record is None:
                out[slot_id] = {"occupied": False, "vehicle": None, "entry": None}
            else:
                out[slot_id] = {
                    "occupied": True,
                    "vehicle": record["vehicle"],
                    "entry": record["entry"],
                }
        return out

    def find_first_free(self) -> int | None:
        for slot_id in range(1, self.capacity + 1):
            if self.slots[slot_id] is None:
                return slot_id
        return None

    def __repr__(self):
        s = [f"ParkingLot(capacity={self.capacity})"]
        for slot_id in range(1, self.capacity + 1):
            rec = self.slots[slot_id]
            if rec is None:
                s.append(f"{slot_id}: Empty")
            else:
                v = rec['vehicle']
                t = rec['entry'].strftime('%H:%M:%S')
                s.append(f"{slot_id}: {v} @ {t}")
        return '\n'.join(s)


def _demo():
    print("Demo: ParkingLot with capacity 5")
    lot = ParkingLot(5)

    # Park a few vehicles
    v1 = Car('CAR-001')
    v2 = Bike('BIKE-01')
    v3 = Car('CAR-002')

    s1 = lot.park_vehicle(v1)
    print(f"Parked {v1} in slot {s1}")
    s2 = lot.park_vehicle(v2)
    print(f"Parked {v2} in slot {s2}")
    s3 = lot.park_vehicle(v3)
    print(f"Parked {v3} in slot {s3}")

    # simulate v1 parked 3.5 hours ago for fee demo
    lot.slots[s1]['entry'] = datetime.now() - timedelta(hours=3, minutes=30)

    print('\nCurrent status:')
    print(lot)

    # Remove vehicle by slot
    res = lot.remove_vehicle(s1)
    print(f"\nRemoved from slot {s1}: {res['vehicle']}, hours={res['hours']}, fee=${res['fee']}")

    # Remove by license
    res2 = lot.remove_vehicle_by_license('BIKE-01')
    print(f"Removed BIKE-01: hours={res2['hours']}, fee=${res2['fee']}")

    print('\nFinal status:')
    print(lot)


if __name__ == '__main__':
    _demo()
