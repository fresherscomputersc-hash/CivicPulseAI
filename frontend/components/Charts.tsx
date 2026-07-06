"use client";

import React, { useState } from "react";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  LineChart,
  Line,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  Tooltip,
  Legend,
  CartesianGrid
} from "recharts";
import { BarChart3, TrendingUp, PieChart as PieIcon, Layers } from "lucide-react";

interface ChartsProps {
  categoryData?: { category: string; count: number }[];
  zoneData?: { zone: string; count: number }[];
  forecastData?: { forecast_date: string; predicted_count: number; category?: string }[];
}

const COLORS = ["#3b82f6", "#10b981", "#f97316", "#8b5cf6", "#ec4899", "#eab308", "#06b6d4"];

export default function Charts({ categoryData = [], zoneData = [], forecastData = [] }: ChartsProps) {
  const [activeTab, setActiveTab] = useState<"category" | "zone" | "forecast">("category");

  // Aggregate forecast data by date for citywide total trend
  const aggregatedForecast: { [date: string]: number } = {};
  forecastData.forEach((f) => {
    const d = f.forecast_date;
    if (d) {
      aggregatedForecast[d] = (aggregatedForecast[d] || 0) + (f.predicted_count || 0);
    }
  });
  const forecastChartData = Object.keys(aggregatedForecast).sort().map((d) => ({
    date: d.slice(5), // MM-DD
    predicted: Math.round(aggregatedForecast[d] * 10) / 10,
  }));

  return (
    <div className="w-full bg-card border border-border rounded-2xl p-5 shadow-2xl space-y-4">
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 border-b border-border/50 pb-3">
        <div>
          <h3 className="text-lg font-bold text-foreground flex items-center gap-2">
            <TrendingUp className="w-5 h-5 text-indigo-400" />
            Municipal Intelligence Analytics
          </h3>
          <p className="text-xs text-muted-foreground">
            Real-time breakdown of citizen service requests & Prophet 14-day AI volume forecasts.
          </p>
        </div>

        {/* Tab Switcher */}
        <div className="inline-flex p-1 rounded-xl bg-secondary/50 border border-border/60 gap-1 text-xs font-semibold">
          <button
            onClick={() => setActiveTab("category")}
            className={`px-3 py-1.5 rounded-lg flex items-center gap-1.5 transition-all ${
              activeTab === "category" ? "bg-primary text-primary-foreground shadow" : "text-muted-foreground hover:text-foreground"
            }`}
          >
            <PieIcon className="w-3.5 h-3.5" />
            Category
          </button>
          <button
            onClick={() => setActiveTab("zone")}
            className={`px-3 py-1.5 rounded-lg flex items-center gap-1.5 transition-all ${
              activeTab === "zone" ? "bg-primary text-primary-foreground shadow" : "text-muted-foreground hover:text-foreground"
            }`}
          >
            <Layers className="w-3.5 h-3.5" />
            Zones
          </button>
          <button
            onClick={() => setActiveTab("forecast")}
            className={`px-3 py-1.5 rounded-lg flex items-center gap-1.5 transition-all ${
              activeTab === "forecast" ? "bg-amber-600 text-white shadow" : "text-muted-foreground hover:text-foreground"
            }`}
          >
            <TrendingUp className="w-3.5 h-3.5" />
            14-Day Forecast
          </button>
        </div>
      </div>

      <div className="w-full h-[320px] pt-2">
        {activeTab === "category" && (
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={categoryData} margin={{ top: 10, right: 10, left: -20, bottom: 20 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.4} />
              <XAxis dataKey="category" stroke="#94a3b8" fontSize={11} angle={-15} textAnchor="end" />
              <YAxis stroke="#94a3b8" fontSize={11} />
              <Tooltip
                contentStyle={{ backgroundColor: "#0f172a", borderColor: "#334155", borderRadius: "8px", fontSize: "12px" }}
              />
              <Bar dataKey="count" name="Total Complaints" radius={[6, 6, 0, 0]}>
                {categoryData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        )}

        {activeTab === "zone" && (
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={zoneData} margin={{ top: 10, right: 10, left: -20, bottom: 20 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.4} />
              <XAxis dataKey="zone" stroke="#94a3b8" fontSize={11} angle={-15} textAnchor="end" />
              <YAxis stroke="#94a3b8" fontSize={11} />
              <Tooltip
                contentStyle={{ backgroundColor: "#0f172a", borderColor: "#334155", borderRadius: "8px", fontSize: "12px" }}
              />
              <Bar dataKey="count" name="Active Tickets" fill="#10b981" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        )}

        {activeTab === "forecast" && (
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={forecastChartData} margin={{ top: 10, right: 10, left: -20, bottom: 10 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.4} />
              <XAxis dataKey="date" stroke="#94a3b8" fontSize={11} />
              <YAxis stroke="#94a3b8" fontSize={11} />
              <Tooltip
                contentStyle={{ backgroundColor: "#0f172a", borderColor: "#334155", borderRadius: "8px", fontSize: "12px" }}
              />
              <Legend wrapperStyle={{ fontSize: "11px" }} />
              <Line
                type="monotone"
                dataKey="predicted"
                name="Predicted Citywide Volume (Prophet AI)"
                stroke="#f59e0b"
                strokeWidth={3}
                dot={{ r: 4, fill: "#f59e0b" }}
                activeDot={{ r: 6 }}
              />
            </LineChart>
          </ResponsiveContainer>
        )}
      </div>
    </div>
  );
}
