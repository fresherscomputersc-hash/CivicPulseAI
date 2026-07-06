"use client";

import React, { useEffect, useState } from "react";
import { AlertTriangle, CheckCircle, Bell, RefreshCw, ShieldAlert, TrendingUp, Radio } from "lucide-react";

interface AlertItem {
  alert_id: number;
  type: string;
  category?: string;
  zone_id?: number;
  zone_name?: string;
  related_complaint_id?: number;
  message: string;
  severity: string;
  acknowledged: boolean;
  created_at?: string;
}

export default function AlertFeed() {
  const [alerts, setAlerts] = useState<AlertItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [acknowledgingId, setAcknowledgingId] = useState<number | null>(null);

  const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

  const fetchAlerts = async (silent = false) => {
    if (!silent) setLoading(true);
    try {
      const res = await fetch(`${apiUrl}/api/alerts?limit=30`);
      if (res.ok) {
        const data = await res.json();
        setAlerts(data.items || []);
      }
    } catch (err) {
      console.error("Failed to fetch live alerts:", err);
    } finally {
      if (!silent) setLoading(false);
    }
  };

  useEffect(() => {
    fetchAlerts();
    // Poll for live alerts every 10 seconds
    const interval = setInterval(() => fetchAlerts(true), 10000);
    return () => clearInterval(interval);
  }, []);

  const handleAcknowledge = async (alertId: number) => {
    setAcknowledgingId(alertId);
    try {
      const res = await fetch(`${apiUrl}/api/alerts/${alertId}/acknowledge`, {
        method: "POST",
      });
      if (res.ok) {
        setAlerts((prev) =>
          prev.map((a) => (a.alert_id === alertId ? { ...a, acknowledged: true } : a))
        );
      }
    } catch (err) {
      console.error("Failed to acknowledge alert:", err);
    } finally {
      setAcknowledgingId(null);
    }
  };

  const unackCount = alerts.filter((a) => !a.acknowledged).length;

  return (
    <div className="w-full bg-card border border-border rounded-2xl p-5 shadow-2xl space-y-4 flex flex-col h-[480px]">
      <div className="flex items-center justify-between border-b border-border/50 pb-3">
        <div className="flex items-center gap-2">
          <div className="relative">
            <Bell className="w-5 h-5 text-amber-400" />
            {unackCount > 0 && (
              <span className="absolute -top-1 -right-1 w-2.5 h-2.5 rounded-full bg-red-500 animate-ping" />
            )}
          </div>
          <div>
            <h3 className="text-lg font-bold text-foreground flex items-center gap-2">
              Live Command Alert Feed
            </h3>
            <span className="text-xs text-muted-foreground flex items-center gap-1.5">
              <Radio className="w-3 h-3 text-emerald-400 animate-pulse" />
              Automated Triage & Anomaly Surge Monitor
            </span>
          </div>
        </div>

        <div className="flex items-center gap-2">
          {unackCount > 0 && (
            <span className="px-2.5 py-0.5 rounded-full bg-red-500/20 border border-red-500/40 text-red-400 text-xs font-bold animate-pulse">
              {unackCount} Action Required
            </span>
          )}
          <button
            onClick={() => fetchAlerts()}
            disabled={loading}
            className="p-1.5 rounded-lg bg-secondary/60 hover:bg-secondary text-muted-foreground hover:text-foreground transition-all"
            title="Refresh Feed"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? "animate-spin" : ""}`} />
          </button>
        </div>
      </div>

      {/* Feed List */}
      <div className="flex-1 overflow-y-auto space-y-2.5 pr-1 custom-scrollbar">
        {alerts.length === 0 && !loading ? (
          <div className="flex flex-col items-center justify-center h-full text-muted-foreground text-xs gap-2 py-10">
            <CheckCircle className="w-8 h-8 text-emerald-500/50" />
            <span>No active system alerts or anomaly surges detected.</span>
          </div>
        ) : (
          alerts.map((a) => {
            const isCrit = a.severity === "critical";
            return (
              <div
                key={a.alert_id}
                className={`p-3.5 rounded-xl border transition-all ${
                  a.acknowledged
                    ? "bg-secondary/20 border-border/40 opacity-60"
                    : isCrit
                    ? "bg-red-950/20 border-red-500/40 shadow-lg shadow-red-500/5"
                    : "bg-amber-950/20 border-amber-500/40 shadow-lg shadow-amber-500/5"
                }`}
              >
                <div className="flex items-start justify-between gap-2 mb-1.5">
                  <div className="flex items-center gap-2">
                    {a.type === "anomaly" ? (
                      <TrendingUp className={`w-4 h-4 ${isCrit ? "text-red-400 animate-bounce" : "text-amber-400"}`} />
                    ) : (
                      <ShieldAlert className={`w-4 h-4 ${isCrit ? "text-red-400 animate-pulse" : "text-amber-400"}`} />
                    )}
                    <span className="text-xs font-bold uppercase tracking-wider text-foreground">
                      {a.type.replace("_", " ")}
                    </span>
                    <span
                      className={`text-[10px] font-extrabold uppercase px-1.5 py-0.5 rounded ${
                        isCrit ? "bg-red-500/20 text-red-400" : "bg-amber-500/20 text-amber-400"
                      }`}
                    >
                      {a.severity}
                    </span>
                  </div>

                  <span className="text-[10px] text-muted-foreground">
                    {a.created_at ? new Date(a.created_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }) : "Just now"}
                  </span>
                </div>

                <p className="text-xs text-foreground/90 font-medium leading-relaxed mb-2">
                  {a.message}
                </p>

                <div className="flex items-center justify-between pt-2 border-t border-border/30 text-[11px]">
                  <span className="text-muted-foreground">
                    Zone: <strong className="text-foreground">{a.zone_name || "Citywide"}</strong>
                    {a.related_complaint_id && (
                      <span className="ml-2">Ticket: #{a.related_complaint_id}</span>
                    )}
                  </span>

                  {a.acknowledged ? (
                    <span className="text-emerald-400 flex items-center gap-1 font-semibold text-[10px]">
                      <CheckCircle className="w-3.5 h-3.5" />
                      Acknowledged
                    </span>
                  ) : (
                    <button
                      onClick={() => handleAcknowledge(a.alert_id)}
                      disabled={acknowledgingId === a.alert_id}
                      className="px-2.5 py-1 rounded-lg bg-primary hover:bg-primary/90 text-primary-foreground font-semibold text-[10px] transition-all flex items-center gap-1 shadow"
                    >
                      {acknowledgingId === a.alert_id ? (
                        <RefreshCw className="w-3 h-3 animate-spin" />
                      ) : (
                        <span>Acknowledge</span>
                      )}
                    </button>
                  )}
                </div>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}
