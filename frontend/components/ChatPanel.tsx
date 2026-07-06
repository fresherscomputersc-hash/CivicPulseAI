"use client";

import React, { useState, useRef, useEffect } from "react";
import { Send, Sparkles, Database, FileText, TrendingUp, AlertTriangle, RefreshCw, Bot, User, Code } from "lucide-react";
import { ResponsiveContainer, BarChart, Bar, PieChart, Pie, Cell, LineChart, Line, XAxis, YAxis, Tooltip } from "recharts";

interface Message {
  id: string;
  sender: "user" | "ai";
  text: string;
  sql_used?: string;
  tool_used?: string;
  suggested_chart?: string;
  data_rows?: any[];
}

const COLORS = ["#3b82f6", "#10b981", "#f97316", "#8b5cf6", "#ec4899", "#eab308"];

export default function ChatPanel() {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: "init-1",
      sender: "ai",
      text: "👋 Hello Officer! I am **CivicPulse AI Assistant**, powered by Llama-3.3-70B. You can ask me anything about municipal databases (Text-to-SQL), city SOPs & FAQ policies (pgvector RAG), 14-day Prophet forecasts, or anomaly surges. Try clicking a prompt chip below!",
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

  const scrollToBottom = () => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  const handleSend = async (customMsg?: string) => {
    const textToSend = customMsg || input;
    if (!textToSend.trim() || loading) return;

    const userMsg: Message = {
      id: Date.now().toString(),
      sender: "user",
      text: textToSend,
    };

    setMessages((prev) => [...prev, userMsg]);
    if (!customMsg) setInput("");
    setLoading(true);

    try {
      const res = await fetch(`${apiUrl}/api/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: textToSend,
          history: messages.map((m) => ({ role: m.sender === "user" ? "user" : "assistant", content: m.text })),
        }),
      });

      if (!res.ok) throw new Error("AI assistant failed to respond");
      const data = await res.json();

      const aiMsg: Message = {
        id: (Date.now() + 1).toString(),
        sender: "ai",
        text: data.answer || "I processed your request.",
        sql_used: data.sql_used || data.sql,
        tool_used: data.tool_used || data.source,
        suggested_chart: data.suggested_chart,
        data_rows: data.data_rows || data.rows || data.results,
      };

      setMessages((prev) => [...prev, aiMsg]);
    } catch (err: any) {
      setMessages((prev) => [
        ...prev,
        {
          id: (Date.now() + 1).toString(),
          sender: "ai",
          text: `❌ **Error:** Could not complete your request (${err.message}).`,
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const renderInlineChart = (chartType?: string, rows?: any[]) => {
    if (!rows || rows.length === 0) return null;

    // Determine keys
    const firstRow = rows[0];
    const keys = Object.keys(firstRow);
    if (keys.length < 2) return null;

    const labelKey = keys[0];
    const valKey = keys.find((k) => typeof firstRow[k] === "number") || keys[1];

    const chartData = rows.map((r) => ({
      name: String(r[labelKey] || "Unknown"),
      value: Number(r[valKey]) || 0,
    }));

    const type = chartType?.toLowerCase() || "bar";

    return (
      <div className="w-full h-[180px] mt-3 bg-secondary/30 p-3 rounded-xl border border-border/60">
        <span className="text-[10px] font-bold uppercase tracking-wider text-muted-foreground block mb-1">
          Dynamic AI Visualization ({type})
        </span>
        <ResponsiveContainer width="100%" height="85%">
          {type === "pie" ? (
            <PieChart>
              <Tooltip contentStyle={{ backgroundColor: "#0f172a", borderColor: "#334155", fontSize: "11px" }} />
              <Pie data={chartData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={55} label>
                {chartData.map((_, idx) => (
                  <Cell key={`cell-${idx}`} fill={COLORS[idx % COLORS.length]} />
                ))}
              </Pie>
            </PieChart>
          ) : type === "line" ? (
            <LineChart data={chartData}>
              <XAxis dataKey="name" fontSize={10} stroke="#94a3b8" />
              <YAxis fontSize={10} stroke="#94a3b8" />
              <Tooltip contentStyle={{ backgroundColor: "#0f172a", borderColor: "#334155", fontSize: "11px" }} />
              <Line type="monotone" dataKey="value" stroke="#3b82f6" strokeWidth={2} dot={{ r: 3 }} />
            </LineChart>
          ) : (
            <BarChart data={chartData}>
              <XAxis dataKey="name" fontSize={10} stroke="#94a3b8" />
              <YAxis fontSize={10} stroke="#94a3b8" />
              <Tooltip contentStyle={{ backgroundColor: "#0f172a", borderColor: "#334155", fontSize: "11px" }} />
              <Bar dataKey="value" fill="#3b82f6" radius={[4, 4, 0, 0]} />
            </BarChart>
          )}
        </ResponsiveContainer>
      </div>
    );
  };

  return (
    <div className="w-full bg-card border border-border rounded-2xl p-5 shadow-2xl flex flex-col h-[600px] space-y-4">
      {/* Header */}
      <div className="flex items-center justify-between border-b border-border/50 pb-3">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 rounded-xl bg-indigo-500/20 border border-indigo-500/30 flex items-center justify-center text-indigo-400">
            <Sparkles className="w-5 h-5 animate-pulse" />
          </div>
          <div>
            <h3 className="text-lg font-bold text-foreground">Ask CivicPulse AI</h3>
            <span className="text-xs text-muted-foreground flex items-center gap-1">
              <Database className="w-3 h-3 text-indigo-400" /> Text-to-SQL • <FileText className="w-3 h-3 text-emerald-400" /> RAG • <TrendingUp className="w-3 h-3 text-amber-400" /> Prophet
            </span>
          </div>
        </div>
      </div>

      {/* Prompt Chips */}
      <div className="flex flex-wrap gap-1.5 pb-1 border-b border-border/30">
        {[
          "Show total complaints by category",
          "What is the city policy for water leaks?",
          "Show 14-day volume predictions",
          "Are there any volume anomaly spikes?",
        ].map((chip) => (
          <button
            key={chip}
            onClick={() => handleSend(chip)}
            disabled={loading}
            className="px-2.5 py-1 rounded-full bg-secondary/50 hover:bg-secondary border border-border/60 text-[11px] text-muted-foreground hover:text-foreground transition-all flex items-center gap-1"
          >
            <Sparkles className="w-3 h-3 text-indigo-400" />
            {chip}
          </button>
        ))}
      </div>

      {/* Message List */}
      <div className="flex-1 overflow-y-auto space-y-3.5 pr-1 custom-scrollbar">
        {messages.map((m) => (
          <div key={m.id} className={`flex gap-3 ${m.sender === "user" ? "justify-end" : "justify-start"}`}>
            {m.sender === "ai" && (
              <div className="w-7 h-7 rounded-lg bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center text-indigo-400 flex-shrink-0 mt-1">
                <Bot className="w-4 h-4" />
              </div>
            )}

            <div
              className={`max-w-[85%] rounded-2xl p-3.5 text-xs leading-relaxed space-y-2 ${
                m.sender === "user"
                  ? "bg-primary text-primary-foreground rounded-tr-none shadow-md"
                  : "bg-secondary/40 text-foreground border border-border/60 rounded-tl-none shadow-sm"
              }`}
            >
              <div className="whitespace-pre-wrap">{m.text}</div>

              {/* Tool / SQL used badge */}
              {(m.sql_used || m.tool_used) && (
                <div className="pt-2 border-t border-border/30 space-y-1 text-[11px]">
                  {m.tool_used && (
                    <div className="flex items-center gap-1 text-emerald-400 font-semibold">
                      <Sparkles className="w-3 h-3" /> Tool Executed: <span className="uppercase">{m.tool_used}</span>
                    </div>
                  )}
                  {m.sql_used && (
                    <div className="bg-background/80 p-2 rounded border border-border/50 font-mono text-indigo-300 overflow-x-auto">
                      <div className="flex items-center gap-1 text-[10px] text-muted-foreground mb-1">
                        <Code className="w-3 h-3" /> Safe Read-Only SQL Executed:
                      </div>
                      <code>{m.sql_used}</code>
                    </div>
                  )}
                </div>
              )}

              {/* Render dynamic inline chart if suggested */}
              {m.suggested_chart && m.data_rows && renderInlineChart(m.suggested_chart, m.data_rows)}
            </div>

            {m.sender === "user" && (
              <div className="w-7 h-7 rounded-lg bg-primary/20 border border-primary/30 flex items-center justify-center text-primary flex-shrink-0 mt-1">
                <User className="w-4 h-4" />
              </div>
            )}
          </div>
        ))}
        {loading && (
          <div className="flex gap-3 justify-start animate-pulse">
            <div className="w-7 h-7 rounded-lg bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center text-indigo-400">
              <Bot className="w-4 h-4" />
            </div>
            <div className="bg-secondary/40 text-muted-foreground px-4 py-3 rounded-2xl border border-border/60 text-xs flex items-center gap-2">
              <RefreshCw className="w-3.5 h-3.5 animate-spin text-indigo-400" />
              <span>Synthesizing municipal database & RAG intelligence...</span>
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Input Box */}
      <form onSubmit={(e) => { e.preventDefault(); handleSend(); }} className="flex gap-2 pt-2 border-t border-border/40">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask a municipal question or request analytics..."
          className="flex-1 px-4 py-2.5 rounded-xl bg-secondary/50 border border-border text-foreground placeholder:text-muted-foreground/60 focus:outline-none focus:ring-2 focus:ring-indigo-500/50 text-xs transition-all"
        />
        <button
          type="submit"
          disabled={loading || !input.trim()}
          className="px-4 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white font-semibold text-xs transition-all shadow-lg shadow-indigo-600/20 flex items-center gap-1.5 disabled:opacity-50"
        >
          <Send className="w-3.5 h-3.5" />
          <span>Send</span>
        </button>
      </form>
    </div>
  );
}
