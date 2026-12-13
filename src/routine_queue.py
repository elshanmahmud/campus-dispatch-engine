class RoutineQueue:
    def __init__(self):
        self.queue = []

    def __iter__(self):
        return iter(self.queue)

    def enqueue(self, request):
        if request is None:
            raise ValueError("Request cannot be empty")
        self.queue.append(request)

    def dequeue(self):
        if self.is_empty():
            return None
        return self.queue.pop(0)

    def front(self):
        if self.is_empty():
            return None
        return self.queue[0]

    def cancel(self, request_id):
        for i in range(len(self.queue)):
            if self.queue[i].request_id == request_id:
                self.queue.pop(i)
                return True
        return False

    def is_empty(self):
        return len(self.queue) == 0

    def size(self):
        return len(self.queue)
