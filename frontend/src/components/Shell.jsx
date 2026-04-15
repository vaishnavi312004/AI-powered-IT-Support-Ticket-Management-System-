import { useState } from "react";
import { Link } from "react-router-dom";
import ThemeToggle from "./ThemeToggle";
import { useAuth } from "../context/AuthContext";

export default function Shell({ title, children }) {
  const { user, logout } = useAuth();
  const [dataOpen, setDataOpen] = useState(false);

  return (
    <div className="app-shell">
      <aside className="side-nav">
        <h1>Support AI</h1>
        <p className="muted">{user?.role?.toUpperCase()} console</p>

        <nav>
          <Link to="/">Home</Link>
          <Link to="/profile">Profile</Link>

          {/* ✅ End User */}
          {user?.role === "user" && (
            <Link to="/user">My Tickets</Link>
          )}

          {/* ✅ Agent sidebar controls */}
          {user?.role === "agent" && (
            <>
              <Link to="/agent?view=my">My Tickets</Link>
              <Link to="/agent?view=unclaimed">Unclaimed Tickets</Link>
              <Link to="/agent?view=others">Others’ Tickets</Link>
            </>
          )}

          {/* ✅ Admin */}
          {user?.role === "admin" && (
            <>
              <Link to="/admin">Admin Analytics</Link>

              <button
                type="button"
                className="side-dropdown-toggle"
                onClick={() => setDataOpen((prev) => !prev)}
              >
                Data {dataOpen ? "-" : "+"}
              </button>

              <div className={dataOpen ? "side-subnav open" : "side-subnav"}>
                <Link to="/admin?view=admins">Admin Users</Link>
                <Link to="/admin?view=agents">Agent Users</Link>
                <Link to="/admin?view=users">End Users</Link>
              </div>
            </>
          )}
        </nav>

        <button className="ghost" onClick={logout}>
          Sign out
        </button>
      </aside>

      <main>
        
<header
  className="top-head"
  style={{
    display: "flex",
    alignItems: "center",
    justifyContent: "space-between",
  }}
>
  <h2>{title}</h2>
  <ThemeToggle />
</header>

        {children}
      </main>
    </div>
  );
}
