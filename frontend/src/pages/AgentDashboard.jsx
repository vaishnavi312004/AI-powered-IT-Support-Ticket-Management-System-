import { useEffect, useState } from "react";
import { useLocation } from "react-router-dom";

import api from "../api/client";
import ChatbotPanel from "../components/ChatbotPanel";
import Shell from "../components/Shell";
import TicketCard from "../components/TicketCard";
import { useAuth } from "../context/AuthContext";

export default function AgentDashboard() {
  const { user } = useAuth();
  const location = useLocation();
  const view = new URLSearchParams(location.search).get("view") || "my";

  const [tickets, setTickets] = useState([]);

  const loadTickets = async () => {
    const { data } = await api.get("/tickets");
    setTickets(data);
  };

  useEffect(() => {
    loadTickets();
  }, []);

  const claimTicket = async (id) => {
    await api.post(`/tickets/${id}/claim`);
    loadTickets();
  };

  const updateStatus = async (id, status) => {
    let resolution_notes;
    if (status === "CLOSED") {
      resolution_notes =
        window.prompt("Add resolution notes before closing this ticket:", "") || "";
      if (!resolution_notes.trim()) return;
    }

    await api.patch(`/tickets/${id}/status`, { status, resolution_notes });
    loadTickets();
  };

  // ✅ Ticket groups
  const myTickets = tickets.filter(
    (t) => t.assigned_agent_id === user.id
  );

  const unclaimedTickets = tickets.filter(
    (t) => t.assigned_agent_id === null
  );

  const othersTickets = tickets.filter(
    (t) =>
      t.assigned_agent_id !== null &&
      t.assigned_agent_id !== user.id
  );

  return (
    <Shell title="Agent Work Queue">
      <section className="stack">

        {view === "my" && (
          <>
            <h3>My Tickets</h3>
            {myTickets.length === 0 && <p className="muted">No tickets assigned to you.</p>}
            {myTickets.map((ticket) => (
              <TicketCard
                key={ticket.id}
                ticket={ticket}
                highlight
                actions={[
                  ticket.status === "IN_PROGRESS" ? (
                    <button onClick={() => updateStatus(ticket.id, "CLOSED")}>
                      Mark Closed
                    </button>
                  ) : null,
                  <ChatbotPanel ticketId={ticket.id} />,
                ]}
              />
            ))}
          </>
        )}

        {view === "unclaimed" && (
          <>
            <h3>Unclaimed Tickets</h3>
            {unclaimedTickets.length === 0 && <p className="muted">No unclaimed tickets.</p>}
            {unclaimedTickets.map((ticket) => (
              <TicketCard
                key={ticket.id}
                ticket={ticket}
                actions={[
                  <button onClick={() => claimTicket(ticket.id)}>
                    Claim Ticket
                  </button>,
                  <ChatbotPanel ticketId={ticket.id} />,
                ]}
              />
            ))}
          </>
        )}

        {view === "others" && (
          <>
            <h3>Claimed by Other Agents</h3>
            {othersTickets.length === 0 && <p className="muted">No tickets claimed by others.</p>}
            {othersTickets.map((ticket) => (
              <TicketCard
                key={ticket.id}
                ticket={ticket}
                disabled
                actions={[
                  <span className="muted">
                    Claimed by {ticket.assigned_agent_name}
                  </span>,
                ]}
              />
            ))}
          </>
        )}

      </section>
    </Shell>
  );
}