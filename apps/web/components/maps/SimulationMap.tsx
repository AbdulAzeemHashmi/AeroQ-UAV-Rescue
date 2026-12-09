"use client";

import L from "leaflet";
import { MapContainer, Polygon, Polyline, Popup, TileLayer, CircleMarker } from "react-leaflet";

interface SimulationMapProps {
  center: { lat: number; lon: number };
  obstacles: any[];
  noFlyZones: any[];
  hazardZones: any[];
  drones: any[];
  targets: any[];
}

export function SimulationMap({
  center,
  obstacles,
  noFlyZones,
  hazardZones,
  drones,
  targets,
}: SimulationMapProps) {
  return (
    <MapContainer
      center={[center.lat, center.lon]}
      zoom={15}
      className="w-full h-[520px] rounded-xl border border-slate-200 z-0"
    >
      <TileLayer
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />

      {/* Obstacles */}
      {obstacles.map((obs: any) => (
        <Polygon
          key={obs.id}
          positions={obs.polygon}
          pathOptions={{ color: "#64748b", fillColor: "#475569", fillOpacity: 0.45 }}
        >
          <Popup>Obstacle: {obs.name}</Popup>
        </Polygon>
      ))}

      {/* No-Fly Zones */}
      {noFlyZones.map((nfz: any) => (
        <Polygon
          key={nfz.id}
          positions={nfz.polygon}
          pathOptions={{ color: "#ef4444", fillColor: "#dc2626", fillOpacity: 0.3, dashArray: "6 4" }}
        >
          <Popup>No-Fly Zone: {nfz.name}</Popup>
        </Polygon>
      ))}

      {/* Hazard Zones */}
      {hazardZones.map((hz: any) => (
        <Polygon
          key={hz.id}
          positions={hz.polygon}
          pathOptions={{ color: "#f59e0b", fillColor: "#d97706", fillOpacity: 0.25 }}
        >
          <Popup>Hazard Zone: {hz.name} (Risk x{hz.risk_multiplier})</Popup>
        </Polygon>
      ))}

      {/* Planned A* Routes */}
      {drones.map(
        (d: any) =>
          d.route &&
          d.route.length > 1 && (
            <Polyline
              key={`route-${d.id}`}
              positions={d.route}
              pathOptions={{
                color: d.status === "Degraded" || d.status === "Critical" ? "#f59e0b" : "#22d3ee",
                weight: 3,
                opacity: 0.85,
                dashArray: d.status === "Degraded" ? "4 6" : undefined,
              }}
            />
          )
      )}

      {/* Rescue Targets */}
      {targets.map((t: any) => {
        const color =
          t.status === "rescued" ? "#10b981" : t.status === "assigned" ? "#38bdf8" : "#f43f5e";
        return (
          <CircleMarker
            key={t.id}
            center={[t.lat, t.lon]}
            radius={8}
            pathOptions={{ color, fillColor: color, fillOpacity: 0.85 }}
          >
            <Popup>
              <div className="text-xs">
                <strong>{t.name}</strong>
                <div>Status: {t.status}</div>
                <div>Priority: {t.priority}/5</div>
                <div>Thermal Req: {t.thermal_required ? "Yes" : "No"}</div>
              </div>
            </Popup>
          </CircleMarker>
        );
      })}

      {/* Drones */}
      {drones.map((d: any) => {
        const color =
          d.status === "Degraded" || d.status === "Critical"
            ? "#f59e0b"
            : d.status === "In Flight"
            ? "#06b6d4"
            : "#a855f7";
        return (
          <CircleMarker
            key={d.id}
            center={[d.lat, d.lon]}
            radius={7}
            pathOptions={{ color: "#ffffff", weight: 2, fillColor: color, fillOpacity: 1 }}
          >
            <Popup>
              <div className="text-xs">
                <strong>{d.drone_name}</strong>
                <div>Status: {d.status}</div>
                <div>Battery: {d.battery_pct}%</div>
                <div>Health: {Math.round(d.health_score * 100)}%</div>
                <div>Temp: {d.motor_temperature}°C | Vib: {d.vibration}</div>
              </div>
            </Popup>
          </CircleMarker>
        );
      })}
    </MapContainer>
  );
}
