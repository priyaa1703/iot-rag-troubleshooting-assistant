import React from "react";
import LiveChart from "./components/LiveChart";
import "./App.css";

export default function App() {
  return (
    <div className="app">
      <header className="app-header">
        <h1>IoT + RAG Troubleshooting Assistant</h1>
        <p>Live current monitoring for motor_01</p>
      </header>

      <div className="app-body">
        <div className="chart-section">
          <LiveChart />
        </div>
      </div>
    </div>
  );
}