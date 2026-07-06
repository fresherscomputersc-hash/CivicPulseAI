"use client";

import React, { useState } from "react";
import { Camera, Mic, MapPin, Send, Sparkles, AlertTriangle, CheckCircle2, RefreshCw, Eye } from "lucide-react";

export default function ComplaintForm() {
  const [rawText, setRawText] = useState("");
  const [citizenName, setCitizenName] = useState("");
  const [citizenContact, setCitizenContact] = useState("");
  const [imageFile, setImageFile] = useState<File | null>(null);
  const [audioFile, setAudioFile] = useState<File | null>(null);
  const [lat, setLat] = useState<number | null>(null);
  const [lon, setLon] = useState<number | null>(null);

  const [loadingPreview, setLoadingPreview] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [triagePreview, setTriagePreview] = useState<any>(null);
  const [submitResult, setSubmitResult] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

  const handleGetLocation = () => {
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (position) => {
          setLat(position.coords.latitude);
          setLon(position.coords.longitude);
        },
        (err) => {
          alert("Could not retrieve geolocation: " + err.message);
        }
      );
    } else {
      alert("Geolocation is not supported by your browser.");
    }
  };

  const handlePreviewTriage = async () => {
    if (!rawText.trim() && !imageFile && !audioFile) {
      setError("Please provide a description, image, or voice recording.");
      return;
    }
    setError(null);
    setLoadingPreview(true);
    setTriagePreview(null);

    try {
      const formData = new FormData();
      formData.append("raw_text", rawText);
      if (imageFile) formData.append("image", imageFile);
      if (audioFile) formData.append("audio", audioFile);

      const res = await fetch(`${apiUrl}/complaints/classify`, {
        method: "POST",
        body: formData,
      });
      if (!res.ok) throw new Error("Failed to preview classification");
      const data = await res.json();
      setTriagePreview(data.triage);
    } catch (err: any) {
      setError(err.message || "An error occurred during AI triage preview.");
    } finally {
      setLoadingPreview(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!rawText.trim() && !imageFile && !audioFile) {
      setError("Please provide a description, image, or voice recording.");
      return;
    }
    setError(null);
    setSubmitting(true);
    setSubmitResult(null);

    try {
      const formData = new FormData();
      formData.append("raw_text", rawText);
      formData.append("citizen_name", citizenName || "Anonymous Citizen");
      if (citizenContact) formData.append("citizen_contact", citizenContact);
      if (lat !== null) formData.append("lat", lat.toString());
      if (lon !== null) formData.append("lon", lon.toString());
      if (imageFile) formData.append("image", imageFile);
      if (audioFile) formData.append("audio", audioFile);

      const res = await fetch(`${apiUrl}/complaints/submit`, {
        method: "POST",
        body: formData,
      });
      if (!res.ok) throw new Error("Failed to submit complaint");
      const data = await res.json();
      setSubmitResult(data);
      setTriagePreview(data.triage);
    } catch (err: any) {
      setError(err.message || "An error occurred while submitting.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto bg-card border border-border rounded-2xl p-6 shadow-2xl backdrop-blur-xl bg-opacity-80 space-y-6">
      <div className="flex items-center justify-between border-b border-border/50 pb-4">
        <div>
          <h2 className="text-2xl font-bold tracking-tight bg-gradient-to-r from-blue-400 to-indigo-400 bg-clip-text text-transparent flex items-center gap-2">
            <Sparkles className="w-6 h-6 text-indigo-400 animate-pulse" />
            Submit Service Request
          </h2>
          <p className="text-sm text-muted-foreground mt-1">
            Multimodal AI triage analyzes your request in real-time and routes it to the correct department.
          </p>
        </div>
      </div>

      {error && (
        <div className="p-4 rounded-xl bg-destructive/10 border border-destructive/30 text-destructive flex items-center gap-3 text-sm">
          <AlertTriangle className="w-5 h-5 flex-shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {submitResult && (
        <div className="p-5 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 space-y-3 animate-fade-in">
          <div className="flex items-center gap-3 font-semibold text-lg">
            <CheckCircle2 className="w-6 h-6 text-emerald-400" />
            <span>Complaint #{submitResult.complaint_id} Successfully Submitted!</span>
          </div>
          <p className="text-sm text-emerald-300/80">
            Your request has been logged and assigned to <strong>{triagePreview?.department}</strong>.
            {submitResult.is_duplicate && (
              <span className="block mt-1 text-amber-400 font-medium">
                ⚠️ Note: Flagged as a possible duplicate of ticket #{submitResult.duplicate_of_id}.
              </span>
            )}
            {submitResult.emergency_alert_triggered && (
              <span className="block mt-1 text-red-400 font-medium animate-pulse">
                🚨 CRITICAL SEVERITY: Emergency dispatch alert has been broadcast to city officers!
              </span>
            )}
          </p>
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-5">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-1">
              Your Name (Optional)
            </label>
            <input
              type="text"
              value={citizenName}
              onChange={(e) => setCitizenName(e.target.value)}
              placeholder="e.g., Jane Doe"
              className="w-full px-4 py-2.5 rounded-xl bg-secondary/50 border border-border text-foreground placeholder:text-muted-foreground/60 focus:outline-none focus:ring-2 focus:ring-primary/50 text-sm transition-all"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-1">
              Contact Email / Phone (Optional)
            </label>
            <input
              type="text"
              value={citizenContact}
              onChange={(e) => setCitizenContact(e.target.value)}
              placeholder="e.g., jane@example.com"
              className="w-full px-4 py-2.5 rounded-xl bg-secondary/50 border border-border text-foreground placeholder:text-muted-foreground/60 focus:outline-none focus:ring-2 focus:ring-primary/50 text-sm transition-all"
            />
          </div>
        </div>

        <div>
          <label className="block text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-1">
            Issue Description <span className="text-destructive">*</span>
          </label>
          <textarea
            rows={4}
            value={rawText}
            onChange={(e) => setRawText(e.target.value)}
            placeholder="Describe the issue in detail (e.g., Large pothole near curb causing traffic hazard on 5th Avenue)..."
            className="w-full px-4 py-3 rounded-xl bg-secondary/50 border border-border text-foreground placeholder:text-muted-foreground/60 focus:outline-none focus:ring-2 focus:ring-primary/50 text-sm transition-all resize-none"
          />
        </div>

        {/* Media Attachments & Location */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
          {/* Image Upload */}
          <label className="flex flex-col items-center justify-center p-3 rounded-xl border border-dashed border-border/80 hover:border-primary/60 bg-secondary/20 hover:bg-secondary/40 cursor-pointer transition-all text-center">
            <Camera className="w-5 h-5 text-indigo-400 mb-1" />
            <span className="text-xs font-medium text-foreground">
              {imageFile ? imageFile.name.slice(0, 15) + "..." : "Attach Photo"}
            </span>
            <span className="text-[10px] text-muted-foreground">JPG/PNG</span>
            <input
              type="file"
              accept="image/*"
              onChange={(e) => setImageFile(e.target.files?.[0] || null)}
              className="hidden"
            />
          </label>

          {/* Audio Upload */}
          <label className="flex flex-col items-center justify-center p-3 rounded-xl border border-dashed border-border/80 hover:border-primary/60 bg-secondary/20 hover:bg-secondary/40 cursor-pointer transition-all text-center">
            <Mic className="w-5 h-5 text-emerald-400 mb-1" />
            <span className="text-xs font-medium text-foreground">
              {audioFile ? audioFile.name.slice(0, 15) + "..." : "Voice Memo"}
            </span>
            <span className="text-[10px] text-muted-foreground">Whisper AI</span>
            <input
              type="file"
              accept="audio/*"
              onChange={(e) => setAudioFile(e.target.files?.[0] || null)}
              className="hidden"
            />
          </label>

          {/* Location */}
          <button
            type="button"
            onClick={handleGetLocation}
            className={`flex flex-col items-center justify-center p-3 rounded-xl border transition-all text-center ${
              lat !== null
                ? "border-emerald-500/50 bg-emerald-500/10 text-emerald-300"
                : "border-border/80 hover:border-primary/60 bg-secondary/20 hover:bg-secondary/40 text-foreground"
            }`}
          >
            <MapPin className="w-5 h-5 text-amber-400 mb-1" />
            <span className="text-xs font-medium">
              {lat !== null ? `${lat.toFixed(3)}, ${lon?.toFixed(3)}` : "Pin Location"}
            </span>
            <span className="text-[10px] text-muted-foreground">GPS Coordinates</span>
          </button>
        </div>

        {/* AI Triage Preview Card */}
        {triagePreview && (
          <div className="p-4 rounded-xl bg-indigo-950/30 border border-indigo-500/30 space-y-3 animate-fade-in">
            <div className="flex items-center justify-between text-xs font-semibold uppercase tracking-wider text-indigo-300">
              <span className="flex items-center gap-1.5">
                <Sparkles className="w-4 h-4 text-indigo-400 animate-spin" />
                AI Triage Classification ({triagePreview.triage_source})
              </span>
              <span
                className={`px-2.5 py-0.5 rounded-full text-xs font-bold ${
                  triagePreview.urgency_score >= 8
                    ? "bg-red-500/20 text-red-400 border border-red-500/30"
                    : triagePreview.urgency_score >= 5
                    ? "bg-amber-500/20 text-amber-400 border border-amber-500/30"
                    : "bg-emerald-500/20 text-emerald-400 border border-emerald-500/30"
                }`}
              >
                Urgency: {triagePreview.urgency_score}/10
              </span>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-3 gap-2 text-xs">
              <div className="p-2 rounded-lg bg-background/50 border border-border/50">
                <span className="text-muted-foreground block text-[10px]">Category</span>
                <strong className="text-foreground">{triagePreview.category}</strong>
              </div>
              <div className="p-2 rounded-lg bg-background/50 border border-border/50">
                <span className="text-muted-foreground block text-[10px]">Assigned Department</span>
                <strong className="text-indigo-300">{triagePreview.department}</strong>
              </div>
              <div className="p-2 rounded-lg bg-background/50 border border-border/50">
                <span className="text-muted-foreground block text-[10px]">Sentiment</span>
                <strong className="capitalize text-foreground">{triagePreview.sentiment}</strong>
              </div>
            </div>

            <p className="text-xs text-muted-foreground bg-background/40 p-2.5 rounded-lg border border-border/30 italic">
              "{triagePreview.summary}"
            </p>

            {triagePreview.is_emergency && (
              <div className="p-2 rounded bg-red-500/20 border border-red-500/40 text-red-300 text-xs font-semibold flex items-center gap-2 animate-pulse">
                <AlertTriangle className="w-4 h-4" />
                EMERGENCY FLAGGED: Immediate priority dispatch protocol initiated.
              </div>
            )}
          </div>
        )}

        {/* Action Buttons */}
        <div className="flex flex-col sm:flex-row gap-3 pt-2">
          <button
            type="button"
            onClick={handlePreviewTriage}
            disabled={loadingPreview || submitting}
            className="flex-1 py-3 px-4 rounded-xl bg-secondary hover:bg-secondary/80 text-foreground font-semibold text-sm transition-all border border-border flex items-center justify-center gap-2 disabled:opacity-50"
          >
            {loadingPreview ? (
              <RefreshCw className="w-4 h-4 animate-spin text-indigo-400" />
            ) : (
              <Eye className="w-4 h-4 text-indigo-400" />
            )}
            Preview AI Triage
          </button>

          <button
            type="submit"
            disabled={submitting || loadingPreview}
            className="flex-1 py-3 px-4 rounded-xl bg-primary hover:bg-primary/90 text-primary-foreground font-semibold text-sm transition-all shadow-lg shadow-primary/20 flex items-center justify-center gap-2 disabled:opacity-50"
          >
            {submitting ? (
              <RefreshCw className="w-4 h-4 animate-spin" />
            ) : (
              <Send className="w-4 h-4" />
            )}
            Submit Request
          </button>
        </div>
      </form>
    </div>
  );
}
