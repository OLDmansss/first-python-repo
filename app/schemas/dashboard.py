from pydantic import BaseModel


class DashboardOverviewOut(BaseModel):
    total_tickets: int
    today_new_tickets: int
    pending_tickets: int
    processing_tickets: int
    avg_process_hours: float
    avg_satisfaction_score: float


class MetricItem(BaseModel):
    name: str
    value: int


class EngineerRankItem(BaseModel):
    engineer_id: int
    engineer_name: str
    handled_count: int


class TicketTimeMetric(BaseModel):
    avg_accept_hours: float
    avg_finish_hours: float


class DashboardTrendItem(BaseModel):
    date: str
    created_count: int
    completed_count: int


class DashboardOverviewBundle(BaseModel):
    overview: DashboardOverviewOut
    status_distribution: list[MetricItem]
    type_distribution: list[MetricItem]
    engineer_rank: list[EngineerRankItem]
