"use client";

import React, { useState } from "react";
import { Search, Clock, CheckCircle2, AlertCircle, MapPin, Building, ShieldAlert, Sparkles, RefreshCw } from "lucide-react";

export default function StatusTracker() {
  const [complaintId, setComplaintId] = useState("");
  const [loading, setLoading] = useState(false);
  const [detail, setDetail] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!complaintId.trim()) return;
    setError(null);
    setLoading(true);
    setDetail(null);

    try {
      const res = await fetch(`${apiUrl}/complaints/${complaintId.trim()}`);
      if (!res.ok) {
        if (res.status === 404) throw new Error("Complaint ID not found. Please verify your tracking number.");
        throw new Error("Failed to retrieve complaint details.");
      }
      const data = await res.json();
      setDetail(data);
    } catch (err: any) {
      setError(err.message || "An error occurred while tracking ticket.");
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status: string) => {
    const s = status.toLowerCase();
    if (s === "resolved" || s === "closed") return "bg-emerald-500/20 text-emerald-400 border-emerald-500/30";
    if (s === "in progress" || s === "dispatched") return "bg-blue-500/20 text-blue-400 border-blue-500/30";
    return "bg-amber-500/20 text-amber-400 border-amber-500/30";
  };

  return (
    <div className="max-w-3xl mx-auto bg-card border border-border rounded-2xl p-6 shadow-2xl backdrop-blur-xl bg-opacity-80 space-y-6">
      <div className="border-b border-border/50 pb-4">
        <h2 className="text-2xl font-bold tracking-tight bg-gradient-to-r from-emerald-400 to-teal-400 bg-clip-text text-transparent flex items-center gap-2">
          <Clock className="w-6 h-6 text-emerald-400" />
          Track Service Request Status
        </h2>
        <p className="text-sm text-muted-foreground mt-1">
          Enter your citizen ticket ID to view real-time department progress and AI audit timeline.
        </p>
      </div>

      <form onSubmit={handleSearch} className="flex gap-3">
        <div className="relative flex-1">
          <Search className="w-4 h-4 text-muted-foreground absolute left-4 top-3.5" />
          <input
            type="number"
            value={complaintId}
            onChange={(e) => setComplaintId(e.target.value)}
            placeholder="Enter Ticket Number (e.g., 1 or 42)..."
            className="w-full pl-10 pr-4 py-3 rounded-xl bg-secondary/50 border border-border text-foreground placeholder:text-muted-foreground/60 focus:outline-none focus:ring-2 focus:ring-emerald-500/50 text-sm transition-all"
          />
        </div>
        <button
          type="submit"
          disabled={loading || !complaintId.trim()}
          className="px-6 py-3 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white font-semibold text-sm transition-all shadow-lg shadow-emerald-600/20 flex items-center gap-2 disabled:opacity-50"
        >
          {loading ? <RefreshCw className="w-4 h-4 animate-spin" /> : <span>Track</span>}
        </button>
      </form>

      {error && (
        <div className="p-4 rounded-xl bg-destructive/10 border border-destructive/30 text-destructive flex items-center gap-3 text-sm">
          <AlertCircle className="w-5 h-5 flex-shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {detail && (
        <div className="space-y-6 animate-fade-in pt-2">
          {/* Header Card */}
          <div className="p-5 rounded-2xl bg-secondary/30 border border-border space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <span className="text-lg font-bold text-foreground">Ticket #{detail.complaint_id}</span>
                <span className={`px-3 py-1 rounded-full text-xs font-semibold border ${getStatusColor(detail.status)}`}>
                  {detail.status}
                </span>
              </div>
              <span className="text-xs text-muted-foreground">
                Submitted: {detail.created_at ? new Date(detail.created_at).toLocaleString() : "N/A"}
              </span>
            </div>

            <p className="text-sm text-foreground bg-background/50 p-3 rounded-xl border border-border/40">
              {detail.raw_text}
            </p>

            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
              <div className="p-2.5 rounded-xl bg-background/40 border border-border/40">
                <span className="text-muted-foreground block text-[10px]">Category</span>
                <strong className="text-foreground">{detail.category}</strong>
              </div>
              <div className="p-2.5 rounded-xl bg-background/40 border border-border/40 flex items-center gap-1.5">
                <Building className="w-3.5 h-3.5 text-indigo-400 flex-shrink-0" />
                <div>
                  <span className="text-muted-foreground block text-[10px]">Department</span>
                  <strong className="text-indigo-300 truncate block">{detail.department_id ? `Dept #${detail.department_id}` : "Public Works"}</strong>
                </div>
              </div>
              <div className="p-2.5 rounded-xl bg-background/40 border border-border/40">
                <span className="text-muted-foreground block text-[10px]">Urgency Score</span>
                <strong className={detail.urgency_score >= 8 ? "text-red-400 font-bold" : "text-emerald-400 font-bold"}>
                  {detail.urgency_score}/10
                </strong>
              </div>
              <div className="p-2.5 rounded-xl bg-background/40 border border-border/40 flex items-center gap-1.5">
                <MapPin className="w-3.5 h-3.5 text-amber-400 flex-shrink-0" />
                <div>
                  <span className="text-muted-foreground block text-[10px]">Zone</span>
                  <strong className="text-foreground truncate block">{detail.zone_id ? `Zone #${detail.zone_id}` : "Citywide"}</strong>
                </div>
              </div>
            </div>
          </div>

          {/* AI Summary Banner */}
          {detail.ai_summary && (
            <div className="p-4 rounded-xl bg-indigo-950/20 border border-indigo-500/20 flex items-start gap-3 text-xs text-indigo-200">
              <Sparkles className="w-4 h-4 text-indigo-400 flex-shrink-0 mt-0.5" />
              <div>
                <strong className="text-indigo-300 block mb-0.5">AI Triage Command Summary:</strong>
                {detail.ai_summary}
              </div>
            </div>
          )}

          {/* Linked Alerts */}
          {detail.linked_alerts && detail.linked_alerts.length > 0 && (
            <div className="p-4 rounded-xl bg-red-950/20 border border-red-500/30 space-y-2">
              <span className="text-xs font-bold uppercase tracking-wider text-red-400 flex items-center gap-1.5">
                <ShieldAlert className="w-4 h-4 animate-pulse" />
                Command Center Emergency Alert Triggered
              </span>
              {detail.linked_alerts.map((a: any) => (
                <div key={a.alert_id} className="text-xs text-red-300 bg-red-950/40 p-2 rounded border border-red-500/20">
                  {a.message} (Severity: {a.severity.toUpperCase()})
                </div>
              ))}
            </div>
          )}

          {/* Timeline */}
          <div className="space-y-4">
            <h3 className="text-sm font-semibold uppercase tracking-wider text-muted-foreground">
              Resolution Audit Timeline
            </h3>
            <div className="relative pl-6 space-y-6 border-l-2 border-border/80 ml-2">
              {detail.status_history?.map((log: any, i: number) => (
                <div key={log.log_id || i} className="relative group">
                  <div className="absolute -left-[31px] top-0 w-4 h-4 rounded-full bg-emerald-500 border-4 border-card group-hover:scale-110 transition-transform" />
                  <div className="bg-secondary/20 p-3.5 rounded-xl border border-border/50 space-y-1">
                    <div className="flex items-center justify-between text-xs">
                      <strong className="text-foreground font-semibold">{log.status}</strong>
                      <span className="text-muted-foreground text-[11px]">
                        {log.changed_at ? new Date(log.changed_at).toLocaleString() : "Just now"}
                      </span>
                    </div>
                    {log.note && <p className="text-xs text-muted-foreground">{log.note}</p>}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
