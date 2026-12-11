# Campus Logistics Dispatch Engine

A deterministic, command-driven campus service-vehicle dispatch simulation implemented in Python. The application uses custom data structures for package lookup, vehicle storage, request scheduling, campus routing, and chronological audit history.

## Requirements and setup

- Python 3.9 or newer
- No third-party packages are required
- Run commands from the repository root

```bash
python3 --version
python3 -m src.graph_dispatcher.run
```

If your environment does not automatically include the repository root on Python's import path, use:

```bash
PYTHONPATH=. python3 -m src.graph_dispatcher.run
```

Alternative entry point: `python3 main.py` (from the project root).

Replay the sample command sequence:

```bash
PYTHONPATH=. python3 -m src.graph_dispatcher.run < data/sample_commands.txt
```

## Initial sample data

The map and initial records are stored in `data/campus_map.json`. The map has vertices `A`, `B`, `C`, `D`, and isolated vertex `X`. Roads are undirected and weighted. Packages `P1` and `P2` and one vehicle `V1` are loaded when the application starts. `V1` supports routine and emergency requests. `X` is included to demonstrate unreachable destinations.

The sample shortest route from `A` to `D` is `A -> B -> C -> D`, with total cost `7`. Vehicle `V1` starts at `A`.

## Command reference

Command keywords are case-insensitive. IDs and map vertex names are case-sensitive, so `p2` and `P2` are different identifiers. IDs must start with a letter or digit and may contain only letters, digits, periods (`.`), underscores (`_`), and hyphens (`-`). Destinations containing spaces should be placed in double quotes.

| Command | Description |
|---|---|
| `ADD_PACKAGE <package_id> "<destination>"` | Add a package to the BST index. |
| `DELETE_PACKAGE <package_id>` | Delete a package unless a pending/assigned request references it. |
| `ADD_ROUTINE <request_id> <package_id>` | Create a routine request for an existing package. |
| `ADD_EMERGENCY <request_id> "<destination>" <urgency>` | Create an emergency request; urgency must be 1–5. |
| `CANCEL <request_id>` | Cancel a pending request. |
| `DISPATCH` | Assign the highest-priority serviceable request. |
| `COMPLETE <request_id>` | Complete an assigned request and move its vehicle to the destination. |
| `SHOW REQUESTS` | Display all requests and their states. |
| `SHOW PENDING` | Display pending requests. |
| `SHOW VEHICLES` | Display the vehicle roster. |
| `SHOW PACKAGES` | Display packages in BST order. |
| `SHOW LOG` | Display the chronological audit log. |
| `ROUTE <from> <to>` | Display the current shortest route and cost, or report unreachable. |
| `CLOSE_ROAD <vertex1> <vertex2>` | Close a known road in both directions; future routes cannot use it. |
| `OPEN_ROAD <vertex1> <vertex2>` | Reopen a previously closed road in both directions. |
| `ADD_WINDOW <id> <start_minute> <finish_minute>` | Add a candidate service interval for one vehicle. |
| `REMOVE_WINDOW <id>` | Remove a candidate service interval. |
| `SHOW_WINDOWS` | Display candidate service intervals. |
| `SCHEDULE_WINDOWS` | Select the maximum number of compatible intervals using the greedy algorithm. |
| `HELP` | Display command help. |
| `EXIT` | Exit the application. |

### Request state rules

- New requests enter `PENDING`.
- `PENDING` may transition to `ASSIGNED` or `CANCELLED`.
- `ASSIGNED` may transition to `COMPLETED`.
- `COMPLETED` and `CANCELLED` are terminal states.
- Only pending requests may be cancelled or assigned; only assigned requests may be completed.
- Request IDs remain reserved after completion/cancellation and cannot be reused.
- Arrival sequence numbers are assigned only to successfully accepted requests.
- Invalid syntax, unknown commands, duplicate IDs, invalid urgency, unknown destinations/packages, and illegal state transitions are reported and recorded as `ERROR` events.

## Dispatch rules

1. Consider emergency requests before routine requests.
2. Among emergency requests, higher urgency is first; equal urgency is ordered by earlier arrival sequence.
3. Routine requests are considered FIFO.
4. An unserviceable request (no available capable vehicle or no route) is skipped without changing the relative order of the remaining requests.
5. Choose the available capable vehicle with the lowest route cost; break equal-cost ties by lexicographically smaller vehicle ID.
6. Completing a request moves the assigned vehicle to the request destination and makes it available again.

## Data structures and algorithms

| Requirement | Implementation |
|---|---|
| Package index | Custom binary search tree in `bst.py`; supports insert/find/delete including leaf, one-child, and two-child deletion. |
| Vehicle roster | Custom doubly linked list in `linked_list.py`; supports insert/find/status update/delete. Each vehicle stores its capability set. |
| Routine requests | Custom FIFO singly linked queue in `request_management/routine_queue.py` (enqueue, dequeue, front/peek, and cancellation removal). |
| Emergency requests | Custom binary max-heap in `request_management/emergency_heap.py`; priority is urgency descending, then arrival ascending. |
| Request state and manager | `request_management/models.py` and `request_management/request_manager.py`. |
| Campus map | Weighted undirected adjacency-list graph and Dijkstra shortest path in `src/graph_dispatcher/graph/campus_graph.py`. |
| B-2 Dynamic road closures | The graph tracks closed roads separately from its adjacency list. `close_road` and `reopen_road` change edge availability; every `shortest_path` call runs Dijkstra against the current closure state. |
| B-4 Greedy service windows | `service_windows.py` stores intervals and selects a maximum-cardinality compatible subset by sorting on earliest finish time. |
| Dispatcher | `src/graph_dispatcher/dispatcher/dispatcher.py`; integrates priority, serviceability, routing, and vehicle selection. |
| Audit history | Append-only custom doubly linked list in `audit_log.py`; records numbered events chronologically. |

## Audit log

The command interface records accepted commands, successful and failed dispatches, completions, cancellations, road changes, and errors. A successful dispatch entry includes the request ID, assigned vehicle ID, and destination; a failed dispatch records why no assignment was made. Each event receives a monotonically increasing event number. Use `SHOW LOG` to inspect the history. The log uses a custom doubly linked list and does not expose event deletion or editing operations.

Startup data is validated before the application is built. Required map fields must be present; road endpoints, package destinations, and vehicle locations must refer to known vertices; vehicle capacities and capabilities must be valid; and duplicate IDs are rejected with a readable validation error.

## Automated tests

Run the complete test suite:

```bash
PYTHONPATH=. python3 -m unittest discover -s tests -v
```

The tests cover request creation and validation, legal/illegal state transitions, duplicate IDs, BST operations including a 1,500-node skewed tree, active-package protection, vehicle linked-list operations, FIFO queue behavior, heap ordering, shortest paths and unreachable routes, dispatcher priority/serviceability/tie-breaking/completion, nearest-vehicle selection and the shipped reference scenario, startup-data validation, dispatch audit details, road closure/reopening and changed/unreachable routes, plus greedy service-window selection and its tie/endpoint rules.

## Example session

```text
> ROUTE A D
A -> B -> C -> D | Cost: 7
> ADD_ROUTINE R1 P1
Routine request created successfully:
> ADD_EMERGENCY E1 "D" 5
Emergency request created successfully:
> DISPATCH
Assigned E1 to V1
Route: A -> B -> C -> D | Cost: 7
> COMPLETE E1
Completed E1. V1 is available at D.
> SHOW REQUESTS
> SHOW LOG
> EXIT
```

## Contributions

| Member Name | Student ID | Main contribution |
|---|---|---|
| Ali Safaraliyev | 19785 | Package BST, vehicle linked list, audit log |
| Nuray Aghayeva  | 23796 | Request model, routine queue, emergency heap, command interface |
| Nihat Musazada  | 20957 | Campus graph, Dijkstra, dispatcher, integration |

## Implemented bonus tasks

### B-2 — Dynamic road closures

Roads are undirected. `CLOSE_ROAD A B` marks the edge unavailable in both directions without deleting it from the original map. `OPEN_ROAD A B` restores it. Dijkstra checks the current closed-edge set on every call, so routes are recalculated on demand. A closed edge is never used. Closing the only connecting roads can make a destination unreachable; the route command then reports that no route exists. Repeated close/open operations and unknown roads are rejected.

### B-4 — Greedy service windows

Service windows are candidate intervals for one vehicle. Add them with `ADD_WINDOW ID START FINISH`, where times are nonnegative integer units (for example, minutes from the start of a day). `SCHEDULE_WINDOWS` sorts by finish time, then start time, then lexical ID, and greedily accepts a window when its start is greater than or equal to the finish of the previously selected window.

Intervals are treated as half-open `[start, finish)`: a window starting exactly when another finishes is compatible. For equal finish times, the earlier start wins; if both start and finish are equal, the lexicographically smaller ID wins. The greedy selection maximizes the number of non-overlapping windows, not total duration or value.

Complexity: for `n` candidate windows, sorting takes `O(n log n)` time and the selection scan takes `O(n)` time; the sorted working list and selected result require `O(n)` additional space.

