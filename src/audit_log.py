class Audit:
    def __init__(self, event_number, description):
        self._event_number=event_number
        self._description=description
        self.prev=None
        self.next=None

    @property
    def event_number(self):
        return self._event_number

    @property
    def description(self):
        return self._description

class AuditLog:
    def __init__(self):
        self.head=None
        self.tail=None
        self.event_counter=0

    def append(self, description):
        if description is None or description == "":
            raise ValueError("description cannot be empty")
        
        self.event_counter+=1
        new_event=Audit(self.event_counter, description)

        if self.head is None:
            self.head=new_event
            self.tail=new_event
        else:
            self.tail.next=new_event
            new_event.prev=self.tail
            self.tail=new_event

        return new_event.event_number

    def display_log(self):
        events = []
        current = self.head
        while current is not None:
            events.append(
                f"Event {current.event_number}: {current.description}"
            )
            current = current.next
        if not events:
            return ["Audit log is empty"]
        return events