class CampusGraph:
    def __init__(self, vertices, roads):
        self.neighbors = {}

        for vertex in vertices:
            if vertex in self.neighbors:
                raise ValueError(f"Duplicate vertex: {vertex}")
            self.neighbors[vertex] = []

        for start, end, cost in roads:
            if start not in self.neighbors or end not in self.neighbors:
                raise ValueError(f"Unknown vertex in road: {start} - {end}")

            if type(cost) is not int or cost < 0:
                raise ValueError("Road cost must be a nonnegative integer.")

            # Campus roads in our map are two-way.
            self.neighbors[start].append((end, cost))
            self.neighbors[end].append((start, cost))

    def shortest_path(self, start, end):
        if start not in self.neighbors or end not in self.neighbors:
            raise ValueError("Unknown start or destination.")

        distance = {vertex: float("inf") for vertex in self.neighbors}
        previous = {}
        visited = set()
        distance[start] = 0

        while True:
            # Choose the unvisited vertex with the smallest known distance.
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
                new_distance = distance[current] + road_cost

                if new_distance < distance[neighbor]:
                    distance[neighbor] = new_distance
                    previous[neighbor] = current

        path = [end]
        while path[-1] != start:
            path.append(previous[path[-1]])

        path.reverse()
        return path, distance[end]