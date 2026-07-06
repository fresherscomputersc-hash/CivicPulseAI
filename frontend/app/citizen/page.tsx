"use client";

import React, { useState } from "react";
import Link from "next/link";
import { Users, ShieldAlert, Sparkles, Clock, ArrowLeft, Activity } from "lucide-react";
import ComplaintForm from "@/components/ComplaintForm";
import StatusTracker from "@/components/StatusTracker";

export default function CitizenPortalPage() {
  const [activeTab, setActiveTab] = useState<"submit" | "track">("submit");

  return (
    <main className="min-h-screen bg-gradient-to-b from-background via-secondary/10 to-background flex flex-col justify-between p-4 sm:p-8">
      {/* Top Navbar */}
      <header className="max-w-6xl mx-auto w-full flex items-center justify-between border-b border-border/40 pb-4 mb-6">
        <div className="flex items-center gap-3">
          <Link
            href="/"
            className="p-2 rounded-xl bg-secondary/60 hover:bg-secondary border border-border text-foreground transition-all"
            title="Back to Home"
          >
            <ArrowLeft className="w-5 h-5" />
          </Link>
          <div className="flex items-center gap-2 font-black text-xl tracking-tight bg-gradient-to-r from-white via-slate-200 to-indigo-300 bg-clip-text text-transparent">
            <Activity className="w-6 h-6 text-indigo-400" />
            CivicPulse AI
            <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
              Citizen Portal
            </span>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <Link
            href="/dashboard"
            className="px-4 py-2 rounded-xl bg-secondary/80 hover:bg-secondary text-foreground text-xs font-semibold transition-all border border-border flex items-center gap-2 shadow-sm"
          >
            <ShieldAlert className="w-4 h-4 text-amber-400" />
            Staff Command Center
          </Link>
        </div>
      </header>

      {/* Main Content Area */}
      <div className="max-w-4xl mx-auto w-full flex-1 space-y-6">
        {/* Hero Section */}
        <div className="text-center space-y-3 pb-2">
          <h1 className="text-3xl sm:text-4xl font-extrabold tracking-tight text-foreground">
            How can we improve our city today?
          </h1>
          <p className="text-sm sm:text-base text-muted-foreground max-w-xl mx-auto">
            Report road hazards, sanitation issues, or utility disruptions. Our multimodal AI engine routes and triages your request in seconds.
          </p>

          {/* Tab Switcher */}
          <div className="inline-flex p-1.5 rounded-2xl bg-secondary/40 border border-border/60 gap-2 mt-4 shadow-inner">
            <button
              onClick={() => setActiveTab("submit")}
              className={`flex items-center gap-2 px-6 py-2.5 rounded-xl font-semibold text-sm transition-all ${
                activeTab === "submit"
                  ? "bg-primary text-primary-foreground shadow-lg shadow-primary/30 scale-105"
                  : "text-muted-foreground hover:text-foreground"
              }`}
            >
              <Sparkles className="w-4 h-4" />
              Submit Service Request
            </button>
            <button
              onClick={() => setActiveTab("track")}
              className={`flex items-center gap-2 px-6 py-2.5 rounded-xl font-semibold text-sm transition-all ${
                activeTab === "track"
                  ? "bg-emerald-600 text-white shadow-lg shadow-emerald-600/30 scale-105"
                  : "text-muted-foreground hover:text-foreground"
              }`}
            >
              <Clock className="w-4 h-4" />
              Track Status
            </button>
          </div>
        </div>

        {/* Render Active Component */}
        <div className="transition-all duration-300">
          {activeTab === "submit" ? <ComplaintForm /> : <StatusTracker />}
        </div>
      </div>

      {/* Footer */}
      <footer className="max-w-6xl mx-auto w-full text-center text-xs text-muted-foreground pt-10 border-t border-border/30 mt-12">
        CivicPulse AI • Powered by Llama-3.3-70B, Whisper-large-v3, and NVIDIA NIM Vision • Municipal Intelligence Prototype
      </footer>
    </main>
  );
}
