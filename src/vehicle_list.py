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

    def __iter__(self):
        current = self.head
        while current is not None:
            yield current
            current = current.next

    def insert(self, vehicle_id, location, routine_capable, emergency_capable):
        new_vehicle = Vehicle(vehicle_id, location, routine_capable, emergency_capable)

        if self.head is None:
            self.head=new_vehicle
            return True

        current = self.head

        while current is not None:
            if current.vehicle_id == vehicle_id:
                return False

            if current.next is None:
                current.next=new_vehicle
                return True
            
            current = current.next

    def find(self, vehicle_id):
        current = self.head
        while current is not None:
            if current.vehicle_id == vehicle_id:
                return current
            current = current.next
        return None

    def update(self, vehicle_id, new_status):
        if new_status not in ["available", "busy"]:
            return False
        current = self.head
        while current is not None:
            if current.vehicle_id == vehicle_id:
                current.status = new_status
                return True
            current = current.next
        return False

    def delete(self, vehicle_id):
        if self.head is None:
            return False
        if self.head.vehicle_id==vehicle_id:
            if self.head.status=="busy":
                return False
            self.head=self.head.next
            return True
        
        previous = self.head
        current = self.head.next

        while current is not None:
            if current.vehicle_id == vehicle_id:
                if current.status=="busy":
                    return False
                previous.next=current.next
                return True
            previous=current
            current = current.next
        return False

    def display(self):
        current = self.head
        if current is None:
            print("No vehicle exists")
            return

        while current is not None:
            print("Vehicle ID:", current.vehicle_id)
            print("Location:", current.location)
            print("Routine capability:", current.routine_capable)
            print("Emergency capability:", current.emergency_capable)
            print("Status:", current.status)
            current=current.next
