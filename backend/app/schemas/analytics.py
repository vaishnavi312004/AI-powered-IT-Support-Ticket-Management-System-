from pydantic import BaseModel


class SolvedPerAgent(BaseModel):
    agent_id: int
    agent_name: str
    solved_count: int


class WorkloadPerAgent(BaseModel):
    agent_id: int
    agent_name: str
    open_or_in_progress_count: int


class TicketTrendPoint(BaseModel):
    bucket: str
    count: int


class AnalyticsResponse(BaseModel):
    solved_per_agent: list[SolvedPerAgent]
    workload_distribution: list[WorkloadPerAgent]
    tickets_per_day: list[TicketTrendPoint]
    weekly_trend: list[TicketTrendPoint]
    monthly_trend: list[TicketTrendPoint]
    open_vs_closed: dict[str, int]
    average_resolution_hours: float
