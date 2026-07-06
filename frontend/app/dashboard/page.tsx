"use client";

import React, { useEffect, useState } from "react";
import dynamic from "next/dynamic";
import Link from "next/link";
import {
  ShieldAlert,
  Activity,
  Users,
  RefreshCw,
  TrendingUp,
  AlertTriangle,
  CheckCircle2,
  Clock,
  BarChart3,
  Sparkles,
  ArrowLeft,
  Radio,
  Layers,
  Search
} from "lucide-react";
import Charts from "@/components/Charts";
import AlertFeed from "@/components/AlertFeed";
import ChatPanel from "@/components/ChatPanel";

// Dynamically import MapComponent with SSR disabled
const MapComponent = dynamic(() => import("@/components/Map"), {
  ssr: false,
  loading: () => (
    <div className="w-full h-[500px] rounded-2xl bg-secondary/30 border border-border flex flex-col items-center justify-center text-muted-foreground gap-3 animate-pulse">
      <Activity className="w-8 h-8 text-indigo-400 animate-bounce" />
      <span className="text-sm font-medium">Loading Live Municipal GIS Triage Map...</span>
    </div>
  ),
});

export default function StaffDashboardPage() {
  const [stats, setStats] = useState<any>(null);
  const [complaints, setComplaints] = useState<any[]>([]);
  const [forecasts, setForecasts] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [scanning, setScanning] = useState(false);
  const [selectedTicket, setSelectedTicket] = useState<any>(null);

  const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

  const fetchAllData = async (silent = false) => {
    if (!silent) setLoading(true);
    try {
      const [statsRes, compRes, fcRes] = await Promise.all([
        fetch(`${apiUrl}/analytics/stats`),
        fetch(`${apiUrl}/complaints?limit=100`),
        fetch(`${apiUrl}/analytics/forecast`),
      ]);

      if (statsRes.ok) {
        const statsData = await statsRes.json();
        setStats(statsData);
      }
      if (compRes.ok) {
        const compData = await compRes.json();
        setComplaints(compData.items || []);
      }
      if (fcRes.ok) {
        const fcData = await fcRes.json();
        setForecasts(fcData.forecasts || []);
      }
    } catch (err) {
      console.error("Failed to load command center dashboard data:", err);
    } finally {
      if (!silent) setLoading(false);
    }
  };

  useEffect(() => {
    fetchAllData();
    // Poll data every 15 seconds
    const interval = setInterval(() => fetchAllData(true), 15000);
    return () => clearInterval(interval);
  }, []);

  const handleTriggerAnomalyScan = async () => {
    setScanning(true);
    try {
      const res = await fetch(`${apiUrl}/analytics/anomaly?lookback_days=14&z_threshold=2.5`, {
        method: "POST",
      });
      if (res.ok) {
        const data = await res.json();
        alert(`Anomaly scan completed! Detected ${data.anomalies_detected} volume surge spikes.`);
        fetchAllData(true);
      }
    } catch (err) {
      alert("Failed to run anomaly scan.");
    } finally {
      setScanning(false);
    }
  };

  const kpi = stats?.kpi || { total: 0, open: 0, resolved: 0, emergencies: 0, unacknowledged_alerts: 0, resolution_rate: 0 };
  const byCategory = stats?.breakdowns?.by_category || [];
  const byZone = stats?.breakdowns?.by_zone || [];

  return (
    <div className="min-h-screen bg-background text-foreground flex flex-col selection:bg-indigo-500/30">
      {/* Top Navigation Bar */}
      <header className="sticky top-0 z-[1000] w-full border-b border-border/80 bg-background/80 backdrop-blur-xl px-4 sm:px-8 py-3 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <Link
            href="/"
            className="p-2 rounded-xl bg-secondary/60 hover:bg-secondary border border-border text-foreground transition-all"
            title="Back to Home"
          >
            <ArrowLeft className="w-4 h-4" />
          </Link>
          <div className="flex items-center gap-2 font-black text-lg sm:text-xl tracking-tight bg-gradient-to-r from-amber-400 via-orange-400 to-red-400 bg-clip-text text-transparent">
            <ShieldAlert className="w-6 h-6 text-amber-500 animate-pulse" />
            CivicPulse AI
            <span className="text-xs font-bold px-2.5 py-0.5 rounded-full bg-amber-500/20 text-amber-400 border border-amber-500/30">
              Staff Command Center
            </span>
          </div>
        </div>

        <div className="flex items-center gap-2 sm:gap-3">
          <button
            onClick={handleTriggerAnomalyScan}
            disabled={scanning || loading}
            className="px-3 py-1.5 rounded-xl bg-red-600/20 hover:bg-red-600/30 text-red-400 border border-red-500/40 text-xs font-semibold transition-all flex items-center gap-1.5 disabled:opacity-50"
            title="Run statistical z-score scan across all zones"
          >
            <TrendingUp className={`w-3.5 h-3.5 ${scanning ? "animate-spin" : ""}`} />
            <span className="hidden md:inline">Scan Anomaly Spikes</span>
          </button>

          <button
            onClick={() => fetchAllData()}
            disabled={loading}
            className="p-2 rounded-xl bg-secondary/80 hover:bg-secondary text-foreground transition-all border border-border flex items-center gap-1.5 text-xs font-semibold"
            title="Refresh All KPIs"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin" : ""}`} />
            <span className="hidden sm:inline">Refresh</span>
          </button>

          <Link
            href="/citizen"
            className="px-3.5 py-1.5 rounded-xl bg-primary hover:bg-primary/90 text-primary-foreground text-xs font-semibold transition-all flex items-center gap-1.5 shadow"
          >
            <Users className="w-3.5 h-3.5" />
            <span className="hidden sm:inline">Citizen Portal</span>
          </Link>
        </div>
      </header>

      {/* Main Grid Content */}
      <main className="flex-1 p-4 sm:p-6 lg:p-8 space-y-6 max-w-[1600px] mx-auto w-full">
        {/* KPI Banner Grid */}
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3 sm:gap-4">
          <div className="p-4 rounded-2xl bg-secondary/30 border border-border/80 flex flex-col justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-muted-foreground flex items-center justify-between">
              Total Requests <Layers className="w-4 h-4 text-blue-400" />
            </span>
            <div className="text-2xl sm:text-3xl font-black text-foreground mt-2">{kpi.total}</div>
            <span className="text-[10px] text-muted-foreground mt-1">All historical tickets</span>
          </div>

          <div className="p-4 rounded-2xl bg-secondary/30 border border-border/80 flex flex-col justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-muted-foreground flex items-center justify-between">
              Open / Actionable <Clock className="w-4 h-4 text-amber-400" />
            </span>
            <div className="text-2xl sm:text-3xl font-black text-amber-400 mt-2">{kpi.open}</div>
            <span className="text-[10px] text-muted-foreground mt-1">Pending dispatch / WIP</span>
          </div>

          <div className="p-4 rounded-2xl bg-secondary/30 border border-border/80 flex flex-col justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-muted-foreground flex items-center justify-between">
              Resolved <CheckCircle2 className="w-4 h-4 text-emerald-400" />
            </span>
            <div className="text-2xl sm:text-3xl font-black text-emerald-400 mt-2">{kpi.resolved}</div>
            <span className="text-[10px] text-muted-foreground mt-1">Completed SLA closures</span>
          </div>

          <div className="p-4 rounded-2xl bg-red-950/20 border border-red-500/30 flex flex-col justify-between shadow-lg shadow-red-500/5">
            <span className="text-xs font-semibold uppercase tracking-wider text-red-400 flex items-center justify-between">
              Emergencies <AlertTriangle className="w-4 h-4 text-red-400 animate-bounce" />
            </span>
            <div className="text-2xl sm:text-3xl font-black text-red-400 mt-2 animate-pulse">{kpi.emergencies}</div>
            <span className="text-[10px] text-red-300/80 mt-1">Immediate priority dispatch</span>
          </div>

          <div className="p-4 rounded-2xl bg-secondary/30 border border-border/80 flex flex-col justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-muted-foreground flex items-center justify-between">
              Unacknowledged <Radio className="w-4 h-4 text-orange-400" />
            </span>
            <div className="text-2xl sm:text-3xl font-black text-orange-400 mt-2">{kpi.unacknowledged_alerts}</div>
            <span className="text-[10px] text-muted-foreground mt-1">Active AI command alerts</span>
          </div>

          <div className="p-4 rounded-2xl bg-secondary/30 border border-border/80 flex flex-col justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-muted-foreground flex items-center justify-between">
              Resolution Rate <BarChart3 className="w-4 h-4 text-indigo-400" />
            </span>
            <div className="text-2xl sm:text-3xl font-black text-indigo-400 mt-2">{kpi.resolution_rate}%</div>
            <span className="text-[10px] text-muted-foreground mt-1">SLA efficiency metric</span>
          </div>
        </div>

        {/* 2-Column Responsive Dashboard Layout */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* Left Column (8 cols): GIS Map & Analytics Charts */}
          <div className="lg:col-span-8 space-y-6">
            <MapComponent complaints={complaints} onSelectComplaint={(c) => setSelectedTicket(c)} />
            <Charts categoryData={byCategory} zoneData={byZone} forecastData={forecasts} />
          </div>

          {/* Right Column (4 cols): Live Alert Feed & Conversational AI Assistant */}
          <div className="lg:col-span-4 space-y-6">
            <AlertFeed />
            <ChatPanel />
          </div>
        </div>

        {/* Selected Ticket Modal Detail */}
        {selectedTicket && (
          <div className="fixed inset-0 z-[2000] bg-black/70 backdrop-blur-sm flex items-center justify-center p-4">
            <div className="bg-card border border-border rounded-3xl p-6 max-w-lg w-full shadow-2xl space-y-4 animate-scale-up">
              <div className="flex items-center justify-between border-b border-border/50 pb-3">
                <div className="flex items-center gap-2">
                  <span className="text-lg font-bold text-foreground">Ticket #{selectedTicket.complaint_id}</span>
                  <span className="px-2.5 py-0.5 rounded-full bg-indigo-500/20 text-indigo-300 text-xs font-semibold border border-indigo-500/30">
                    {selectedTicket.status}
                  </span>
                </div>
                <button
                  onClick={() => setSelectedTicket(null)}
                  className="p-1 rounded-lg bg-secondary hover:bg-secondary/80 text-muted-foreground hover:text-foreground text-sm font-bold"
                >
                  ✕
                </button>
              </div>

              <div className="space-y-3 text-xs">
                <div className="grid grid-cols-2 gap-2">
                  <div className="p-2.5 rounded-xl bg-secondary/40 border border-border/40">
                    <span className="text-muted-foreground block text-[10px]">Category</span>
                    <strong className="text-foreground">{selectedTicket.category}</strong>
                  </div>
                  <div className="p-2.5 rounded-xl bg-secondary/40 border border-border/40">
                    <span className="text-muted-foreground block text-[10px]">Urgency Score</span>
                    <strong className={selectedTicket.urgency_score >= 8 ? "text-red-400 font-bold" : "text-emerald-400 font-bold"}>
                      {selectedTicket.urgency_score}/10
                    </strong>
                  </div>
                </div>

                <div className="p-3 rounded-xl bg-background/60 border border-border/50 text-foreground">
                  <span className="text-muted-foreground block text-[10px] mb-1">Citizen Description:</span>
                  {selectedTicket.raw_text}
                </div>

                {selectedTicket.ai_summary && (
                  <div className="p-3 rounded-xl bg-indigo-950/30 border border-indigo-500/30 text-indigo-200">
                    <span className="text-indigo-300 font-bold block text-[10px] mb-1 flex items-center gap-1">
                      <Sparkles className="w-3.5 h-3.5 text-indigo-400" /> AI Triage Synthesis:
                    </span>
                    {selectedTicket.ai_summary}
                  </div>
                )}

                {selectedTicket.image_url && (
                  <div className="rounded-xl overflow-hidden border border-border max-h-48">
                    <img src={selectedTicket.image_url} alt="Ticket attachment" className="w-full object-cover" />
                  </div>
                )}
              </div>

              <div className="pt-2 border-t border-border/40 flex justify-end">
                <button
                  onClick={() => setSelectedTicket(null)}
                  className="px-5 py-2 rounded-xl bg-primary text-primary-foreground font-semibold text-xs transition-all shadow"
                >
                  Close Inspection
                </button>
              </div>
            </div>
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="w-full border-t border-border/40 py-6 text-center text-xs text-muted-foreground/80 bg-background/50">
        CivicPulse AI Command Center • Built with Next.js 14, Tailwind CSS, Recharts, Leaflet, and FastAPI • Municipal Intelligence Engine
      </footer>
    </div>
  );
}
