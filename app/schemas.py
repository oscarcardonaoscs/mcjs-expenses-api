from pydantic import BaseModel, EmailStr, Field, constr, condecimal, model_validator
from datetime import date as Date, datetime as DateTime, time as Time
from typing import Optional, List, Dict
from typing_extensions import Literal

DecimalMoney = condecimal(max_digits=10, decimal_places=3)
DecimalQty = condecimal(max_digits=10, decimal_places=3)
DecimalRooms = condecimal(max_digits=4, decimal_places=1)
DecimalCurrency = condecimal(
    max_digits=10,
    decimal_places=2,
    ge=0,
)

PaymentMethod = Literal["CASH", "CARD", "ZELLE", "VENMO", "CASHAPP", "CHECK"]

PaymentAccountType = Literal["CASH", "DEBIT",
                             "CREDIT", "BANK", "ZELLE", "CHECK", "OTHER"]

HelperPayrollStatus = Literal["Open", "Ready", "Paid", "Cancelled"]

ServiceType = Literal[
    "Regular",
    "Total",
    "Deep",
    "Move In",
    "Move Out",
    "Post Construction",
    "Airbnb",
]

ServiceFrequency = Literal[
    "Weekly",
    "Bi-weekly",
    "Monthly",
    "One Time",
]

ClientPaymentMethod = Literal[
    "Cash",
    "Venmo",
    "Check",
    "Zelle",
    "Cash App",
]

ClientPaymentStatus = Literal[
    "Pending",
    "Collected",
]

HelperTimeEntryPayrollFilter = Literal[
    "Assigned",
    "Unassigned",
    "Pending",
    "Ready",
    "Paid",
]

ClientPaymentDisplayStatus = Literal[
    "Planned",
    "Pending",
    "Collected",
]


# ---------- Category ----------
class CategoryBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)


class CategoryCreate(CategoryBase):
    pass


class CategoryIn(BaseModel):
    name: str


class CategoryUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)


class CategoryOut(CategoryBase):
    id: int

    class Config:
        from_attributes = True


class CategoriesListResponse(BaseModel):
    items: List[CategoryOut]


# ---------- Expense Concepts ----------
class ExpenseConceptBase(BaseModel):
    category_id: int
    name: constr(strip_whitespace=True, min_length=1, max_length=150)
    is_active: bool = True


class ExpenseConceptCreate(ExpenseConceptBase):
    pass


class ExpenseConceptUpdate(BaseModel):
    category_id: Optional[int] = None
    name: Optional[
        constr(strip_whitespace=True, min_length=1, max_length=150)
    ] = None
    is_active: Optional[bool] = None


class ExpenseConceptOut(ExpenseConceptBase):
    id: int
    category_name: Optional[str] = None
    created_at: Optional[DateTime] = None
    updated_at: Optional[DateTime] = None

    class Config:
        from_attributes = True


class ExpenseConceptsListResponse(BaseModel):
    items: List[ExpenseConceptOut]


# ---------- Vendor ----------
class VendorOut(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


class VendorIn(BaseModel):
    name: constr(strip_whitespace=True, min_length=1, max_length=150)


class VendorUpdate(BaseModel):
    name: Optional[constr(strip_whitespace=True,
                          min_length=1, max_length=150)] = None


class ListVendorsResponse(BaseModel):
    items: List[VendorOut]


# ---------- Payment Accounts ----------
class PaymentAccountIn(BaseModel):
    name: constr(strip_whitespace=True, min_length=1, max_length=100)
    type: PaymentAccountType
    provider: Optional[constr(strip_whitespace=True, max_length=60)] = None
    last4: Optional[constr(strip_whitespace=True,
                           min_length=4, max_length=4)] = None
    is_active: bool = True


class PaymentAccountUpdate(BaseModel):
    name: Optional[constr(strip_whitespace=True,
                          min_length=1, max_length=100)] = None
    type: Optional[PaymentAccountType] = None
    provider: Optional[constr(strip_whitespace=True, max_length=60)] = None
    last4: Optional[constr(strip_whitespace=True,
                           min_length=4, max_length=4)] = None
    is_active: Optional[bool] = None


class PaymentAccountOut(BaseModel):
    id: int
    name: str
    type: str
    provider: Optional[str] = None
    last4: Optional[str] = None
    is_active: bool
    created_at: Optional[DateTime] = None
    updated_at: Optional[DateTime] = None

    class Config:
        from_attributes = True


class ListPaymentAccountsResponse(BaseModel):
    items: List[PaymentAccountOut]


# ---------- Expense ----------
class ExpenseItemCreate(BaseModel):
    category_id: int
    expense_concept_id: Optional[int] = None
    description: Optional[constr(strip_whitespace=True, max_length=255)] = None

    helper_name: Optional[constr(strip_whitespace=True, max_length=100)] = None
    task_project: Optional[constr(
        strip_whitespace=True, max_length=120)] = None

    quantity: Optional[DecimalQty] = None
    unit: Optional[constr(strip_whitespace=True, max_length=30)] = None
    unit_price: Optional[DecimalMoney] = None
    gallons_miles: Optional[DecimalQty] = None
    expense_type: Optional[constr(
        strip_whitespace=True, max_length=100)] = None

    subtotal: Optional[DecimalCurrency] = None

    @model_validator(mode="after")
    def validate_amount_source(self):
        has_subtotal = self.subtotal is not None
        has_quantity_and_price = (
            self.quantity is not None and self.unit_price is not None
        )

        if not has_subtotal and not has_quantity_and_price:
            raise ValueError(
                "Each expense item requires subtotal or quantity and unit_price"
            )

        return self


class ExpenseItemOut(BaseModel):
    id: int
    expense_id: int
    category_id: int
    expense_concept_id: Optional[int] = None
    description: Optional[str] = None
    helper_name: Optional[str] = None
    task_project: Optional[str] = None
    quantity: Optional[DecimalQty] = None
    unit: Optional[str] = None
    unit_price: Optional[DecimalMoney] = None
    gallons_miles: Optional[DecimalQty] = None
    expense_type: Optional[str] = None
    subtotal: DecimalCurrency
    tax_amount: DecimalCurrency
    total: DecimalCurrency
    category_name: Optional[str] = None
    expense_concept_name: Optional[str] = None
    created_at: Optional[DateTime] = None
    updated_at: Optional[DateTime] = None

    class Config:
        from_attributes = True


class ExpenseCreate(BaseModel):
    date: Date
    category_id: Optional[int] = None
    expense_concept_id: Optional[int] = None
    vendor_id: Optional[int] = None

    description: Optional[str] = None

    # Helpers / Payroll
    helper_name: Optional[constr(strip_whitespace=True, max_length=100)] = None
    task_project: Optional[constr(
        strip_whitespace=True, max_length=120)] = None
    paid: Optional[bool] = False

    quantity: Optional[DecimalQty] = None
    unit: Optional[str] = None
    unit_price: Optional[DecimalMoney] = None

    apply_tax: Optional[bool] = True
    gallons_miles: Optional[DecimalQty] = None

    expense_type: Optional[str] = None
    payment_method: Optional[PaymentMethod] = None
    receipt_url: Optional[str] = None

    payment_account_id: Optional[int] = None

    subtotal: Optional[DecimalCurrency] = None
    tax_amount: Optional[DecimalCurrency] = None
    total: Optional[DecimalMoney] = None
    notes: Optional[str] = None
    items: Optional[List[ExpenseItemCreate]] = Field(
        default=None, min_length=1)


class ExpenseUpdate(BaseModel):
    date: Optional[Date] = None
    category_id: Optional[int] = None
    expense_concept_id: Optional[int] = None
    vendor_id: Optional[int] = None

    description: Optional[str] = None

    helper_name: Optional[constr(strip_whitespace=True, max_length=100)] = None
    task_project: Optional[constr(
        strip_whitespace=True, max_length=120)] = None
    paid: Optional[bool] = None

    quantity: Optional[DecimalQty] = None
    unit: Optional[str] = None
    unit_price: Optional[DecimalMoney] = None

    apply_tax: Optional[bool] = None
    gallons_miles: Optional[DecimalQty] = None

    expense_type: Optional[str] = None
    payment_method: Optional[PaymentMethod] = None
    receipt_url: Optional[str] = None

    payment_account_id: Optional[int] = None

    subtotal: Optional[DecimalCurrency] = None
    tax_amount: Optional[DecimalCurrency] = None
    total: Optional[DecimalMoney] = None
    notes: Optional[str] = None
    items: Optional[List[ExpenseItemCreate]] = Field(
        default=None, min_length=1)


class ExpenseOut(BaseModel):
    id: int
    date: Date

    category_id: Optional[int] = None
    expense_concept_id: Optional[int] = None
    vendor_id: Optional[int] = None

    description: Optional[str] = None

    helper_name: Optional[str] = None
    task_project: Optional[str] = None
    paid: Optional[bool] = None

    quantity: Optional[DecimalQty] = None
    unit: Optional[str] = None
    unit_price: Optional[DecimalMoney] = None

    apply_tax: Optional[bool] = None
    gallons_miles: Optional[DecimalQty] = None

    expense_type: Optional[str] = None
    payment_method: Optional[str] = None
    receipt_url: Optional[str] = None

    payment_account_id: Optional[int] = None
    subtotal: Optional[DecimalMoney] = None
    tax_amount: Optional[DecimalMoney] = None
    total: DecimalMoney
    notes: Optional[str] = None

    category_name: Optional[str] = None
    expense_concept_name: Optional[str] = None
    vendor_name: Optional[str] = None
    payment_account_last4: Optional[str] = None

    created_at: Optional[DateTime] = None
    updated_at: Optional[DateTime] = None
    items: List[ExpenseItemOut] = Field(default_factory=list)

    class Config:
        from_attributes = True


class ListResponse(BaseModel):
    items: List[ExpenseOut]


class MonthlyCategoryTotals(BaseModel):
    month: str = Field(..., pattern=r"^\d{4}-\d{2}$")
    month_label: str
    categories: Dict[str, DecimalMoney]
    total: DecimalMoney

    class Config:
        from_attributes = True


class AnnualExpensesByCategoryResponse(BaseModel):
    year: int
    items: List[MonthlyCategoryTotals]


# ---------- Helpers ----------
class HelperBase(BaseModel):
    first_name: constr(strip_whitespace=True, min_length=1, max_length=100)
    last_name: Optional[constr(strip_whitespace=True, max_length=100)] = None
    phone: Optional[constr(strip_whitespace=True, max_length=30)] = None
    email: Optional[constr(strip_whitespace=True, max_length=150)] = None
    default_work_rate: DecimalMoney = Field(default=15.000)
    default_travel_rate: DecimalMoney = Field(default=7.250)
    is_active: bool = True
    notes: Optional[str] = None


class HelperCreate(HelperBase):
    pass


class HelperUpdate(BaseModel):
    first_name: Optional[constr(strip_whitespace=True,
                                min_length=1, max_length=100)] = None
    last_name: Optional[constr(strip_whitespace=True, max_length=100)] = None
    phone: Optional[constr(strip_whitespace=True, max_length=30)] = None
    email: Optional[constr(strip_whitespace=True, max_length=150)] = None
    default_work_rate: Optional[DecimalMoney] = None
    default_travel_rate: Optional[DecimalMoney] = None
    is_active: Optional[bool] = None
    notes: Optional[str] = None


class HelperResponse(HelperBase):
    id: int
    created_at: Optional[DateTime] = None
    updated_at: Optional[DateTime] = None

    class Config:
        from_attributes = True


class HelpersListResponse(BaseModel):
    items: List[HelperResponse]


# ---------- Helper Time Entries ----------
class HelperTimeEntryBase(BaseModel):
    helper_id: int
    work_event_id: Optional[int] = None
    helper_payroll_period_id: Optional[int] = None

    # Estos campos siguen aquí para respuestas/listados legacy o joins,
    # pero el CREATE nuevo ya no los manda dentro de cada helper.
    client_id: int
    work_date: Date
    start_time: Optional[Time] = None
    end_time: Optional[Time] = None

    work_minutes: Optional[int] = Field(default=None, ge=0)
    travel_minutes: int = Field(default=0, ge=0)
    notes: Optional[str] = None

    @model_validator(mode="after")
    def validate_times(self):
        if self.start_time is not None and self.end_time is None:
            raise ValueError(
                "end_time is required when start_time is provided")

        if self.end_time is not None and self.start_time is None:
            raise ValueError(
                "start_time is required when end_time is provided")

        if (
            self.start_time is not None
            and self.end_time is not None
            and self.end_time <= self.start_time
        ):
            raise ValueError("end_time must be greater than start_time")

        return self


class HelperTimeEntryHelperCreate(BaseModel):
    helper_id: int
    work_minutes: Optional[int] = Field(default=None, ge=0)
    travel_minutes: int = Field(default=0, ge=0)
    notes: Optional[str] = None


class HelperTimeEntryCreate(BaseModel):
    client_id: int
    work_date: Date
    start_time: Optional[Time] = None
    end_time: Optional[Time] = None
    notes: Optional[str] = None
    helpers: List[HelperTimeEntryHelperCreate] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_times(self):
        if self.start_time is not None and self.end_time is None:
            raise ValueError(
                "end_time is required when start_time is provided")

        if self.end_time is not None and self.start_time is None:
            raise ValueError(
                "start_time is required when end_time is provided")

        if (
            self.start_time is not None
            and self.end_time is not None
            and self.end_time <= self.start_time
        ):
            raise ValueError("end_time must be greater than start_time")

        helper_ids = [helper.helper_id for helper in self.helpers]

        if len(helper_ids) != len(set(helper_ids)):
            raise ValueError(
                "helpers cannot contain duplicated helper_id values")

        return self


class HelperTimeEntryUpdate(BaseModel):
    helper_id: Optional[int] = None
    work_event_id: Optional[int] = None
    helper_payroll_period_id: Optional[int] = None
    work_date: Optional[Date] = None
    client_id: Optional[int] = None
    start_time: Optional[Time] = None
    end_time: Optional[Time] = None
    work_minutes: Optional[int] = Field(default=None, ge=0)
    travel_minutes: Optional[int] = Field(default=None, ge=0)
    notes: Optional[str] = None

    @model_validator(mode="after")
    def validate_times(self):
        if self.start_time is not None and self.end_time is None:
            raise ValueError(
                "end_time is required when start_time is provided")

        if self.end_time is not None and self.start_time is None:
            raise ValueError(
                "start_time is required when end_time is provided")

        if (
            self.start_time is not None
            and self.end_time is not None
            and self.end_time <= self.start_time
        ):
            raise ValueError("end_time must be greater than start_time")

        return self


class HelperTimeEntryResponse(BaseModel):
    id: int

    helper_id: int
    helper_name: Optional[str] = None

    work_event_id: Optional[int] = None
    helper_payroll_period_id: Optional[int] = None

    work_date: Date

    client_id: int
    client_name: Optional[str] = None

    location_id: Optional[int] = None
    location_name: Optional[str] = None

    start_time: Optional[Time] = None
    end_time: Optional[Time] = None
    work_minutes: int = 0

    service_amount: Optional[DecimalCurrency] = None
    service_type: Optional[ServiceType] = None
    service_frequency: Optional[ServiceFrequency] = None

    payment_method: Optional[ClientPaymentMethod] = None
    client_payment_status: ClientPaymentDisplayStatus = "Planned"
    payment_received_date: Optional[Date] = None

    payroll_period_start: Optional[Date] = None
    payroll_period_end: Optional[Date] = None
    payroll_status: Optional[HelperPayrollStatus] = None

    created_at: Optional[DateTime] = None
    updated_at: Optional[DateTime] = None

    class Config:
        from_attributes = True


class HelperTimeEntryCreateResponse(BaseModel):
    work_event_id: int
    entries: List[HelperTimeEntryResponse]


class HelperTimeEntryPayrollDetailResponse(BaseModel):
    id: int
    helper_id: int
    work_event_id: Optional[int] = None
    helper_payroll_period_id: Optional[int] = None
    work_date: Date
    client_name: str
    description: Optional[str] = None
    start_time: Optional[Time] = None
    end_time: Optional[Time] = None
    work_minutes: int
    travel_minutes: int
    work_hours: DecimalMoney
    travel_hours: DecimalMoney
    work_rate: DecimalMoney
    travel_rate: DecimalMoney
    line_total: DecimalMoney
    notes: Optional[str] = None
    created_at: Optional[DateTime] = None
    updated_at: Optional[DateTime] = None

    class Config:
        from_attributes = True


class HelperTimeEntriesListResponse(BaseModel):
    items: List[HelperTimeEntryResponse]


# ---------- Helper Payroll Periods ----------
class HelperPayrollPeriodBase(BaseModel):
    helper_id: int
    period_start: Date
    period_end: Date
    pay_date: Optional[Date] = None
    work_rate: DecimalMoney
    travel_rate: DecimalMoney
    total_work_minutes: int = Field(default=0, ge=0)
    total_travel_minutes: int = Field(default=0, ge=0)
    work_amount: DecimalMoney = Field(default=0.000)
    travel_amount: DecimalMoney = Field(default=0.000)
    total_amount: DecimalMoney = Field(default=0.000)
    status: HelperPayrollStatus = "Open"
    notes: Optional[str] = None

    @model_validator(mode="after")
    def validate_period_dates(self):
        if self.period_end < self.period_start:
            raise ValueError(
                "period_end must be greater than or equal to period_start")
        return self


class HelperPayrollPeriodCreate(HelperPayrollPeriodBase):
    pass


class HelperPayrollPeriodUpdate(BaseModel):
    helper_id: Optional[int] = None
    period_start: Optional[Date] = None
    period_end: Optional[Date] = None
    pay_date: Optional[Date] = None
    work_rate: Optional[DecimalMoney] = None
    travel_rate: Optional[DecimalMoney] = None
    total_work_minutes: Optional[int] = Field(default=None, ge=0)
    total_travel_minutes: Optional[int] = Field(default=None, ge=0)
    work_amount: Optional[DecimalMoney] = None
    travel_amount: Optional[DecimalMoney] = None
    total_amount: Optional[DecimalMoney] = None
    status: Optional[HelperPayrollStatus] = None
    notes: Optional[str] = None

    @model_validator(mode="after")
    def validate_period_dates(self):
        if self.period_start and self.period_end and self.period_end < self.period_start:
            raise ValueError(
                "period_end must be greater than or equal to period_start")
        return self


class HelperPayrollPeriodResponse(BaseModel):
    id: int
    helper_id: int
    helper_name: Optional[str] = None
    period_start: Date
    period_end: Date
    pay_date: Optional[Date] = None
    work_rate: DecimalMoney
    travel_rate: DecimalMoney
    total_work_minutes: int
    total_travel_minutes: int
    work_amount: DecimalMoney
    travel_amount: DecimalMoney
    total_amount: DecimalMoney
    status: HelperPayrollStatus
    notes: Optional[str] = None
    created_at: Optional[DateTime] = None
    updated_at: Optional[DateTime] = None

    class Config:
        from_attributes = True


class HelperPayrollPeriodDetailResponse(BaseModel):
    id: int
    helper_id: int
    helper_name: Optional[str] = None
    period_start: Date
    period_end: Date
    pay_date: Optional[Date] = None
    work_rate: DecimalMoney
    travel_rate: DecimalMoney
    total_work_minutes: int
    total_travel_minutes: int
    work_amount: DecimalMoney
    travel_amount: DecimalMoney
    total_amount: DecimalMoney
    status: HelperPayrollStatus
    notes: Optional[str] = None
    created_at: Optional[DateTime] = None
    updated_at: Optional[DateTime] = None
    time_entries: List[HelperTimeEntryPayrollDetailResponse] = []

    class Config:
        from_attributes = True


class HelperPayrollPeriodsListResponse(BaseModel):
    items: List[HelperPayrollPeriodResponse]


class HelperPayrollGenerateRequest(BaseModel):
    helper_id: int
    period_start: Date
    period_end: Date
    pay_date: Optional[Date] = None

    @model_validator(mode="after")
    def validate_period_dates(self):
        if self.period_end < self.period_start:
            raise ValueError(
                "period_end must be greater than or equal to period_start")
        return self


class HelperPayrollMarkPaidRequest(BaseModel):
    pay_date: Date


# ---------- Clients ----------
class ClientBase(BaseModel):
    name: constr(strip_whitespace=True, min_length=1, max_length=150)
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    notes: Optional[str] = None
    is_active: bool = True


class ClientCreate(ClientBase):
    pass


class ClientUpdate(BaseModel):
    name: Optional[constr(strip_whitespace=True,
                          min_length=1, max_length=150)] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    notes: Optional[str] = None
    is_active: Optional[bool] = None


class ClientResponse(ClientBase):
    id: int
    created_at: DateTime
    updated_at: DateTime
    locations_count: int = 0

    class Config:
        from_attributes = True


# ---------- Client Locations ----------
class ClientLocationBase(BaseModel):
    location_name: constr(strip_whitespace=True, min_length=1, max_length=100)

    street_line1: Optional[constr(
        strip_whitespace=True, max_length=150)] = None
    street_line2: Optional[constr(
        strip_whitespace=True, max_length=150)] = None
    city: Optional[constr(strip_whitespace=True, max_length=100)] = None
    state: Optional[constr(strip_whitespace=True, max_length=50)] = None
    postal_code: Optional[constr(strip_whitespace=True, max_length=20)] = None
    country: constr(strip_whitespace=True, max_length=50) = "USA"

    square_feet: Optional[int] = Field(default=None, ge=0)
    bedrooms: Optional[DecimalRooms] = None
    bathrooms: Optional[DecimalRooms] = None

    access_notes: Optional[str] = None
    service_notes: Optional[str] = None

    is_primary: bool = False
    is_active: bool = True


class ClientLocationCreate(ClientLocationBase):
    pass


class ClientLocationUpdate(BaseModel):
    location_name: Optional[constr(
        strip_whitespace=True, min_length=1, max_length=100)] = None

    street_line1: Optional[constr(
        strip_whitespace=True, max_length=150)] = None
    street_line2: Optional[constr(
        strip_whitespace=True, max_length=150)] = None
    city: Optional[constr(strip_whitespace=True, max_length=100)] = None
    state: Optional[constr(strip_whitespace=True, max_length=50)] = None
    postal_code: Optional[constr(strip_whitespace=True, max_length=20)] = None
    country: Optional[constr(strip_whitespace=True, max_length=50)] = None

    square_feet: Optional[int] = Field(default=None, ge=0)
    bedrooms: Optional[DecimalRooms] = None
    bathrooms: Optional[DecimalRooms] = None

    access_notes: Optional[str] = None
    service_notes: Optional[str] = None

    is_primary: Optional[bool] = None
    is_active: Optional[bool] = None


class ClientLocationResponse(ClientLocationBase):
    id: int
    client_id: int
    created_at: DateTime
    updated_at: DateTime

    class Config:
        from_attributes = True


class ClientWithLocationsResponse(ClientResponse):
    locations: List[ClientLocationResponse] = Field(default_factory=list)


class ClientLocationsListResponse(BaseModel):
    items: List[ClientLocationResponse]

# ---------- Helper Work Events ----------


class HelperWorkEventHelperCreate(BaseModel):
    helper_id: int
    work_minutes: Optional[int] = Field(default=None, ge=0)
    travel_minutes: int = Field(default=0, ge=0)
    notes: Optional[str] = None


class HelperWorkEventCreate(BaseModel):
    client_id: int
    location_id: int

    work_date: Date

    start_time: Optional[Time] = None
    end_time: Optional[Time] = None

    alma_work_minutes: Optional[int] = Field(default=None, ge=0)
    oscar_work_minutes: Optional[int] = Field(default=None, ge=0)

    service_amount: Optional[DecimalCurrency] = None
    service_type: Optional[ServiceType] = None
    service_frequency: Optional[ServiceFrequency] = None

    payment_method: Optional[ClientPaymentMethod] = None
    payment_status: ClientPaymentStatus = "Pending"
    payment_received_date: Optional[Date] = None

    notes: Optional[str] = None

    helpers: List[HelperWorkEventHelperCreate] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_work_event(self):
        helper_ids = [helper.helper_id for helper in self.helpers]

        if len(helper_ids) != len(set(helper_ids)):
            raise ValueError("Duplicate helpers are not allowed")

        # Both times must be provided together.
        if (self.start_time is None) != (self.end_time is None):
            raise ValueError(
                "Start time and end time must both be provided or both be empty"
            )

        if (
            self.start_time is not None
            and self.end_time is not None
            and self.end_time <= self.start_time
        ):
            raise ValueError("End time must be after start time")

        # A paid event always receives a payment date.
        if self.payment_status == "Collected" and self.payment_received_date is None:
            self.payment_received_date = self.work_date

        # Pending events must not carry a payment date.
        if self.payment_status == "Pending":
            self.payment_received_date = None

        return self


class HelperWorkEventUpdate(BaseModel):
    client_id: Optional[int] = None
    location_id: Optional[int] = None
    work_date: Optional[Date] = None

    start_time: Optional[Time] = None
    end_time: Optional[Time] = None

    alma_work_minutes: Optional[int] = Field(default=None, ge=0)
    oscar_work_minutes: Optional[int] = Field(default=None, ge=0)

    service_amount: Optional[DecimalCurrency] = None
    service_type: Optional[ServiceType] = None
    service_frequency: Optional[ServiceFrequency] = None

    payment_method: Optional[ClientPaymentMethod] = None
    payment_status: Optional[ClientPaymentStatus] = None
    payment_received_date: Optional[Date] = None

    notes: Optional[str] = None
    helpers: Optional[List[HelperWorkEventHelperCreate]] = None

    @model_validator(mode="after")
    def validate_work_event_update(self):
        if self.helpers is not None:
            if not self.helpers:
                raise ValueError("At least one helper is required")

            helper_ids = [helper.helper_id for helper in self.helpers]

            if len(helper_ids) != len(set(helper_ids)):
                raise ValueError("Duplicate helpers are not allowed")

        # Validate time order only when both values are included.
        # Final partial-update validation should also use the stored event in CRUD.
        if (
            self.start_time is not None
            and self.end_time is not None
            and self.end_time <= self.start_time
        ):
            raise ValueError("End time must be after start time")

        if self.payment_status == "Pending":
            self.payment_received_date = None

        if (
            self.payment_status == "Collected"
            and self.payment_received_date is None
            and self.work_date is not None
        ):
            self.payment_received_date = self.work_date

        return self


class HelperWorkEventHelperResponse(BaseModel):
    id: int
    helper_id: int
    work_minutes: Optional[int] = None
    travel_minutes: int
    notes: Optional[str] = None

    class Config:
        from_attributes = True


class HelperWorkEventResponse(BaseModel):
    id: int
    client_id: int

    # Historical events may not have a location.
    location_id: Optional[int] = None

    work_date: Date

    # Planned events may not have times yet.
    start_time: Optional[Time] = None
    end_time: Optional[Time] = None

    alma_work_minutes: Optional[int] = None
    oscar_work_minutes: Optional[int] = None

    service_amount: Optional[DecimalCurrency] = None
    service_type: Optional[ServiceType] = None
    service_frequency: Optional[ServiceFrequency] = None

    payment_method: Optional[ClientPaymentMethod] = None
    payment_status: ClientPaymentStatus
    payment_received_date: Optional[Date] = None

    notes: Optional[str] = None

    created_at: DateTime
    updated_at: DateTime

    time_entries: List[HelperWorkEventHelperResponse] = Field(
        default_factory=list
    )

    class Config:
        from_attributes = True

# ---------- Service History ----------


class ServiceHistoryTeamMember(BaseModel):
    name: str
    work_minutes: int = Field(ge=0)


class ServiceHistoryItem(BaseModel):
    id: int
    work_date: Date

    client_id: int
    client_name: str

    location_id: Optional[int] = None
    location_name: Optional[str] = None

    service_type: Optional[ServiceType] = None
    service_frequency: Optional[ServiceFrequency] = None
    service_amount: Optional[DecimalCurrency] = None

    start_time: Optional[Time] = None
    end_time: Optional[Time] = None
    duration_minutes: int = Field(default=0, ge=0)

    team: List[ServiceHistoryTeamMember] = Field(
        default_factory=list
    )
    total_labor_minutes: int = Field(default=0, ge=0)

    payment_status: ClientPaymentStatus
    payment_method: Optional[ClientPaymentMethod] = None
    payment_received_date: Optional[Date] = None

    notes: Optional[str] = None


class ServiceHistorySummary(BaseModel):
    services: int = Field(default=0, ge=0)
    total_amount: DecimalCurrency
    collected_amount: DecimalCurrency
    pending_amount: DecimalCurrency


class ServiceHistoryResponse(BaseModel):
    summary: ServiceHistorySummary
    items: List[ServiceHistoryItem] = Field(
        default_factory=list
    )
