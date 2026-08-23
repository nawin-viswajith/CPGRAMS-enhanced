from pydantic import BaseModel


class PlatformStats(BaseModel):
    total_grievances: int
    resolved_grievances: int
    organizations_count: int
    officers_count: int
    avg_resolution_hours: float | None
