"use client";

import { useEffect, useRef, useState } from "react";
import type { ShipmentSummary } from "@/lib/types";
import { DEMO_WAREHOUSES } from "@/lib/demo-data";

interface CorridorMapProps {
  shipment: ShipmentSummary;
}

const MAP_STYLE =
  process.env.NEXT_PUBLIC_MAP_STYLE_URL ?? "https://tiles.openfreemap.org/styles/liberty";

export function CorridorMap({ shipment }: CorridorMapProps) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const [mapError, setMapError] = useState(false);

  useEffect(() => {
    let map: import("maplibre-gl").Map | null = null;
    let cancelled = false;

    async function init() {
      if (!containerRef.current) return;
      try {
        const maplibregl = (await import("maplibre-gl")).default;
        if (cancelled || !containerRef.current) return;

        map = new maplibregl.Map({
          container: containerRef.current,
          style: MAP_STYLE,
          center: [85.16, 25.63],
          zoom: 11,
        });

        map.on("error", () => {
          setMapError(true);
        });

        map.on("load", () => {
          if (!map) return;

          // Delayed original route
          map.addSource("delayed-route", {
            type: "geojson",
            data: {
              type: "Feature",
              properties: {},
              geometry: {
                type: "LineString",
                coordinates: [
                  [85.1489, 25.6892],
                  [85.2146, 25.6858],
                  [85.2055, 25.6355],
                  [85.1376, 25.5941],
                ],
              },
            },
          });
          map.addLayer({
            id: "delayed-route-line",
            type: "line",
            source: "delayed-route",
            paint: {
              "line-color": "#f97316",
              "line-width": 4,
              "line-opacity": 0.9,
            },
          });

          // Emerald alternative bypass route
          map.addSource("bypass-route", {
            type: "geojson",
            data: {
              type: "Feature",
              properties: {},
              geometry: {
                type: "LineString",
                coordinates: [
                  [85.1489, 25.6892],
                  [85.1719, 25.6207],
                  [85.1376, 25.5941],
                ],
              },
            },
          });
          map.addLayer({
            id: "bypass-route-line",
            type: "line",
            source: "bypass-route",
            paint: {
              "line-color": "#10b981",
              "line-width": 3,
              "line-dasharray": [2, 2],
            },
          });

          // Active truck marker
          new maplibregl.Marker({ color: "#ef4444" })
            .setLngLat([shipment.currentLng, shipment.currentLat])
            .setPopup(
              new maplibregl.Popup({ offset: 20 }).setText(
                `${shipment.shipmentCode}: ${shipment.currentTempC}°C (${shipment.riskLevel.toUpperCase()})`
              )
            )
            .addTo(map);

          // Cold storage hubs
          for (const wh of DEMO_WAREHOUSES) {
            new maplibregl.Marker({ color: "#10b981" })
              .setLngLat([wh.lng, wh.lat])
              .setPopup(
                new maplibregl.Popup({ offset: 20 }).setText(
                  `${wh.name} · ${wh.availableCapacityKg} kg free`
                )
              )
              .addTo(map);
          }
        });
      } catch {
        setMapError(true);
      }
    }

    init();
    return () => {
      cancelled = true;
      map?.remove();
    };
  }, [shipment.currentLat, shipment.currentLng, shipment.currentTempC, shipment.riskLevel, shipment.shipmentCode]);

  return (
    <div className="relative h-[340px] w-full overflow-hidden rounded-xl border border-slate-800 bg-[#0d1626]">
      <div ref={containerRef} className="h-full w-full" />
      <div className="pointer-events-none absolute left-3 top-3 flex flex-wrap gap-2">
        <span className="rounded-md bg-[#0b1220]/85 px-2 py-1 text-[11px] font-medium text-slate-200 ring-1 ring-slate-700">
          Bihar → Patna Corridor (OpenFreeMap · No API Key)
        </span>
        <span className="rounded-md bg-orange-500/20 px-2 py-1 text-[11px] text-orange-300 ring-1 ring-orange-500/40">
          — Original Route
        </span>
        <span className="rounded-md bg-emerald-500/20 px-2 py-1 text-[11px] text-emerald-300 ring-1 ring-emerald-500/40">
          -- Alt Bypass
        </span>
      </div>
      {mapError ? (
        <div className="absolute bottom-3 left-3 right-3 rounded-lg bg-[#0b1220]/90 px-3 py-2 text-[11px] text-amber-300 ring-1 ring-amber-500/30">
          Map tiles unreachable offline — showing corridor overlay mode. Connect to internet or set
          NEXT_PUBLIC_MAP_STYLE_URL to a local PMTiles server.
        </div>
      ) : null}
    </div>
  );
}
