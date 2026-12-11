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

    def append(self, event_id, description, timestamp):
        new_event=Audit(event_id, description, timestamp)
        if self.head is None:
            self.head=new_event
            self.tail=new_event
            return
        
        self.tail.next=new_event
        new_event.prev=self.tail
        self.tail=new_event