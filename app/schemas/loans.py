from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict


class LoanCreate(BaseModel):
    user_id: int = Field(..., gt=0)
    book_id: int = Field(..., gt=0)


class LoanRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    book_id: int
    loan_date: datetime
    due_date: datetime
    return_date: datetime | None
    status: str


class ActiveLoanRead(BaseModel):
    id: int
    user_id: int
    book_id: int
    loan_date: datetime
    due_date: datetime
    return_date: datetime | None
    status: str
    user_name: str
    user_identifier: str
    book_title: str
    book_code: str
