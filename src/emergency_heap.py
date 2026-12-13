class EmergencyHeap:
    def __init__(self):
        self.heap = []

    def insert(self, request):
        if request is None:
            raise ValueError("Request cannot be empty")

        if not hasattr(request, "urgency") or not hasattr(request, "arrival_number") or not hasattr(request, "request_id"):
            raise ValueError("Invalid emergency request")

        if not isinstance(request.urgency, int) or isinstance(request.urgency, bool) or request.urgency < 1 or request.urgency > 5:
            raise ValueError("Urgency must be between 1 and 5")

        if not isinstance(request.arrival_number, int) or isinstance(request.arrival_number, bool) or request.arrival_number < 0:
            raise ValueError("Invalid arrival number")

        self.heap.append(request)
        self._heapify_up(len(self.heap) - 1)

    def _has_higher_priority(self, first, second):
        if first.urgency != second.urgency:
            return first.urgency > second.urgency
        return first.arrival_number < second.arrival_number

    def _heapify_up(self, index):
        while index > 0:
            parent = (index - 1) // 2

            if self._has_higher_priority(self.heap[index], self.heap[parent]):
                self.heap[index], self.heap[parent] = self.heap[parent], self.heap[index]
                index = parent
            else:
                break

    def _heapify_down(self, index):
        size = len(self.heap)

        while True:
            left = 2 * index + 1
            right = 2 * index + 2
            highest = index

            if left < size and self._has_higher_priority(self.heap[left], self.heap[highest]):
                highest = left

            if right < size and self._has_higher_priority(self.heap[right], self.heap[highest]):
                highest = right

            if highest == index:
                break

            self.heap[index], self.heap[highest] = self.heap[highest], self.heap[index]
            index = highest

    def peek(self):
        if self.is_empty():
            return None
        return self.heap[0]

    def remove(self):
        if self.is_empty():
            return None

        highest = self.heap[0]
        last = self.heap.pop()

        if not self.is_empty():
            self.heap[0] = last
            self._heapify_down(0)

        return highest

    def remove_by_id(self, request_id):
        for i in range(len(self.heap)):
            if self.heap[i].request_id == request_id:
                removed = self.heap[i]
                last = self.heap.pop()

                if i < len(self.heap):
                    self.heap[i] = last
                    self._heapify_up(i)
                    self._heapify_down(i)

                return removed

        return None

    def is_empty(self):
        return len(self.heap) == 0

    def size(self):
        return len(self.heap)
