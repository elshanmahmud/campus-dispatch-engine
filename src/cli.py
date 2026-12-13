class CommandInterface:
    def __init__(self):
        self.event_num = 0
        self.seq = 0
        self.vertices = set()
        self.packages = {}
        self.vehicles = {}
        self.requests = {}
        self.log = []

    def _valid_id(self, value):
        if not value or type(value) is not str:
            return False
        for ch in value:
            if not (ch.isalnum() or ch in ("_", "-")):
                return False
        return True

    def _record(self, ev, msg):
        line = f"{ev}: {msg}"
        self.log.append(line)
        return line

    def run(self, raw_line):
        if type(raw_line) is not str:
            self.event_num += 1
            return self._record(self.event_num, "ERROR: Invalid input")

        text = raw_line.strip()
        if not text:
            return None

        self.event_num += 1
        ev = self.event_num
        parts = text.split()
        cmd = parts[0].upper()
        args = parts[1:]

        try:
            if cmd == "ADD_VERTEX":
                if len(args) != 1:
                    raise ValueError("Bad ADD_VERTEX arguments")
                vid = args[0]
                if not self._valid_id(vid):
                    raise ValueError("Invalid vertex ID")
                if vid in self.vertices:
                    raise ValueError("Duplicate vertex ID")
                self.vertices.add(vid)
                return self._record(ev, f"OK vertex {vid}")

            if cmd == "ADD_PACKAGE":
                if len(args) != 2:
                    raise ValueError("Bad ADD_PACKAGE arguments")
                pid, dest = args
                if not self._valid_id(pid):
                    raise ValueError("Invalid package ID")
                if pid in self.packages:
                    raise ValueError("Duplicate package ID")
                if dest not in self.vertices:
                    raise ValueError("Unknown destination")
                self.packages[pid] = {"dest": dest}
                return self._record(ev, f"OK package {pid}")

            if cmd == "ADD_VEHICLE":
                if len(args) != 3:
                    raise ValueError("Bad ADD_VEHICLE arguments")
                vid, loc, cap = args[0], args[1], args[2].lower()
                if not self._valid_id(vid):
                    raise ValueError("Invalid vehicle ID")
                if vid in self.vehicles:
                    raise ValueError("Duplicate vehicle ID")
                if loc not in self.vertices:
                    raise ValueError("Unknown location")
                if cap not in ("routine", "emergency", "both"):
                    raise ValueError("Invalid capability")
                self.vehicles[vid] = {
                    "location": loc,
                    "cap": cap,
                    "state": "available",
                    "req_id": None,
                }
                return self._record(ev, f"OK vehicle {vid}")

            if cmd == "ADD_ROUTINE":
                if len(args) != 3:
                    raise ValueError("Bad ADD_ROUTINE arguments")
                rid, dest, pid = args
                if not self._valid_id(rid):
                    raise ValueError("Invalid request ID")
                if rid in self.requests:
                    raise ValueError("Duplicate request ID")
                if dest not in self.vertices:
                    raise ValueError("Unknown destination")
                if pid not in self.packages:
                    raise ValueError("Unknown package")
                self.seq += 1
                self.requests[rid] = {
                    "type": "routine",
                    "dest": dest,
                    "seq": self.seq,
                    "pkg_id": pid,
                    "state": "pending",
                    "veh_id": None,
                }
                return self._record(ev, f"OK routine {rid}")

            if cmd == "ADD_EMERGENCY":
                if len(args) != 3:
                    raise ValueError("Bad ADD_EMERGENCY arguments")
                rid, dest, raw_urg = args
                if not self._valid_id(rid):
                    raise ValueError("Invalid request ID")
                if rid in self.requests:
                    raise ValueError("Duplicate request ID")
                if dest not in self.vertices:
                    raise ValueError("Unknown destination")
                try:
                    urg = int(raw_urg)
                except ValueError:
                    raise ValueError("Invalid urgency")
                if type(urg) is not int or urg < 1 or urg > 5:
                    raise ValueError("Urgency must be 1 to 5")
                self.seq += 1
                self.requests[rid] = {
                    "type": "emergency",
                    "dest": dest,
                    "seq": self.seq,
                    "urgency": urg,
                    "state": "pending",
                    "veh_id": None,
                }
                return self._record(ev, f"OK emergency {rid}")

            if cmd == "ASSIGN":
                if len(args) != 2:
                    raise ValueError("Bad ASSIGN arguments")
                rid, vid = args
                req = self.requests.get(rid)
                veh = self.vehicles.get(vid)
                if req is None:
                    raise ValueError("Unknown request")
                if veh is None:
                    raise ValueError("Unknown vehicle")
                if req["state"] != "pending":
                    raise ValueError("Request is not pending")
                if veh["state"] != "available":
                    raise ValueError("Vehicle is not available")
                if req["type"] == "routine" and veh["cap"] == "emergency":
                    raise ValueError("Vehicle cannot do routine work")
                if req["type"] == "emergency" and veh["cap"] == "routine":
                    raise ValueError("Vehicle cannot do emergency work")
                req["state"] = "assigned"
                req["veh_id"] = vid
                veh["state"] = "busy"
                veh["req_id"] = rid
                return self._record(ev, f"OK assigned {rid} to {vid}")

            if cmd == "COMPLETE":
                if len(args) != 1:
                    raise ValueError("Bad COMPLETE arguments")
                rid = args[0]
                req = self.requests.get(rid)
                if req is None:
                    raise ValueError("Unknown request")
                if req["state"] != "assigned":
                    raise ValueError("Request is not assigned")
                veh = self.vehicles.get(req["veh_id"])
                if veh is not None:
                    veh["location"] = req["dest"]
                    veh["state"] = "available"
                    veh["req_id"] = None
                req["state"] = "completed"
                return self._record(ev, f"OK completed {rid}")

            if cmd == "CANCEL":
                if len(args) != 1:
                    raise ValueError("Bad CANCEL arguments")
                rid = args[0]
                req = self.requests.get(rid)
                if req is None:
                    raise ValueError("Unknown request")
                if req["state"] != "pending":
                    raise ValueError("Only pending requests can be cancelled")
                req["state"] = "cancelled"
                return self._record(ev, f"OK cancelled {rid}")

            if cmd == "SHOW_REQUESTS":
                if args:
                    raise ValueError("Bad SHOW_REQUESTS arguments")
                if not self.requests:
                    return self._record(ev, "REQUESTS: none")
                items = ", ".join(f"{k}:{v['state']}" for k, v in self.requests.items())
                return self._record(ev, f"REQUESTS: {items}")

            if cmd == "SHOW_VEHICLES":
                if args:
                    raise ValueError("Bad SHOW_VEHICLES arguments")
                if not self.vehicles:
                    return self._record(ev, "VEHICLES: none")
                items = ", ".join(
                    f"{k}:{v['state']}@{v['location']}" for k, v in self.vehicles.items()
                )
                return self._record(ev, f"VEHICLES: {items}")

            if cmd == "SHOW_LOG":
                if args:
                    raise ValueError("Bad SHOW_LOG arguments")
                if not self.log:
                    return "LOG: empty"
                return "LOG:\n" + "\n".join(self.log)

            raise ValueError("Unknown command")

        except ValueError as err:
            return self._record(ev, f"ERROR: {err}")
