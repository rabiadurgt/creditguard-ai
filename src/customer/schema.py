from typing import Literal

from pydantic import BaseModel, Field, model_validator


class CustomerApplication(BaseModel):
    """Müşterinin formda doldurduğu bilgiler. Tutarlar TL; gelir ve taksit aylık."""

    monthly_income: float = Field(gt=0, examples=[45000])
    credit_amount: float = Field(gt=0, examples=[200000])
    monthly_payment: float = Field(gt=0, examples=[10000])

    age: int = Field(ge=18, le=100, examples=[35])
    education: Literal["lower_secondary", "secondary", "incomplete_higher", "higher"]
    marital_status: Literal["married", "single", "separated", "widowed"]
    household_size: int = Field(ge=1, le=20, examples=[3])
    children: int = Field(ge=0, le=19, examples=[1])

    employment_status: Literal["employed", "civil_servant", "retired", "not_working"]
    employment_years: float = Field(default=0, ge=0, le=60, examples=[5])

    housing: Literal["own_or_family_house", "with_parents", "rented", "other"]
    owns_home: bool
    owns_car: bool

    active_loans: int = Field(ge=0, le=50, examples=[1])
    installments_12m: int = Field(ge=0, le=500, examples=[12])
    late_installments_12m: int = Field(ge=0, le=500, examples=[0])

    @model_validator(mode="after")
    def check_consistency(self):
        if self.monthly_payment > self.credit_amount:
            raise ValueError("The monthly installment cannot be higher than the loan amount.")
        if self.children >= self.household_size:
            raise ValueError("The number of children must be lower than the household size.")
        if self.late_installments_12m > self.installments_12m:
            raise ValueError("Late installments cannot be more than installments paid.")
        if self.employment_years > self.age - 14:
            raise ValueError("The years in the job do not match the age.")
        return self
