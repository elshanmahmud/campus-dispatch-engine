# Campus Logistics and Emergency Dispatch Engine

## Team

| Name | Student ID | Part |
| --- | --- | --- |
| Elshan Mahmudov | 23298 | Initial CLI, graph implementation, Dijkstra's algorithm, routing, and graph-side road closures |
| Meray Mustafayeva | 16954 | Routine FIFO queue, emergency priority queue using a binary heap, and request queue management |
| Leyla Khanaliyeva | 17147 | Package BST, vehicle linked list, audit log implementation, testing, and integration support |
| Nəbati Hidayətov | 23926 | Dispatcher, CLI and audit log integration, road-closure commands, tests, and README |

## Build and Run

The application runs directly using Python.
Use Python 3.10 or newer. Run from the project folder. No build or dependencies are needed.

**Windows**

Run the reference example:

```bash
python -m src.cli examples/reference.txt
```

Start the application interactively:

```bash
python -m src.cli
```

**macOS / Linux**

Run the reference example:

```bash
python3 -m src.cli examples/reference.txt
```

Start the application interactively:

```bash
python3 -m src.cli
```

The sample sends `V1` to `E1` by `A -> B -> C -> D` at cost 7. After completion, `V1` is free at `D` and `R1` is still pending. Run without a filename to enter commands yourself.

## Commands

Enter one command per line. Command and capability names ignore case. IDs are case-sensitive and can use letters, digits, `_`, and `-`. Request IDs are unique across both queues. The CLI skips blank lines and numbers errors in the audit log.

| Command | What it does |
| --- | --- |
| `ADD_VERTEX <vertex>` | Add a map location |
| `ADD_EDGE <from> <to> <minutes>` | Add a two-way road with a nonnegative integer cost |
| `LOCK_MAP` | Finish map setup. The first valid request also locks the map |
| `CLOSE_EDGE <from> <to>` | Close a road in both directions |
| `REOPEN_EDGE <from> <to>` | Reopen a road in both directions |
| `ADD_PACKAGE <package> <destination>` | Add a package |
| `FIND_PACKAGE <package>` | Look up a package |
| `DELETE_PACKAGE <package>` | Delete a package if no pending or assigned request uses it |
| `ADD_VEHICLE <vehicle> <location> <routine\|emergency\|both>` | Add an available vehicle |
| `DELETE_VEHICLE <vehicle>` | Delete an available vehicle |
| `ADD_ROUTINE <request> <destination> <package>` | Queue a routine request for an existing package |
| `ADD_EMERGENCY <request> <destination> <urgency>` | Queue an emergency with urgency from 1 to 5 |
| `DISPATCH` | Pick the next request and vehicle |
| `ASSIGN <request> <vehicle>` | Assign a pending request to a free, capable vehicle with a route |
| `COMPLETE <request>` | Finish an assigned request and free the vehicle at the destination |
| `CANCEL <request>` | Remove a pending request from its queue |
| `ROUTE <from> <to>` | Show a path and cost, or say the destination is unreachable |
| `SHOW_REQUESTS` | Show requests and their states |
| `SHOW_VEHICLES` | Show vehicle status, location, and capabilities |
| `SHOW_LOG` | Show the audit log |

Dispatch checks emergencies by urgency, then arrival time. If none can be served, it checks routine requests in arrival order. Skipped requests keep their place.

The eligible vehicle with the lowest route cost wins. Ties go to the lowest vehicle ID.

## Tests

Tests are implemented using Python's built-in `unittest` framework.

Run all tests from the project root directory.

**Windows**

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

**macOS / Linux**

```bash
python3 -m unittest discover -s tests -p "test_*.py" -v
```

## Claimed Bonus Features

## Bonus B-2

**Windows**

```console
python -m src.cli examples/road_closures.txt
```

**macOS / Linux**

```console
python3 -m src.cli examples/road_closures.txt
```

The demo closes roads to raise the cost from 4 to 9, then makes the destination unreachable. Reopening a road brings the cost back to 4. Closures affect future routes and dispatches. Current assignments can still be completed.

## Bonus B-4

**Windows**

```console
python -m unittest tests.test_service_windows -v
```

**macOS / Linux**

```console
python3 -m unittest tests.test_service_windows -v
```

The demo implements the Greedy Service Windows algorithm to select the maximum number of non-overlapping service requests. Requests are sorted by finishing time, and the algorithm selects each compatible request whose start time is at or after the finishing time of the previously selected request.
