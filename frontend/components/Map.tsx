"use client";

import React, { useEffect, useState } from "react";
import "leaflet/dist/leaflet.css";
import { AlertTriangle, MapPin, Sparkles } from "lucide-react";

interface MapProps {
  complaints: any[];
  onSelectComplaint?: (complaint: any) => void;
}

export default function MapComponent({ complaints = [], onSelectComplaint }: MapProps) {
  const [isMounted, setIsMounted] = useState(false);
  const [LeafletComponents, setLeafletComponents] = useState<any>(null);

  useEffect(() => {
    setIsMounted(true);
    // Dynamically import Leaflet and React-Leaflet to avoid SSR window issues
    Promise.all([
      import("leaflet"),
      import("react-leaflet")
    ]).then(([L, RL]) => {
      // Fix marker icon issue in Leaflet
      delete (L.Icon.Default.prototype as any)._getIconUrl;
      L.Icon.Default.mergeOptions({
        iconRetinaUrl: "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png",
        iconUrl: "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png",
        shadowUrl: "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png",
      });

      setLeafletComponents({
        MapContainer: RL.MapContainer,
        TileLayer: RL.TileLayer,
        CircleMarker: RL.CircleMarker,
        Popup: RL.Popup,
      });
    });
  }, []);

  if (!isMounted || !LeafletComponents) {
    return (
      <div className="w-full h-[400px] sm:h-[500px] rounded-2xl bg-secondary/30 border border-border flex flex-col items-center justify-center text-muted-foreground gap-3 animate-pulse">
        <MapPin className="w-8 h-8 text-indigo-400 animate-bounce" />
        <span className="text-sm font-medium">Initializing Live Municipal GIS Map...</span>
      </div>
    );
  }

  const { MapContainer, TileLayer, CircleMarker, Popup } = LeafletComponents;

  // Filter complaints that have coordinates
  const validComplaints = complaints.filter((c) => c.lat !== null && c.lon !== null && c.lat !== undefined && c.lon !== undefined);

  // Default center: NYC coordinates (approx 40.7128, -74.0060) if no valid coordinates
  const centerLat = validComplaints.length > 0 ? validComplaints[0].lat : 40.7128;
  const centerLon = validComplaints.length > 0 ? validComplaints[0].lon : -74.0060;

  const getMarkerColor = (urgency: number, isEmergency: boolean) => {
    if (isEmergency || urgency >= 8) return "#ef4444"; // Red
    if (urgency >= 5) return "#f97316"; // Orange
    return "#10b981"; // Green
  };

  return (
    <div className="relative w-full h-[400px] sm:h-[500px] rounded-2xl overflow-hidden border border-border/80 shadow-2xl bg-card">
      <div className="absolute top-4 left-4 z-[400] bg-background/90 backdrop-blur-md px-3.5 py-1.5 rounded-xl border border-border/60 shadow-lg text-xs font-semibold flex items-center gap-2">
        <span className="w-2.5 h-2.5 rounded-full bg-emerald-500 animate-ping" />
        <span>Live GIS Triage Feed ({validComplaints.length} Geotagged)</span>
      </div>

      <MapContainer center={[centerLat, centerLon]} zoom={12} scrollWheelZoom={false} className="w-full h-full z-10">
        <TileLayer
          attribution='&copy; <a href="https://carto.com/">CARTO</a>'
          url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
        />

        {validComplaints.map((c) => {
          const color = getMarkerColor(c.urgency_score, c.is_emergency);
          return (
            <CircleMarker
              key={c.complaint_id}
              center={[c.lat, c.lon]}
              radius={c.urgency_score >= 8 ? 10 : 7}
              pathOptions={{
                color: color,
                fillColor: color,
                fillOpacity: 0.7,
                weight: 2,
              }}
            >
              <Popup className="custom-popup">
                <div className="p-2 space-y-2 text-xs max-w-xs text-foreground bg-card rounded-lg">
                  <div className="flex items-center justify-between gap-2 border-b border-border/50 pb-1.5">
                    <strong className="text-sm font-bold text-foreground">Ticket #{c.complaint_id}</strong>
                    <span
                      className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                        c.urgency_score >= 8
                          ? "bg-red-500/20 text-red-400"
                          : c.urgency_score >= 5
                          ? "bg-amber-500/20 text-amber-400"
                          : "bg-emerald-500/20 text-emerald-400"
                      }`}
                    >
                      Urgency: {c.urgency_score}/10
                    </span>
                  </div>

                  <div>
                    <span className="text-muted-foreground block text-[10px]">Category</span>
                    <strong className="text-foreground">{c.category}</strong>
                  </div>

                  <p className="text-muted-foreground bg-secondary/50 p-2 rounded italic text-[11px] line-clamp-3">
                    "{c.ai_summary || c.raw_text}"
                  </p>

                  {c.image_url && (
                    <div className="rounded overflow-hidden border border-border/60 max-h-28">
                      <img src={c.image_url} alt="Attachment preview" className="w-full object-cover" />
                    </div>
                  )}

                  {c.is_emergency && (
                    <div className="text-red-400 font-bold flex items-center gap-1 text-[10px]">
                      <AlertTriangle className="w-3.5 h-3.5" />
                      EMERGENCY FLAGGED
                    </div>
                  )}

                  <div className="pt-1 border-t border-border/40 flex justify-end">
                    <button
                      onClick={() => onSelectComplaint && onSelectComplaint(c)}
                      className="px-2 py-1 rounded bg-primary text-primary-foreground font-semibold text-[10px] hover:bg-primary/90 transition-all"
                    >
                      View Details
                    </button>
                  </div>
                </div>
              </Popup>
            </CircleMarker>
          );
        })}
      </MapContainer>
    </div>
  );
}
