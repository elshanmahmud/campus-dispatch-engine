class Audit:
    def __init__(self, event_id, description, timestamp):
        self.event_id=event_id
        self.description=description
        self.timestamp=timestamp
        self.prev=None
        self.next=None

class AuditLog:
    def __init__(self):
        self.head=None
        self.tail=None
        