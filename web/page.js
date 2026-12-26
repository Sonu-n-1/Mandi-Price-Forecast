// Next.js: copy to app/page.js
"use client";
import { useEffect, useState } from "react";
const API = "http://localhost:8000/api/forecast/";

export default function Page() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  useEffect(() => {
    fetch(API).then(r => { if (!r.ok) throw new Error(); return r.json(); })
      .then(setData).catch(() => setError("Could not load prices. Check that the server is running."));
  }, []);
  if (error) return <p>{error}</p>;
  if (!data) return <p>Loading prices…</p>;
  return (
    <main style={{ maxWidth: 480, margin: "2rem auto", padding: 16, fontFamily: "sans-serif" }}>
      <h1>Mandi price forecast</h1>
      <p>Last price: ₹{data.last_price} per quintal ({data.last_date})</p>
      <table style={{ width: "100%" }}>
        <thead><tr><th align="left">Week ending</th><th align="right">₹ per quintal</th></tr></thead>
        <tbody>{data.forecast.map(f => <tr key={f.week}><td>{f.week}</td><td align="right">{f.price}</td></tr>)}</tbody>
      </table>
      <p>Data: {data.source}. Model: {data.best_model}.</p>
    </main>
  );
}
