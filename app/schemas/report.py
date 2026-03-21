from typing import List
from pydantic import BaseModel
from datetime import datetime

class DailyReportResponse(BaseModel):
    date : str
    total_sales : int
    total_revenue : float
    total_profit : int
    top_products : List[str]