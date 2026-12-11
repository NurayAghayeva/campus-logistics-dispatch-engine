"""Weighted undirected campus graph with on-demand route recalculation.

Road closures are represented separately from the adjacency list so the original
map remains intact and a road can be reopened without rebuilding the graph.
"""

class CampusGraph:
    def __init__(self, vertices, roads):
        self.neighbors = {}
        self._roads = set()
        self._closed_roads = set()

        for vertex in vertices:
            if vertex in self.neighbors:
                raise ValueError(f"Duplicate vertex: {vertex}")
            self.neighbors[vertex] = []

        for start, end, cost in roads:
            if start not in self.neighbors or end not in self.neighbors:
                raise ValueError(f"Unknown vertex in road: {start} - {end}")
            if start == end:
                raise ValueError("Road endpoints must be different.")
            if type(cost) is not int or cost < 0:
                raise ValueError("Road cost must be a nonnegative integer.")
            key = self._edge_key(start, end)
            if key in self._roads:
                raise ValueError(f"Duplicate road: {start} - {end}")
            self._roads.add(key)
            self.neighbors[start].append((end, cost))
            self.neighbors[end].append((start, cost))

    @staticmethod
    def _edge_key(start, end):
        return frozenset((start, end))

    def close_road(self, start, end):
        """Close a known road. Returns False if it is already closed."""
        self._validate_vertices(start, end)
        key = self._edge_key(start, end)
        if key not in self._roads:
            raise ValueError(f"Road does not exist: {start} - {end}")
        if key in self._closed_roads:
            return False
        self._closed_roads.add(key)
        return True

    def reopen_road(self, start, end):
        """Reopen a known closed road. Returns False if it is already open."""
        self._validate_vertices(start, end)
        key = self._edge_key(start, end)
        if key not in self._roads:
            raise ValueError(f"Road does not exist: {start} - {end}")
        if key not in self._closed_roads:
            return False
        self._closed_roads.remove(key)
        return True

    def is_road_closed(self, start, end):
        self._validate_vertices(start, end)
        key = self._edge_key(start, end)
        if key not in self._roads:
            raise ValueError(f"Road does not exist: {start} - {end}")
        return key in self._closed_roads

    def _validate_vertices(self, start, end):
        if start not in self.neighbors or end not in self.neighbors:
            raise ValueError("Unknown road endpoint.")

    def shortest_path(self, start, end):
        """Dijkstra's algorithm; closed roads are unavailable to every route."""
        if start not in self.neighbors or end not in self.neighbors:
            raise ValueError("Unknown start or destination.")
        if start == end:
            return [start], 0

        distance = {vertex: float("inf") for vertex in self.neighbors}
        previous = {}
        visited = set()
        distance[start] = 0

        while True:
            current = None
            for vertex in self.neighbors:
                if vertex in visited:
                    continue
                if current is None or distance[vertex] < distance[current]:
                    current = vertex

            if current is None or distance[current] == float("inf"):
                return [], None
            if current == end:
                break

            visited.add(current)
            for neighbor, road_cost in self.neighbors[current]:
                if self._edge_key(current, neighbor) in self._closed_roads:
                    continue
                if neighbor in visited:
                    continue
                new_distance = distance[current] + road_cost
                if new_distance < distance[neighbor]:
                    distance[neighbor] = new_distance
                    previous[neighbor] = current

        path = [end]
        while path[-1] != start:
            path.append(previous[path[-1]])
        path.reverse()
        return path, distance[end]
