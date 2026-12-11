class Request:
    def __init__(
        self,
        req_id,
        req_type,
        destination,
        arrival_seq,
        package_id=None,
        urgency=None,
        state="pending",
    ):
        if not req_id:
            raise ValueError("Missing request ID")
        if not destination:
            raise ValueError("Missing destination")
        if req_type not in ("routine", "emergency"):
            raise ValueError("Invalid request type")
        if state not in ("pending", "assigned", "completed", "cancelled"):
            raise ValueError("Invalid state")

        if req_type == "routine":
            if not package_id:
                raise ValueError("Routine request requires package_id")
            urgency = None
        else:
            if type(urgency) is not int or urgency < 1 or urgency > 5:
                raise ValueError("Emergency urgency must be 1 to 5")
            package_id = None

        self.req_id = req_id
        self.req_type = req_type
        self.destination = destination
        self.arrival_seq = arrival_seq
        self.state = state
        self.package_id = package_id
        self.urgency = urgency


class RequestManager:
    def __init__(self, existing_packages=None):
        self.packages = set(existing_packages) if existing_packages else set()
        self.requests = {}
        self.seq = 0

    def add_routine(self, req_id, destination, package_id):
        if req_id in self.requests:
            raise ValueError("Duplicate request ID")
        if package_id not in self.packages:
            raise ValueError("Unknown package ID")

        self.seq += 1
        req = Request(
            req_id=req_id,
            req_type="routine",
            destination=destination,
            arrival_seq=self.seq,
            package_id=package_id,
        )
        self.requests[req_id] = req
        return req

    def add_emergency(self, req_id, destination, urgency):
        if req_id in self.requests:
            raise ValueError("Duplicate request ID")

        self.seq += 1
        req = Request(
            req_id=req_id,
            req_type="emergency",
            destination=destination,
            arrival_seq=self.seq,
            urgency=urgency,
        )
        self.requests[req_id] = req
        return req
