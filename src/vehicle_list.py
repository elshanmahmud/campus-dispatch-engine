class Vehicle:
    def __init__(self, vehicle_id, location, routine_capable, emergency_capable):
        self.vehicle_id=vehicle_id
        self.location=location
        self.routine_capable=routine_capable
        self.emergency_capable=emergency_capable
        self.status="available"
        self.next=None

class VehicleList:
    def __init__(self):
        self.head=None

    def insert(self, vehicle_id, location, routine_capable, emergency_capable):
        new_vehicle = Vehicle(vehicle_id, location, routine_capable, emergency_capable)

        if self.head is None:
            self.head=new_vehicle
            return True

        current = self.head

        while current is not None:
            if current.vehicle_id == new_vehicle.vehicle_id:
                return False
            current = current.next

        current.next = new_vehicle
        return True

    def find(self, vehicle_id):
        current = self.head
        while current is not None:
            if current.vehicle_id == vehicle_id:
                return current
            current = current.next
        return None