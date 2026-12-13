import argparse
from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Optional

from .audit_log import AuditLog
from .emergency_heap import EmergencyHeap
from .graph import Graph, GraphError
from .package_bst import PackageBST
from .routine_queue import RoutineQueue
from .vehicle_list import VehicleList


@dataclass
class Request:
    request_id: str
    destination: str
    arrival_number: int
    kind: str
    package_id: Optional[str] = None
    urgency: Optional[int] = None
    state: str = "pending"
    vehicle_id: Optional[str] = None


class CommandInterface:
    def __init__(self):
        self.graph = Graph()
        self.map_locked = False
        self.packages = PackageBST()
        self.vehicles = VehicleList()
        self.requests = {}
        self.routine = RoutineQueue()
        self.emergencies = EmergencyHeap()
        self.audit = AuditLog()
        self.seq = 0
        self._commands = {
            "ADD_VERTEX": (1, self._add_vertex),
            "ADD_EDGE": (3, self._add_edge),
            "LOCK_MAP": (0, self._lock_map),
            "CLOSE_EDGE": (2, self._close_edge),
            "REOPEN_EDGE": (2, self._reopen_edge),
            "ADD_PACKAGE": (2, self._add_package),
            "FIND_PACKAGE": (1, self._find_package),
            "DELETE_PACKAGE": (1, self._delete_package),
            "ADD_VEHICLE": (3, self._add_vehicle),
            "DELETE_VEHICLE": (1, self._delete_vehicle),
            "ADD_ROUTINE": (3, self._add_routine),
            "ADD_EMERGENCY": (3, self._add_emergency),
            "DISPATCH": (0, self._dispatch),
            "ASSIGN": (2, self._assign_manually),
            "COMPLETE": (1, self._complete),
            "CANCEL": (1, self._cancel),
            "ROUTE": (2, self._route),
            "SHOW_REQUESTS": (0, self._show_requests),
            "SHOW_VEHICLES": (0, self._show_vehicles),
            "SHOW_LOG": (0, self._show_log),
        }

    @property
    def event_num(self):
        return self.audit.event_counter

    def run(self, raw_line):
        if not isinstance(raw_line, str):
            return self._record("", "ERROR: Invalid input")

        parts = raw_line.split()
        if not parts:
            return None

        command = parts[0].upper()
        args = parts[1:]
        event = " ".join([command, *args])
        try:
            if command not in self._commands:
                raise ValueError("Unknown command")
            expected, handler = self._commands[command]
            if len(args) != expected:
                raise ValueError(f"Bad {command} arguments (expected {expected})")
            if command == "SHOW_LOG":
                return handler(*args)
            return self._record(event, handler(*args))
        except (ValueError, GraphError) as error:
            return self._record(event, f"ERROR: {error}")

    def _record(self, command, message):
        description = f"{command} | {message}" if command else message
        number = self.audit.append(description)
        return f"{number}: {message}"

    @staticmethod
    def _validate_id(value, kind):
        if not value or any(not (char.isalnum() or char in "_-") for char in value):
            raise ValueError(f"Invalid {kind} ID")

    @staticmethod
    def _read_integer(value, field):
        digits = value[1:] if value.startswith(("+", "-")) else value
        if not digits.isdecimal():
            raise ValueError(f"Invalid {field}. Expected an integer")
        return int(value)

    def _check_map_open(self):
        if self.map_locked:
            raise ValueError("Campus map is locked")

    def _add_vertex(self, vertex_id):
        self._check_map_open()
        self._validate_id(vertex_id, "vertex")
        if self.graph.has_vertex(vertex_id):
            raise ValueError("Duplicate vertex ID")
        self.graph.add_vertex(vertex_id)
        return f"OK vertex {vertex_id}"

    def _add_edge(self, source, destination, weight):
        self._check_map_open()
        self._validate_id(source, "vertex")
        self._validate_id(destination, "vertex")
        minutes = self._read_integer(weight, "road weight")
        self.graph.add_edge(source, destination, minutes)
        return f"OK road {source} to {destination}"

    def _lock_map(self):
        self.map_locked = True
        return "OK campus map locked"

    def _close_edge(self, source, destination):
        self._validate_id(source, "vertex")
        self._validate_id(destination, "vertex")
        self.graph.close_edge(source, destination)
        return f"OK closed road {source} to {destination}"

    def _reopen_edge(self, source, destination):
        self._validate_id(source, "vertex")
        self._validate_id(destination, "vertex")
        self.graph.reopen_edge(source, destination)
        return f"OK reopened road {source} to {destination}"

    def _add_package(self, package_id, destination):
        self._validate_id(package_id, "package")
        if self.packages.find(package_id) is not None:
            raise ValueError("Duplicate package ID")
        if not self.graph.has_vertex(destination):
            raise ValueError("Unknown destination")
        self.packages.insert(package_id, destination)
        return f"OK package {package_id}"

    def _find_package(self, package_id):
        package = self._package(package_id)
        return f"PACKAGE: {package.pack_id} to {package.destination}"

    def _package_in_use(self, package_id):
        return any(
            request.package_id == package_id
            and request.state in ("pending", "assigned")
            for request in self.requests.values()
        )

    def _delete_package(self, package_id):
        self._package(package_id)
        if not self.packages.delete(package_id, self._package_in_use):
            raise ValueError("Package is referenced by a pending or assigned request")
        return f"OK deleted package {package_id}"

    def _add_vehicle(self, vehicle_id, location, capability):
        self._validate_id(vehicle_id, "vehicle")
        if self.vehicles.find(vehicle_id) is not None:
            raise ValueError("Duplicate vehicle ID")
        if not self.graph.has_vertex(location):
            raise ValueError("Unknown location")
        capability = capability.lower()
        if capability not in ("routine", "emergency", "both"):
            raise ValueError("Invalid capability")
        self.vehicles.insert(
            vehicle_id,
            location,
            capability in ("routine", "both"),
            capability in ("emergency", "both"),
        )
        return f"OK vehicle {vehicle_id}"

    def _delete_vehicle(self, vehicle_id):
        self._vehicle(vehicle_id)
        if not self.vehicles.delete(vehicle_id):
            raise ValueError("Busy vehicles cannot be deleted")
        return f"OK deleted vehicle {vehicle_id}"

    def _queue_request(self, request_id, destination, kind, package_id=None, urgency=None):
        self._validate_id(request_id, "request")
        if request_id in self.requests:
            raise ValueError("Duplicate request ID")
        if not self.graph.has_vertex(destination):
            raise ValueError("Unknown destination")

        request = Request(request_id, destination, self.seq + 1, kind, package_id, urgency)
        if kind == "emergency":
            self.emergencies.insert(request)
        else:
            self.routine.enqueue(request)
        self.requests[request_id] = request
        self.seq = request.arrival_number
        self.map_locked = True
        return f"OK {kind} {request_id}"

    def _add_routine(self, request_id, destination, package_id):
        self._package(package_id)
        return self._queue_request(request_id, destination, "routine", package_id=package_id)

    def _add_emergency(self, request_id, destination, urgency):
        urgency = self._read_integer(urgency, "urgency")
        if not 1 <= urgency <= 5:
            raise ValueError("Urgency must be 1 to 5")
        return self._queue_request(request_id, destination, "emergency", urgency=urgency)

    def _package(self, package_id):
        self._validate_id(package_id, "package")
        package = self.packages.find(package_id)
        if package is None:
            raise ValueError("Unknown package")
        return package

    def _request(self, request_id):
        self._validate_id(request_id, "request")
        request = self.requests.get(request_id)
        if request is None:
            raise ValueError("Unknown request")
        return request

    def _vehicle(self, vehicle_id):
        self._validate_id(vehicle_id, "vehicle")
        vehicle = self.vehicles.find(vehicle_id)
        if vehicle is None:
            raise ValueError("Unknown vehicle")
        return vehicle

    @staticmethod
    def _capable(vehicle, request):
        if request.kind == "emergency":
            return vehicle.emergency_capable
        return vehicle.routine_capable

    def _best_vehicle(self, request):
        best = None
        best_key = None
        for vehicle in self.vehicles:
            if vehicle.status != "available" or not self._capable(vehicle, request):
                continue
            route = self.graph.shortest_path(vehicle.location, request.destination)
            if route is None:
                continue
            path, cost = route
            key = (cost, vehicle.vehicle_id)
            if best_key is None or key < best_key:
                best = (vehicle, path, cost)
                best_key = key
        return best

    def _next_emergency(self):
        skipped = []
        try:
            while not self.emergencies.is_empty():
                request = self.emergencies.peek()
                route = self._best_vehicle(request)
                if route is not None:
                    return request, route
                skipped.append(self.emergencies.remove())
        finally:
            for request in skipped:
                self.emergencies.insert(request)
        return None

    def _dispatch(self):
        emergency = self._next_emergency()
        if emergency is not None:
            request, (vehicle, path, cost) = emergency
            return self._assign(request, vehicle, path, cost)

        for request in self.routine:
            route = self._best_vehicle(request)
            if route is not None:
                vehicle, path, cost = route
                return self._assign(request, vehicle, path, cost)
        return "No assignment possible"

    def _remove_pending(self, request):
        if request.kind == "emergency":
            self.emergencies.remove_by_id(request.request_id)
        else:
            self.routine.cancel(request.request_id)

    def _assign(self, request, vehicle, path, cost):
        self._remove_pending(request)
        request.state = "assigned"
        request.vehicle_id = vehicle.vehicle_id
        vehicle.status = "busy"
        route = self._format_route(path, cost)
        return f"OK assigned {request.request_id} to {vehicle.vehicle_id} | {route}"

    def _assign_manually(self, request_id, vehicle_id):
        request = self._request(request_id)
        vehicle = self._vehicle(vehicle_id)
        if request.state != "pending":
            raise ValueError("Request is not pending")
        if vehicle.status != "available":
            raise ValueError("Vehicle is not available")
        if not self._capable(vehicle, request):
            raise ValueError(f"Vehicle cannot do {request.kind} work")
        route = self.graph.shortest_path(vehicle.location, request.destination)
        if route is None:
            raise ValueError("Vehicle cannot reach the destination")
        return self._assign(request, vehicle, *route)

    def _cancel(self, request_id):
        request = self._request(request_id)
        if request.state != "pending":
            raise ValueError("Only pending requests can be cancelled")
        self._remove_pending(request)
        request.state = "cancelled"
        return f"OK cancelled {request_id}"

    def _complete(self, request_id):
        request = self._request(request_id)
        if request.state != "assigned":
            raise ValueError("Request is not assigned")
        vehicle = self._vehicle(request.vehicle_id)
        vehicle.location = request.destination
        vehicle.status = "available"
        request.state = "completed"
        return f"OK completed {request_id} | {vehicle.vehicle_id} available at {vehicle.location}"

    @staticmethod
    def _format_route(path, cost):
        return f"ROUTE: {' -> '.join(path)} | cost {cost}"

    def _route(self, start, destination):
        self._validate_id(start, "vertex")
        self._validate_id(destination, "vertex")
        route = self.graph.shortest_path(start, destination)
        if route is None:
            return f"ROUTE: {destination} unreachable from {start}"
        return self._format_route(*route)

    def _show_requests(self):
        details = []
        for request in self.requests.values():
            text = f"{request.request_id}:{request.state} {request.kind} to {request.destination}"
            if request.kind == "emergency":
                text += f" urgency={request.urgency}"
            else:
                text += f" package={request.package_id}"
            if request.vehicle_id is not None:
                text += f" vehicle={request.vehicle_id}"
            details.append(text)
        return "REQUESTS: " + (", ".join(details) if details else "none")

    def _show_vehicles(self):
        details = []
        for vehicle in self.vehicles:
            if vehicle.routine_capable and vehicle.emergency_capable:
                capability = "both"
            else:
                capability = "routine" if vehicle.routine_capable else "emergency"
            details.append(f"{vehicle.vehicle_id}:{vehicle.status}@{vehicle.location} {capability}")
        return "VEHICLES: " + (", ".join(details) if details else "none")

    def _show_log(self):
        self.audit.append("SHOW_LOG")
        return "LOG:\n" + "\n".join(self.audit.display_log())


def run_commands(lines, output):
    interface = CommandInterface()
    for line in lines:
        result = interface.run(line)
        if result is not None:
            print(result, file=output)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input_file", type=Path, nargs="?", help="command file")
    args = parser.parse_args()
    if args.input_file is None:
        run_commands(sys.stdin, sys.stdout)
        return
    try:
        with args.input_file.open(encoding="utf-8-sig") as input_file:
            run_commands(input_file, sys.stdout)
    except (OSError, UnicodeError) as error:
        parser.exit(2, f"ERROR: {error}\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass