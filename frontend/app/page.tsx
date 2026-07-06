import Link from "next/link";
import { Activity, ShieldAlert, Users, Sparkles, MapPin, BarChart3, MessageSquare, ArrowRight, ShieldCheck } from "lucide-react";

export default function Home() {
  return (
    <main className="min-h-screen bg-gradient-to-b from-background via-slate-950 to-indigo-950/40 flex flex-col justify-between p-6 sm:p-12 relative overflow-hidden">
      {/* Background Glows */}
      <div className="absolute top-1/4 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] bg-indigo-600/10 rounded-full blur-[120px] pointer-events-none" />
      <div className="absolute bottom-1/3 right-10 w-[400px] h-[400px] bg-emerald-600/10 rounded-full blur-[100px] pointer-events-none" />

      {/* Header */}
      <header className="max-w-6xl mx-auto w-full flex items-center justify-between z-10">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-2xl bg-gradient-to-tr from-indigo-600 to-blue-500 flex items-center justify-center shadow-lg shadow-indigo-500/20">
            <Activity className="w-6 h-6 text-white animate-pulse" />
          </div>
          <span className="font-black text-2xl tracking-tight bg-clip-text text-transparent bg-gradient-to-r from-white via-slate-200 to-indigo-300">
            CivicPulse AI
          </span>
        </div>
        <div className="flex items-center gap-4 text-sm">
          <span className="hidden sm:inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-xs font-semibold">
            <ShieldCheck className="w-3.5 h-3.5" />
            System Operational
          </span>
        </div>
      </header>

      {/* Hero Section */}
      <div className="max-w-5xl mx-auto w-full text-center space-y-8 my-auto py-12 z-10">
        <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-indigo-500/10 border border-indigo-500/30 text-indigo-300 text-sm font-semibold shadow-inner animate-fade-in">
          <Sparkles className="w-4 h-4 text-indigo-400" />
          <span>Next-Gen Municipal Intelligence & AI Triage Command</span>
        </div>

        <h1 className="text-5xl sm:text-7xl font-black tracking-tight leading-tight text-foreground">
          Transforming Citizen Requests into <br className="hidden sm:inline" />
          <span className="bg-clip-text text-transparent bg-gradient-to-r from-blue-400 via-indigo-400 to-emerald-400">
            Real-Time Action.
          </span>
        </h1>

        <p className="text-lg sm:text-xl text-muted-foreground max-w-3xl mx-auto font-normal leading-relaxed">
          CivicPulse AI unifies public service requests, audio transcriptions, and visual inspection into a high-speed municipal command center powered by Groq Llama-3.3 and NVIDIA NIM Vision.
        </p>

        {/* Portal Cards Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 max-w-4xl mx-auto pt-6">
          {/* Citizen Portal Card */}
          <Link
            href="/citizen"
            className="group relative p-8 rounded-3xl bg-secondary/30 hover:bg-secondary/50 border border-border/80 hover:border-primary/60 transition-all duration-300 shadow-xl hover:shadow-2xl hover:shadow-primary/10 flex flex-col justify-between text-left backdrop-blur-xl"
          >
            <div className="space-y-4">
              <div className="w-14 h-14 rounded-2xl bg-blue-500/10 border border-blue-500/20 flex items-center justify-center text-blue-400 group-hover:scale-110 transition-transform">
                <Users className="w-7 h-7" />
              </div>
              <h3 className="text-2xl font-bold text-foreground group-hover:text-primary transition-colors flex items-center justify-between">
                Citizen Portal
                <ArrowRight className="w-5 h-5 opacity-0 group-hover:opacity-100 -translate-x-2 group-hover:translate-x-0 transition-all" />
              </h3>
              <p className="text-sm text-muted-foreground leading-relaxed">
                Submit road hazards, water leaks, or sanitation issues with photos and voice memos. Receive instant AI classification and track resolution progress.
              </p>
            </div>
            <div className="pt-6 flex items-center gap-4 text-xs font-semibold text-blue-400">
              <span className="flex items-center gap-1"><Sparkles className="w-3.5 h-3.5" /> Instant Triage</span>
              <span className="flex items-center gap-1"><MapPin className="w-3.5 h-3.5" /> GPS Routing</span>
            </div>
          </Link>

          {/* Staff Command Center Card */}
          <Link
            href="/dashboard"
            className="group relative p-8 rounded-3xl bg-secondary/30 hover:bg-secondary/50 border border-border/80 hover:border-amber-500/60 transition-all duration-300 shadow-xl hover:shadow-2xl hover:shadow-amber-500/10 flex flex-col justify-between text-left backdrop-blur-xl"
          >
            <div className="space-y-4">
              <div className="w-14 h-14 rounded-2xl bg-amber-500/10 border border-amber-500/20 flex items-center justify-center text-amber-400 group-hover:scale-110 transition-transform">
                <ShieldAlert className="w-7 h-7" />
              </div>
              <h3 className="text-2xl font-bold text-foreground group-hover:text-amber-400 transition-colors flex items-center justify-between">
                Staff Command Center
                <ArrowRight className="w-5 h-5 opacity-0 group-hover:opacity-100 -translate-x-2 group-hover:translate-x-0 transition-all" />
              </h3>
              <p className="text-sm text-muted-foreground leading-relaxed">
                Monitor live GIS maps, investigate anomaly surges, generate Prophet volume forecasts, and query database insights using conversational Text-to-SQL.
              </p>
            </div>
            <div className="pt-6 flex items-center gap-4 text-xs font-semibold text-amber-400">
              <span className="flex items-center gap-1"><BarChart3 className="w-3.5 h-3.5" /> Prophet Forecasts</span>
              <span className="flex items-center gap-1"><MessageSquare className="w-3.5 h-3.5" /> Ask CivicPulse</span>
            </div>
          </Link>
        </div>
      </div>

      {/* Footer */}
      <footer className="max-w-6xl mx-auto w-full text-center text-xs text-muted-foreground/80 pt-8 border-t border-border/30 z-10">
        CivicPulse AI • Powered by Groq Llama-3.3-70B, Whisper-large-v3, and NVIDIA NIM Vision • Google DeepMind Advanced Agentic Coding
      </footer>
    </main>
  );
}
