import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";

import api from "../api/client";
import AnalyticsCharts from "../components/AnalyticsCharts";
import Shell from "../components/Shell";

export default function AdminDashboard() {
  const [users, setUsers] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [searchParams] = useSearchParams();

  useEffect(() => {
    (async () => {
      const [usersResponse, analyticsResponse] = await Promise.all([
        api.get("/admin/users"),
        api.get("/admin/analytics"),
      ]);
      setUsers(usersResponse.data);
      setAnalytics(analyticsResponse.data);
    })();
  }, []);

  const askInsights = async (e) => {
    e.preventDefault();
    if (!question.trim()) return;
    const { data } = await api.post("/admin/chatbot/insights", { question });
    setAnswer(data.answer);
  };

  const groupedUsers = {
    admin: users.filter((u) => u.role === "admin"),
    agent: users.filter((u) => u.role === "agent"),
    user: users.filter((u) => u.role === "user"),
  };

  const renderRoleTable = (title, roleUsers) => (
    <section className="panel">
      <h3>{title}</h3>
      <p className="muted">Total users: {roleUsers.length}</p>
      <div className="table-wrap table-wrap-y">
        <table>
          <thead>
            <tr>
              <th>Name</th>
              <th>Email</th>
            </tr>
          </thead>
          <tbody>
            {roleUsers.map((u) => (
              <tr key={u.id}>
                <td>{u.name}</td>
                <td>{u.email}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );

  const view = searchParams.get("view");
  const activeSection = ["overview", "admins", "agents", "users"].includes(view)
    ? view
    : "overview";

  const renderMainSection = () => {
    if (activeSection === "admins") {
      return renderRoleTable("Admin Users", groupedUsers.admin);
    }
    if (activeSection === "agents") {
      return renderRoleTable("Agent Users", groupedUsers.agent);
    }
    if (activeSection === "users") {
      return renderRoleTable("End Users", groupedUsers.user);
    }

    return (
      analytics && (
        <>
          <section className="panel metrics-row">
            <div>
              <h4>Avg Resolution Time</h4>
              <p>{analytics.average_resolution_hours.toFixed(2)} hours</p>
            </div>
            <div>
              <h4>Open vs Closed</h4>
              <p>{analytics.open_vs_closed.open} open / {analytics.open_vs_closed.closed} closed</p>
            </div>
          </section>
          <section className="panel">
            <h3>Admin Insight Chatbot</h3>
            <form className="stack" onSubmit={askInsights}>
              <input
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
                placeholder="Tell me what work Alex did today"
              />
              <button type="submit">Ask</button>
            </form>
            {answer && <p className="muted">{answer}</p>}
          </section>
          <AnalyticsCharts analytics={analytics} />
        </>
      )
    );
  };

  return (
    <Shell title="Admin Analytics Center">
      {renderMainSection()}
    </Shell>
  );
}
