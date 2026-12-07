"""Risk-aware A* pathfinder on a discretized geographical grid."""

import heapq
import math
from dataclasses import dataclass

from aeroq.routing.collision_checker import is_blocked_point, point_hazard_multiplier
from aeroq.routing.energy_model import estimate_flight_energy_pct, haversine_meters


@dataclass
class RouteResult:
    feasible: bool
    waypoints: list[list[float]]  # [[lat, lon], ...]
    distance_m: float
    estimated_time_s: float
    estimated_energy_pct: float
    risk_score: float
    reason: str = ""


class AStarRoutePlanner:
    """2D grid A* planner avoiding obstacles/no-fly zones and penalizing hazards."""

    def __init__(
        self,
        bounds: dict[str, float],
        obstacles: list[dict] | None = None,
        no_fly_zones: list[dict] | None = None,
        hazard_zones: list[dict] | None = None,
        grid_size: int = 40,
    ) -> None:
        self.min_lat = float(bounds.get("min_lat", 37.75))
        self.max_lat = float(bounds.get("max_lat", 37.77))
        self.min_lon = float(bounds.get("min_lon", -122.43))
        self.max_lon = float(bounds.get("max_lon", -122.41))
        self.obstacles = obstacles or []
        self.no_fly_zones = no_fly_zones or []
        self.hazard_zones = hazard_zones or []
        self.grid_size = max(10, grid_size)

        self.dlat = (self.max_lat - self.min_lat) / self.grid_size
        self.dlon = (self.max_lon - self.min_lon) / self.grid_size

        # Precompute blocked cells and risk multipliers
        self.blocked: set[tuple[int, int]] = set()
        self.risk_grid: dict[tuple[int, int], float] = {}
        for r in range(self.grid_size + 1):
            for c in range(self.grid_size + 1):
                lat, lon = self._to_latlon(r, c)
                if is_blocked_point(lat, lon, self.obstacles, self.no_fly_zones):
                    self.blocked.add((r, c))
                else:
                    mult = point_hazard_multiplier(lat, lon, self.hazard_zones)
                    if mult > 1.0:
                        self.risk_grid[(r, c)] = mult

    def _to_cell(self, lat: float, lon: float) -> tuple[int, int]:
        r = round((lat - self.min_lat) / (self.dlat if self.dlat > 0 else 1e-6))
        c = round((lon - self.min_lon) / (self.dlon if self.dlon > 0 else 1e-6))
        r = max(0, min(self.grid_size, r))
        c = max(0, min(self.grid_size, c))
        return (r, c)

    def _to_latlon(self, r: int, c: int) -> tuple[float, float]:
        return (self.min_lat + r * self.dlat, self.min_lon + c * self.dlon)

    def _nearest_unblocked(self, cell: tuple[int, int]) -> tuple[int, int] | None:
        if cell not in self.blocked:
            return cell
        for radius in range(1, 5):
            for dr in range(-radius, radius + 1):
                for dc in range(-radius, radius + 1):
                    nr, nc = cell[0] + dr, cell[1] + dc
                    if 0 <= nr <= self.grid_size and 0 <= nc <= self.grid_size:
                        if (nr, nc) not in self.blocked:
                            return (nr, nc)
        return None

    def plan_route(
        self,
        start_lat: float,
        start_lon: float,
        end_lat: float,
        end_lon: float,
        flight_speed_mps: float = 16.0,
        max_range_m: float = 8500.0,
        payload_kg: float = 2.0,
        wind_speed_mps: float = 5.0,
    ) -> RouteResult:
        start_cell_raw = self._to_cell(start_lat, start_lon)
        end_cell_raw = self._to_cell(end_lat, end_lon)

        if end_cell_raw in self.blocked:
            return RouteResult(
                feasible=False,
                waypoints=[],
                distance_m=0.0,
                estimated_time_s=0.0,
                estimated_energy_pct=0.0,
                risk_score=1.0,
                reason="Destination lies inside an obstacle or no-fly zone.",
            )

        start_cell = self._nearest_unblocked(start_cell_raw)
        if start_cell is None:
            return RouteResult(
                feasible=False,
                waypoints=[],
                distance_m=0.0,
                estimated_time_s=0.0,
                estimated_energy_pct=0.0,
                risk_score=1.0,
                reason="Start position is completely surrounded by blocked zones.",
            )

        neighbors = [
            (-1, 0, 1.0),
            (1, 0, 1.0),
            (0, -1, 1.0),
            (0, 1, 1.0),
            (-1, -1, math.sqrt(2)),
            (-1, 1, math.sqrt(2)),
            (1, -1, math.sqrt(2)),
            (1, 1, math.sqrt(2)),
        ]

        open_heap: list[tuple[float, tuple[int, int]]] = [(0.0, start_cell)]
        came_from: dict[tuple[int, int], tuple[int, int]] = {}
        g_score: dict[tuple[int, int], float] = {start_cell: 0.0}
        closed: set[tuple[int, int]] = set()

        def heuristic(a: tuple[int, int], b: tuple[int, int]) -> float:
            return math.hypot(b[0] - a[0], b[1] - a[1])

        found = False
        while open_heap:
            _, current = heapq.heappop(open_heap)
            if current == end_cell_raw:
                found = True
                break
            if current in closed:
                continue
            closed.add(current)

            for dr, dc, step_cost in neighbors:
                nr, nc = current[0] + dr, current[1] + dc
                if not (0 <= nr <= self.grid_size and 0 <= nc <= self.grid_size):
                    continue
                nxt = (nr, nc)
                if nxt in self.blocked or nxt in closed:
                    continue

                risk_mult = self.risk_grid.get(nxt, 1.0)
                tentative_g = g_score[current] + step_cost * risk_mult
                if tentative_g < g_score.get(nxt, float("inf")):
                    came_from[nxt] = current
                    g_score[nxt] = tentative_g
                    f_val = tentative_g + heuristic(nxt, end_cell_raw)
                    heapq.heappush(open_heap, (f_val, nxt))

        if not found:
            return RouteResult(
                feasible=False,
                waypoints=[],
                distance_m=0.0,
                estimated_time_s=0.0,
                estimated_energy_pct=0.0,
                risk_score=1.0,
                reason="No feasible path found around obstacles and no-fly zones.",
            )

        # Reconstruct path
        cells: list[tuple[int, int]] = []
        curr = end_cell_raw
        while curr != start_cell:
            cells.append(curr)
            curr = came_from[curr]
        cells.append(start_cell)
        cells.reverse()

        waypoints: list[list[float]] = [[start_lat, start_lon]]
        for r, c in cells[1:-1]:
            lat, lon = self._to_latlon(r, c)
            waypoints.append([round(lat, 6), round(lon, 6)])
        waypoints.append([end_lat, end_lon])

        total_dist = 0.0
        hazard_hits = 0
        for i in range(len(waypoints) - 1):
            total_dist += haversine_meters(
                waypoints[i][0], waypoints[i][1], waypoints[i + 1][0], waypoints[i + 1][1]
            )
            if point_hazard_multiplier(waypoints[i][0], waypoints[i][1], self.hazard_zones) > 1.0:
                hazard_hits += 1

        speed = max(1.0, flight_speed_mps)
        est_time = total_dist / speed
        est_energy = estimate_flight_energy_pct(
            total_dist,
            max_range_m=max_range_m,
            payload_kg=payload_kg,
            wind_speed_mps=wind_speed_mps,
        )
        risk_score = min(1.0, hazard_hits / max(1, len(waypoints)))

        return RouteResult(
            feasible=True,
            waypoints=waypoints,
            distance_m=round(total_dist, 2),
            estimated_time_s=round(est_time, 2),
            estimated_energy_pct=est_energy,
            risk_score=round(risk_score, 3),
        )
