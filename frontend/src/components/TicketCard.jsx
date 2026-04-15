export default function TicketCard({ ticket, actions }) {
  return (
    <article className="ticket-card fade-in">
      <div className="row space-between">
        <h3>{ticket.ticket_number}</h3>
        <span className={`pill ${ticket.priority.toLowerCase()}`}>{ticket.priority}</span>
      </div>
      <p>{ticket.text}</p>
      <div className="grid two">
        <span>Raised By: {ticket.requester_name ?? ticket.user_id}</span>
        <span>Category: {ticket.category}</span>
        <span>Sentiment: {ticket.sentiment}</span>
        <span>Claimed By: {ticket.assigned_agent_name ?? "Unassigned"}</span>
      </div>
      <div className="row gap">{actions}</div>
    </article>
  );
}
