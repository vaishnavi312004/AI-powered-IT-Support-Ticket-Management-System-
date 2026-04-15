import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

export default function AnalyticsCharts({ analytics }) {
  return (
    <div className="chart-grid">
      <section className="chart-panel">
        <h3>Solved Per Agent</h3>
        <ResponsiveContainer width="100%" height={260}>
          <BarChart data={analytics.solved_per_agent}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="agent_name" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Bar dataKey="solved_count" fill="#f97316" />
          </BarChart>
        </ResponsiveContainer>
      </section>
      <section className="chart-panel">
        <h3>Daily Trend</h3>
        <ResponsiveContainer width="100%" height={260}>
          <LineChart data={analytics.tickets_per_day}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="bucket" />
            <YAxis />
            <Tooltip />
            <Line type="monotone" dataKey="count" stroke="#0ea5e9" strokeWidth={3} />
          </LineChart>
        </ResponsiveContainer>
      </section>
      <section className="chart-panel">
        <h3>Workload Distribution</h3>
        <ResponsiveContainer width="100%" height={260}>
          <BarChart data={analytics.workload_distribution}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="agent_name" />
            <YAxis />
            <Tooltip />
            <Bar dataKey="open_or_in_progress_count" fill="#14b8a6" />
          </BarChart>
        </ResponsiveContainer>
      </section>
    </div>
  );
}
