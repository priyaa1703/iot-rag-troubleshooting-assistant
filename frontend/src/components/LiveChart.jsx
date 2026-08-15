import React, { useEffect, useState } from "react";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

const API_BASE = "http://localhost:8000";

export default function LiveChart() {
  const [readings, setReadings] = useState([]);

  useEffect(() => {
    async function fetchReadings() {
      try {
        const res = await fetch(`${API_BASE}/readings/recent?minutes=30`);
        const data = await res.json();
        const formatted = data.map((r) => ({
          time: new Date(r.timestamp).toLocaleTimeString(),
          current: r.current_amps,
        }));
        setReadings(formatted);
      } catch (err) {
        console.error("Failed to fetch readings:", err);
      }
    }

    fetchReadings();
    const interval = setInterval(fetchReadings, 3000);
    return () => clearInterval(interval);
  }, []);

  const latest = readings.length ? readings[readings.length - 1].current : null;
  const isAnomaly = latest !== null && (latest > 4.0 || latest < 0.2);

  return (
    <div className="chart-card">
      <div className="chart-header">
        <h2>Live Current — motor_01</h2>
        {latest !== null && (
          <span className={`status-badge ${isAnomaly ? "anomaly" : "normal"}`}>
            {latest}A {isAnomaly ? "⚠ anomaly" : "✓ normal"}
          </span>
        )}
      </div>
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={readings}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="time" tick={{ fontSize: 10 }} />
          <YAxis domain={[0, 7]} label={{ value: "Amps", angle: -90, position: "insideLeft" }} />
          <Tooltip />
          <Line type="monotone" dataKey="current" stroke="#4f46e5" strokeWidth={2} dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}