class Audit:
    def __init__(self, event_number, description):
        self.event_number=event_number
        self.description=description
        self.prev=None
        self.next=None

class AuditLog:
    def __init__(self):
        self.head=None
        self.tail=None
        self.event_counter=0

    def append(self, description):
        self.event_counter+=1
        new_event=Audit(self.event_counter, description)
        if self.head is None:
            self.head=new_event
            self.tail=new_event
        else:
            self.tail.next=new_event
            new_event.prev=self.tail
            self.tail=new_event
        return new_event.event_counter

    def display_log(self):
        current=self.head
        if current is None:
            print("Audit log is empty")
            return

        while current is not None:
            print("Event ", current.event_number, ": ", current.description)
            current=current.next