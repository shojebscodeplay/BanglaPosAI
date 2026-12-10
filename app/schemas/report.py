from typing import List
from pydantic import BaseModel
from datetime import datetime

class DailyReportResponse(BaseModel):
    date : str
    total_sales : int
    total_revenue : float
    total_profit : float
    top_products : List[str]
    ai_insight: str = ""

    
class CustomPeriodReportResponse(BaseModel):
    start_date: str
    end_date: str
    total_sales: int
    total_revenue: float
    total_profit: float
    top_products: List[str]
    ai_insight: str = ""
