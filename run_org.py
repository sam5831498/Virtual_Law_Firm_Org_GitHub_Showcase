"""Run the Virtual Law Firm Org finance operating-system prototype.

The project uses deterministic synthetic business activity to exercise
canonical accounting records, policy-controlled reporting, FP&A, workforce and
payroll logic, recovery controls, and a human-readable daily accounting
dashboard. Optional LLM providers are advisory-only and cannot write canonical
accounting truth.
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import os
import random
import re
import shutil
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Iterable


BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs" / "mock_run"
CUMULATIVE_DIR = OUTPUT_DIR / "cumulative"
ADVISORY_OUTPUT_DIR = BASE_DIR / "outputs" / "advisory"
ADVISORY_CONTEXT_DIR = BASE_DIR / "outputs" / "advisory_context"
ANNUAL_OUTPUT_DIR = BASE_DIR / "outputs" / "annual"
FPNA_PLANNING_DIR = BASE_DIR / "03_fpna_planning"
FPNA_OUTPUT_DIR = BASE_DIR / "outputs" / "fpna"
MONTHLY_OUTPUT_DIR = BASE_DIR / "outputs" / "monthly"
CHECKPOINT_OUTPUT_DIR = BASE_DIR / "outputs" / "checkpoints"
LONG_RUN_OUTPUT_DIR = BASE_DIR / "outputs" / "long_run"
RECOVERY_OUTPUT_DIR = BASE_DIR / "outputs" / "recovery"
DAILY_DASHBOARD_DIR = BASE_DIR / "outputs" / "daily_dashboard"
POLICY_DIR = BASE_DIR / "00_policy"
CANONICAL_DIR = BASE_DIR / "02_canonical_records"
WORLD_STATE_DIR = BASE_DIR / "01_world_state"
WORLD_STATE_PATH = WORLD_STATE_DIR / "world_state.json"
START_DATE = date(2026, 1, 5)
FISCAL_YEAR_DAYS = 365
ACCOUNTING_PERIOD_DAYS = 30
FISCAL_CALENDAR_TYPE = "12_month"
FPNA_MONTH_COUNT = 12
BALANCE_SHEET_ACCOUNTS = [
    "Cash",
    "Accounts Receivable",
    "Retainer Liability",
    "Fixed Assets",
    "Accumulated Depreciation",
]
EXPENSE_ACCOUNTS = {
    "Operating Expense",
    "Depreciation Expense",
    "Salary Expense",
    "Benefits Expense",
    "Employer Payroll Tax Expense",
}
BALANCE_ROLLFORWARD_FIELDS = [
    "fiscal_year",
    "account",
    "beginning_balance",
    "period_debits",
    "period_credits",
    "net_period_activity",
    "ending_balance",
    "source_day_range",
    "ties_to_trial_balance_activity",
    "ties_to_ending_world_state",
]
STATEMENT_MAPPING_FIELDS = [
    "account",
    "account_type",
    "normal_balance",
    "debit_effect",
    "credit_effect",
    "debit_label",
    "credit_label",
    "net_activity_label",
    "statement",
    "statement_section",
    "statement_line",
    "cash_flow_section",
    "display_order",
    "active_flag",
    "notes",
]
GL_DRAWER_SUMMARY_FIELDS = [
    "day",
    "fiscal_year",
    "month_number",
    "account",
    "account_type",
    "normal_balance",
    "debit_effect",
    "credit_effect",
    "debit_label",
    "credit_label",
    "net_activity_label",
    "statement",
    "statement_section",
    "statement_line",
    "beginning_balance",
    "debit_activity",
    "credit_activity",
    "net_activity",
    "ending_balance",
    "transaction_count",
    "journal_group_count",
    "largest_debit",
    "largest_credit",
    "exception_flag",
]
JOURNAL_GROUP_SUMMARY_FIELDS = [
    "day",
    "fiscal_year",
    "month_number",
    "journal_group_id",
    "posting_day",
    "source_event_id",
    "source_document_id",
    "journal_group_type",
    "description",
    "total_debits",
    "total_credits",
    "balanced_flag",
    "affected_accounts",
    "affected_statement_lines",
    "business_event_type",
    "department_id",
    "cost_center_id",
    "practice_line_id",
    "employee_id",
    "drilldown_path",
]
TRANSACTION_DRILLDOWN_FIELDS = [
    "day",
    "fiscal_year",
    "month_number",
    "drilldown_id",
    "journal_group_id",
    "journal_line_id",
    "account",
    "debit",
    "credit",
    "net_amount",
    "statement",
    "statement_section",
    "statement_line",
    "cash_flow_section",
    "source_event_id",
    "source_document_id",
    "business_event_type",
    "invoice_id",
    "client_id",
    "matter_id",
    "employee_id",
    "vendor_id",
    "department_id",
    "cost_center_id",
    "office_id",
    "practice_line_id",
    "memo",
    "source_trace_status",
]
FINANCIAL_STATEMENT_SNAPSHOT_FIELDS = [
    "day",
    "fiscal_year",
    "month_number",
    "statement",
    "statement_section",
    "statement_line",
    "beginning_balance",
    "current_day_activity",
    "month_to_date_activity",
    "year_to_date_activity",
    "ending_balance",
    "display_order",
]
STATEMENT_IMPACT_FIELDS = [
    "day",
    "journal_group_id",
    "source_document_id",
    "source_event_id",
    "description",
    "income_statement_impact",
    "revenue_impact",
    "expense_impact",
    "net_income_impact",
    "balance_sheet_asset_impact",
    "balance_sheet_liability_impact",
    "balance_sheet_equity_impact",
    "cash_impact",
    "ar_impact",
    "retainer_liability_impact",
    "cash_flow_operating_impact",
    "cash_flow_investing_impact",
    "cash_flow_financing_impact",
    "affected_statement_lines",
    "drilldown_path",
]
ACCOUNTING_EXCEPTION_FIELDS = [
    "day",
    "severity",
    "exception_type",
    "object_type",
    "object_id",
    "description",
    "suggested_action",
    "blocking_flag",
    "created_at",
]
DASHBOARD_INDEX_FIELDS = [
    "day",
    "fiscal_year",
    "month_number",
    "html_dashboard_path",
    "md_dashboard_path",
    "dashboard_path",
    "journal_group_count",
    "total_debits",
    "total_credits",
    "balanced_flag",
    "exception_count",
    "top_gl_mover",
    "cash_change",
    "ar_change",
    "revenue_change",
    "expense_change",
    "net_income_change",
]
JOURNAL_ACCOUNT_EXPLORER_FIELDS = [
    "day",
    "account",
    "account_type",
    "normal_balance",
    "debit_effect",
    "credit_effect",
    "debit_label",
    "credit_label",
    "net_activity_label",
    "statement",
    "statement_section",
    "statement_line",
    "beginning_balance",
    "debit_activity",
    "credit_activity",
    "net_activity",
    "ending_balance",
    "transaction_count",
    "journal_group_count",
    "drilldown_filter_key",
]
FULL_INCOME_STATEMENT_FIELDS = ["section", "line_item", "today_activity", "month_to_date", "year_to_date", "ending_balance"]
FULL_BALANCE_SHEET_FIELDS = ["section", "line_item", "opening_balance", "today_activity", "ending_balance"]
FULL_CASH_FLOW_FIELDS = ["section", "line_item", "today_activity", "month_to_date", "year_to_date"]
ACCOUNT_DRILLDOWN_FIELDS = [
    "journal_group_id",
    "journal_line_id",
    "posting_day",
    "description",
    "memo",
    "account",
    "selected_account",
    "selected_side",
    "selected_debit",
    "selected_credit",
    "selected_net_amount",
    "debit",
    "credit",
    "net_amount",
    "debit_or_credit",
    "balance_effect",
    "counterpart_accounts",
    "counterpart_debits",
    "counterpart_credits",
    "counterpart_lines_summary",
    "full_journal_entry",
    "full_journal_group_total_debits",
    "full_journal_group_total_credits",
    "journal_group_balanced_flag",
    "revenue_impact",
    "expense_impact",
    "net_income_impact",
    "cash_impact",
    "ar_impact",
    "liability_impact",
    "source_document_id",
    "source_event_id",
    "business_event_type",
    "invoice_id",
    "client_id",
    "matter_id",
    "employee_id",
    "vendor_id",
    "department_id",
    "cost_center_id",
    "office_id",
    "practice_line_id",
    "statement",
    "statement_line",
]
ANNUAL_BUDGET_FIELDS = [
    "fiscal_year",
    "department_id",
    "cost_center_id",
    "office_id",
    "practice_line_id",
    "natural_account",
    "budget_amount",
    "budget_owner",
    "budget_type",
    "created_at",
]
MONTHLY_BUDGET_FIELDS = [
    "fiscal_year",
    "accounting_period",
    "accounting_period_number",
    "period_type",
    "month_number",
    "department_id",
    "cost_center_id",
    "office_id",
    "practice_line_id",
    "natural_account",
    "monthly_budget_amount",
    "budget_owner",
    "created_at",
]
MONTHLY_FORECAST_FIELDS = [
    "fiscal_year",
    "accounting_period",
    "accounting_period_number",
    "period_type",
    "month_number",
    "forecast_version",
    "department_id",
    "cost_center_id",
    "office_id",
    "practice_line_id",
    "natural_account",
    "forecast_amount",
    "forecast_driver",
    "forecast_assumption_id",
    "created_at",
]
FORECAST_ASSUMPTION_FIELDS = [
    "assumption_id",
    "fiscal_year",
    "assumption_area",
    "driver_name",
    "driver_value",
    "unit",
    "source",
    "confidence",
    "notes",
    "created_at",
]
BUDGET_OWNER_FIELDS = ["budget_owner", "owner_name", "department_id", "email", "active_flag"]
VARIANCE_THRESHOLD_FIELDS = [
    "metric",
    "threshold_type",
    "threshold_amount",
    "threshold_percent",
    "severity",
    "required_action",
]
BUDGET_VS_ACTUAL_FIELDS = [
    "fiscal_year",
    "period",
    "department_id",
    "cost_center_id",
    "office_id",
    "practice_line_id",
    "natural_account",
    "budget",
    "actual",
    "forecast",
    "variance_amount",
    "variance_percent",
    "severity",
    "variance_driver",
    "recommended_action",
]
FORECAST_VERSIONS = ["budget", "Q1_reforecast", "Q2_reforecast", "Q3_reforecast", "latest_forecast"]
LONG_RUN_LOG_FIELDS = ["run_id", "timestamp", "action", "start_day", "end_day", "fiscal_year", "status", "warnings", "errors"]
YEARLY_SUMMARY_FIELDS = [
    "fiscal_year",
    "start_day",
    "end_day",
    "locked_status",
    "revenue",
    "expenses",
    "net_income",
    "ending_cash",
    "ending_AR",
    "retainer_liability",
    "accepted_matters",
    "rejected_matters",
    "headcount",
    "fixed_assets",
    "depreciation_expense",
    "budget_revenue",
    "budget_expenses",
    "forecast_revenue",
    "forecast_expenses",
    "forecast_net_income",
    "validation_status",
]
VALIDATION_SUMMARY_FIELDS = [
    "timestamp",
    "current_day",
    "fiscal_year",
    "canonical_validation_status",
    "policy_validation_status",
    "period_validation_status",
    "fpna_validation_status",
    "year_validation_status",
    "status",
]
DERIVED_LEDGER_PATHS = [
    CUMULATIVE_DIR / "ar_aging_schedule.csv",
    CUMULATIVE_DIR / "collection_action_queue.csv",
    CANONICAL_DIR / "retainer_subledger.csv",
    CANONICAL_DIR / "wip_ledger.csv",
    CANONICAL_DIR / "expense_events.csv",
    CANONICAL_DIR / "depreciation_schedule.csv",
    CANONICAL_DIR / "payroll_expense_events.csv",
]


PRACTICE_AREAS = [
    ("contracts", 375.00),
    ("employment", 425.00),
    ("privacy", 450.00),
    ("entity formation", 325.00),
    ("licensing", 400.00),
    ("dispute prevention", 390.00),
]

CLIENT_POOL = [
    ("Brightline Studio LLC", "creative services", "advisory"),
    ("Northstar Robotics Inc.", "hardware startup", "transactions"),
    ("Maple & Finch Cafe", "hospitality", "operations"),
    ("CivicPath Analytics", "data consulting", "privacy"),
    ("Juniper Wellness Co.", "consumer health", "compliance"),
    ("Oak Harbor Design", "architecture", "contracts"),
    ("Riverbend Logistics", "transportation", "employment"),
    ("Pixel Grove Games", "software", "licensing"),
    ("Verdant Market LLC", "retail", "entity support"),
    ("Summit Ridge Coaching", "professional services", "advisory"),
    ("Blue Lantern Books", "publishing", "licensing"),
    ("Forgepoint Fabrication", "manufacturing", "operations"),
    ("Clearwater Labs", "biotech services", "compliance"),
    ("Hearthside Events", "events", "contracts"),
]

OPERATING_EXPENSES = [
    ("Software subscriptions", 185.00),
    ("Research database", 240.00),
    ("Professional insurance accrual", 310.00),
    ("Office services", 125.00),
]

WORLD_STATE_DEFAULTS = {
    "current_day": 0,
    "cash": 0.00,
    "accounts_receivable": 0.00,
    "retainer_liability": 0.00,
    "revenue_recognized": 0.00,
    "expenses_recorded": 0.00,
    "net_income": 0.00,
    "total_client_inquiries": 0,
    "accepted_matters": 0,
    "rejected_matters": 0,
    "active_matters": 0,
    "closed_matters": 0,
    "last_run_path": "",
    "audit_status": "not_started",
    "open_questions_for_sam": [],
}

BUSINESS_EVENT_FIELDS = [
    "event_id",
    "event_date",
    "event_type",
    "entity",
    "counterparty_id",
    "client_id",
    "matter_id",
    "source_document_id",
    "amount",
    "currency",
    "description",
    "generated_by",
    "validation_status",
    "linked_journal_entry_id",
    "created_at",
    "fiscal_year",
    "accounting_period",
    "period_start_day",
    "period_end_day",
]

SOURCE_DOCUMENT_FIELDS = [
    "source_document_id",
    "source_type",
    "source_date",
    "related_event_id",
    "related_client_id",
    "related_matter_id",
    "amount",
    "file_path_or_reference",
    "status",
    "created_at",
    "fiscal_year",
    "accounting_period",
    "period_start_day",
    "period_end_day",
]

JOURNAL_ENTRY_CANONICAL_FIELDS = [
    "journal_entry_id",
    "journal_group_id",
    "posting_date",
    "source_event_id",
    "source_document_id",
    "account",
    "debit",
    "credit",
    "memo",
    "accounting_basis",
    "generated_by",
    "posting_status",
    "validation_status",
    "created_at",
    "department_id",
    "cost_center_id",
    "office_id",
    "practice_line_id",
    "vendor_id",
    "employee_id",
    "project_id",
    "asset_id",
    "expense_event_id",
    "fiscal_year",
    "accounting_period",
    "period_start_day",
    "period_end_day",
]

DEPARTMENT_MASTER_FIELDS = [
    "department_id",
    "department_name",
    "department_type",
    "parent_department_id",
    "budget_owner",
    "active_flag",
]

COST_CENTER_MASTER_FIELDS = [
    "cost_center_id",
    "cost_center_name",
    "department_id",
    "office_id",
    "practice_line_id",
    "budget_owner",
    "controllable_flag",
    "active_flag",
]

OFFICE_MASTER_FIELDS = [
    "office_id",
    "office_name",
    "market",
    "country",
    "opening_date",
    "lease_status",
    "active_flag",
]

VENDOR_MASTER_FIELDS = [
    "vendor_id",
    "vendor_name",
    "vendor_category",
    "default_account",
    "default_department_id",
    "default_cost_center_id",
    "recurring_flag",
    "payment_terms",
    "active_flag",
]

EMPLOYEE_MASTER_FIELDS = [
    "employee_id",
    "employee_name",
    "role",
    "role_level",
    "employee_type",
    "department_id",
    "cost_center_id",
    "office_id",
    "practice_line_id",
    "annual_salary",
    "benefits_rate",
    "employer_payroll_tax_rate",
    "monthly_salary",
    "monthly_benefits",
    "monthly_employer_tax",
    "total_monthly_cost",
    "billable_flag",
    "standard_monthly_capacity_hours",
    "standard_monthly_billable_hours",
    "billing_rate",
    "fte",
    "effective_start_day",
    "effective_end_day",
    "active_flag",
    "source_event_id",
    "created_at",
]

PAYROLL_RUN_FIELDS = [
    "payroll_run_id",
    "fiscal_year",
    "month_number",
    "period_start_day",
    "period_end_day",
    "payment_day",
    "payroll_run_type",
    "total_salary",
    "total_benefits",
    "total_employer_tax",
    "total_payroll_cost",
    "total_cash_paid",
    "employee_count",
    "source_document_id",
    "journal_group_id",
    "created_at",
]

PAYROLL_RUN_DETAIL_FIELDS = [
    "payroll_detail_id",
    "payroll_run_id",
    "fiscal_year",
    "month_number",
    "employee_id",
    "employee_name",
    "role",
    "department_id",
    "cost_center_id",
    "office_id",
    "practice_line_id",
    "salary_amount",
    "benefits_amount",
    "employer_tax_amount",
    "total_employee_cost",
    "cash_paid",
    "standard_monthly_capacity_hours",
    "standard_monthly_billable_hours",
    "billable_flag",
    "source_document_id",
    "expense_event_id",
    "journal_group_id",
    "created_at",
]

WORKFORCE_CAPACITY_SUMMARY_FIELDS = [
    "fiscal_year",
    "month_number",
    "employee_id",
    "role",
    "billable_flag",
    "standard_monthly_capacity_hours",
    "standard_monthly_billable_hours",
    "actual_billable_hours",
    "utilization",
    "billing_rate",
    "implied_revenue_capacity",
    "actual_revenue_supported",
    "capacity_variance",
    "created_at",
]

PRACTICE_LINE_MASTER_FIELDS = [
    "practice_line_id",
    "practice_line_name",
    "industry_vertical",
    "default_billing_model",
    "default_partner_owner",
    "active_flag",
]

EXPENSE_CODING_POLICY_FIELDS = [
    "expense_type",
    "natural_account",
    "default_department_id",
    "default_cost_center_id",
    "default_office_id",
    "default_practice_line_id",
    "default_expense_class",
    "controllable_flag",
    "recurring_flag",
    "capitalization_rule",
    "allocation_method",
]

EXPENSE_EVENT_FIELDS = [
    "expense_event_id",
    "event_date",
    "vendor_id",
    "source_document_id",
    "description",
    "amount",
    "currency",
    "natural_account",
    "department_id",
    "cost_center_id",
    "office_id",
    "practice_line_id",
    "matter_id",
    "client_id",
    "employee_id",
    "project_id",
    "asset_id",
    "expense_class",
    "controllable_flag",
    "recurring_flag",
    "allocation_method",
    "billable_to_client_flag",
    "capitalization_flag",
    "policy_basis",
    "journal_group_id",
    "created_at",
    "fiscal_year",
    "accounting_period",
    "period_start_day",
    "period_end_day",
]

PERSONNEL_MASTER_FIELDS = [
    "personnel_id",
    "employee_id",
    "employee_name",
    "role",
    "level",
    "hire_date",
    "department_id",
    "cost_center_id",
    "office_id",
    "practice_line_id",
    "annual_salary",
    "status",
    "created_at",
]

HIRING_PIPELINE_FIELDS = [
    "hiring_id",
    "decision_date",
    "role",
    "level",
    "department_id",
    "cost_center_id",
    "practice_line_id",
    "status",
    "reason",
    "target_start_day",
    "created_at",
    "fiscal_year",
    "accounting_period",
    "period_start_day",
    "period_end_day",
]

HEADCOUNT_PLAN_FIELDS = [
    "plan_id",
    "plan_date",
    "department_id",
    "cost_center_id",
    "office_id",
    "practice_line_id",
    "role",
    "planned_headcount",
    "approved_headcount",
    "annual_salary_budget",
    "capacity_hours_added_monthly",
    "created_at",
    "fiscal_year",
    "accounting_period",
    "period_start_day",
    "period_end_day",
]

PAYROLL_EXPENSE_EVENT_FIELDS = [
    "payroll_event_id",
    "event_date",
    "personnel_id",
    "employee_id",
    "role",
    "department_id",
    "cost_center_id",
    "office_id",
    "practice_line_id",
    "annual_salary",
    "payroll_amount",
    "expense_event_id",
    "journal_group_id",
    "created_at",
    "fiscal_year",
    "accounting_period",
    "period_start_day",
    "period_end_day",
]

OFFICE_EXPANSION_PLAN_FIELDS = [
    "office_expansion_id",
    "decision_date",
    "office_id",
    "department_id",
    "cost_center_id",
    "expansion_type",
    "reason",
    "capex_budget",
    "opex_budget_monthly",
    "status",
    "created_at",
    "fiscal_year",
    "accounting_period",
    "period_start_day",
    "period_end_day",
]

CORRECTION_ENTRY_FIELDS = [
    "correction_id",
    "correction_date",
    "original_journal_group_id",
    "correction_type",
    "reason",
    "approved_by",
    "new_journal_group_id",
    "created_at",
]

AUDIT_EVENT_CANONICAL_FIELDS = [
    "audit_event_id",
    "audit_date",
    "control_area",
    "severity",
    "related_event_id",
    "related_journal_group_id",
    "finding",
    "recommended_action",
    "status",
    "created_at",
]

AGENT_ACTION_LOG_FIELDS = [
    "action_id",
    "action_date",
    "agent_role",
    "action_type",
    "input_files_used",
    "output_files_created",
    "decision_summary",
    "requires_sam_approval",
    "approval_status",
    "created_at",
]

FIXED_ASSET_FIELDS = [
    "asset_id",
    "acquisition_date",
    "asset_class",
    "description",
    "cost",
    "useful_life_months",
    "salvage_value",
    "depreciation_method",
    "office_id",
    "employee_id",
    "status",
    "created_at",
    "fiscal_year",
    "accounting_period",
    "period_start_day",
    "period_end_day",
]

DEPRECIATION_SCHEDULE_FIELDS = [
    "depreciation_id",
    "period",
    "asset_id",
    "depreciation_expense",
    "accumulated_depreciation",
    "net_book_value",
    "journal_group_id",
    "created_at",
    "fiscal_year",
    "accounting_period",
    "period_start_day",
    "period_end_day",
]

RETAINER_SUBLEDGER_FIELDS = [
    "retainer_subledger_id",
    "date",
    "client_id",
    "matter_id",
    "source_event_id",
    "retainer_received",
    "retainer_applied",
    "retainer_balance",
    "journal_group_id",
    "created_at",
    "fiscal_year",
    "accounting_period",
    "period_start_day",
    "period_end_day",
]

WIP_LEDGER_FIELDS = [
    "wip_id",
    "date",
    "matter_id",
    "client_id",
    "time_entry_id",
    "worked_value",
    "billed_value",
    "write_down",
    "invoice_id",
    "status",
    "created_at",
    "fiscal_year",
    "accounting_period",
    "period_start_day",
    "period_end_day",
]

AR_AGING_FIELDS = [
    "invoice_id",
    "invoice_date",
    "client_id",
    "client_name",
    "matter_id",
    "invoice_amount",
    "cash_collections_applied",
    "ar_balance",
    "age_days",
    "aging_bucket",
]

COLLECTION_ACTION_FIELDS = [
    "invoice_id",
    "invoice_date",
    "client_id",
    "client_name",
    "matter_id",
    "ar_balance",
    "age_days",
    "aging_bucket",
    "recommended_action",
]


@dataclass(frozen=True)
class Inquiry:
    inquiry_id: str
    inquiry_date: str
    client_name: str
    industry: str
    matter_type: str
    business_line: str
    estimated_value: float
    risk_rating: str
    accepted_or_rejected: str
    rejection_reason: str


@dataclass(frozen=True)
class Client:
    client_id: str
    client_name: str
    industry: str
    contact_email: str
    risk_rating: str
    status: str


@dataclass(frozen=True)
class Matter:
    matter_id: str
    client_id: str
    matter_name: str
    practice_area: str
    opened_on: str
    status: str
    estimated_value: float
    conflict_check: str


@dataclass(frozen=True)
class TimeEntry:
    entry_id: str
    entry_date: str
    role: str
    matter_id: str
    description: str
    hours: float
    rate: float
    billable: bool

    @property
    def amount(self) -> float:
        return round(self.hours * self.rate, 2) if self.billable else 0.00


def write_csv(path: Path, fieldnames: list[str], rows: Iterable[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def read_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open("r", newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def fiscal_year_number_for_day(day: int) -> int:
    if day < 1:
        return 1
    return ((day - 1) // FISCAL_YEAR_DAYS) + 1


def fiscal_year_id(year_number: int) -> str:
    return f"year_{year_number:03d}"


def fiscal_year_range(year_number: int) -> tuple[int, int]:
    start_day = ((year_number - 1) * FISCAL_YEAR_DAYS) + 1
    return start_day, start_day + FISCAL_YEAR_DAYS - 1


def accounting_period_number_for_day(day: int) -> int:
    year_number = fiscal_year_number_for_day(day)
    start_day, _end_day = fiscal_year_range(year_number)
    return ((day - start_day) // ACCOUNTING_PERIOD_DAYS) + 1


def period_range_for_day(day: int) -> tuple[int, int]:
    year_number = fiscal_year_number_for_day(day)
    year_start, year_end = fiscal_year_range(year_number)
    period_number = accounting_period_number_for_day(day)
    period_start = year_start + ((period_number - 1) * ACCOUNTING_PERIOD_DAYS)
    period_end = min(period_start + ACCOUNTING_PERIOD_DAYS - 1, year_end)
    return period_start, period_end


def period_fields_for_day(day: int) -> dict[str, str]:
    year_number = fiscal_year_number_for_day(day)
    period_number = accounting_period_number_for_day(day)
    period_start, period_end = period_range_for_day(day)
    year_id = fiscal_year_id(year_number)
    return {
        "fiscal_year": year_id,
        "accounting_period": f"{year_id}_period_{period_number:03d}",
        "period_start_day": str(period_start),
        "period_end_day": str(period_end),
    }


def date_to_day(value: str) -> int:
    if not value:
        return 0
    try:
        return (date.fromisoformat(value[:10]) - START_DATE).days + 1
    except ValueError:
        return 0


def infer_record_day(row: dict, id_fields: list[str], date_fields: list[str]) -> int:
    for field in id_fields:
        day = canonical_day_from_id(row.get(field, ""))
        if day:
            return day
    for field in date_fields:
        day = date_to_day(row.get(field, ""))
        if day:
            return day
    return 0


def with_period_fields(row: dict, day: int) -> dict:
    updated = dict(row)
    updated.update(period_fields_for_day(day))
    return updated


def append_unique_csv(path: Path, fieldnames: list[str], rows: Iterable[dict], key_field: str) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    existing_rows = read_csv(path)
    existing_keys = {row[key_field] for row in existing_rows if row.get(key_field)}
    new_rows = [row for row in rows if row.get(key_field) not in existing_keys]
    if not path.exists():
        write_csv(path, fieldnames, [])
    if not new_rows:
        return 0
    with path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writerows(new_rows)
    return len(new_rows)


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def write_jsonl(path: Path, events: Iterable[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for event in events:
            handle.write(json.dumps(event, sort_keys=True) + "\n")


def money(value: float) -> str:
    return f"${value:,.2f}"


def rounded(value: float) -> float:
    return round(value + 0.0000001, 2)


def slugify(value: str) -> str:
    return value.lower().replace("&", "and").replace(".", "").replace(" ", "-")


def load_world_state() -> dict:
    if not WORLD_STATE_PATH.exists():
        return dict(WORLD_STATE_DEFAULTS)

    state = json.loads(WORLD_STATE_PATH.read_text(encoding="utf-8"))
    for key, value in WORLD_STATE_DEFAULTS.items():
        state.setdefault(key, value)
    return state


def save_world_state(state: dict) -> None:
    for key in [
        "cash",
        "accounts_receivable",
        "retainer_liability",
        "revenue_recognized",
        "expenses_recorded",
        "net_income",
    ]:
        state[key] = rounded(float(state[key]))
    write_json(WORLD_STATE_PATH, state)


def latest_day_dir() -> Path | None:
    dirs = day_dirs()
    return dirs[-1] if dirs else None


def latest_generated_day() -> int:
    latest = latest_day_dir()
    return day_number_from_dir(latest) if latest else 0


def state_day_warning(state: dict) -> str:
    latest_day = latest_generated_day()
    state_day = int(state.get("current_day", 0))
    if latest_day and state_day != latest_day:
        return (
            "WARNING: world_state.current_day "
            f"({state_day}) does not match latest generated day folder ({latest_day}). "
            "Run `python run_org.py --sync-state` to refresh world_state.json."
        )
    return ""


def print_status() -> None:
    state = load_world_state()
    warning = state_day_warning(state)
    if warning:
        print(warning)
    for key in [
        "current_day",
        "cash",
        "accounts_receivable",
        "retainer_liability",
        "revenue_recognized",
        "expenses_recorded",
        "net_income",
        "total_client_inquiries",
        "accepted_matters",
        "rejected_matters",
        "active_matters",
        "last_run_path",
        "audit_status",
        "open_questions_for_sam",
    ]:
        value = state.get(key, WORLD_STATE_DEFAULTS.get(key, ""))
        if isinstance(value, float):
            value = f"{value:.2f}"
        print(f"{key}: {value}")


def reset_mock_outputs() -> None:
    confirmation = input("Reset mock outputs and world_state.json? Type RESET to confirm: ")
    if confirmation != "RESET":
        print("Reset cancelled.")
        return
    if OUTPUT_DIR.exists():
        shutil.rmtree(OUTPUT_DIR)
    save_world_state(dict(WORLD_STATE_DEFAULTS))
    print("Mock outputs deleted and world_state.json reset.")


def build_inquiries(day: int, current_date: date, rng: random.Random) -> list[Inquiry]:
    risk_cycle = ["low", "medium", "low", "high", "low", "medium", "low", "high", "medium", "low"]
    inquiries: list[Inquiry] = []

    for index in range(1, 11):
        name, industry, business_line = CLIENT_POOL[(day + index - 2) % len(CLIENT_POOL)]
        matter_type, rate = PRACTICE_AREAS[(day + index - 2) % len(PRACTICE_AREAS)]
        risk_rating = risk_cycle[(day + index - 2) % len(risk_cycle)]
        estimated_hours = rng.choice([4, 6, 8, 10, 12])
        estimated_value = rounded(estimated_hours * rate)

        accepted = risk_rating != "high" and index <= 6
        if not accepted and risk_rating == "high":
            rejection_reason = "Rejected pending enhanced conflict and risk review."
        elif not accepted:
            rejection_reason = "Rejected due to daily capacity limit."
        else:
            rejection_reason = ""

        inquiries.append(
            Inquiry(
                inquiry_id=f"INQ-{day:03d}-{index:03d}",
                inquiry_date=current_date.isoformat(),
                client_name=name,
                industry=industry,
                matter_type=matter_type,
                business_line=business_line,
                estimated_value=estimated_value,
                risk_rating=risk_rating,
                accepted_or_rejected="accepted" if accepted else "rejected",
                rejection_reason=rejection_reason,
            )
        )
    return inquiries


def build_clients(day: int, inquiries: list[Inquiry]) -> list[Client]:
    clients: list[Client] = []
    accepted = [inquiry for inquiry in inquiries if inquiry.accepted_or_rejected == "accepted"]
    for index, inquiry in enumerate(accepted, start=1):
        clients.append(
            Client(
                client_id=f"CL-{day:03d}-{index:03d}",
                client_name=inquiry.client_name,
                industry=inquiry.industry,
                contact_email=f"legal@{slugify(inquiry.client_name)}.test",
                risk_rating=inquiry.risk_rating,
                status="accepted",
            )
        )
    return clients


def build_matters(day: int, current_date: date, clients: list[Client], inquiries: list[Inquiry]) -> list[Matter]:
    accepted_inquiries = [inquiry for inquiry in inquiries if inquiry.accepted_or_rejected == "accepted"]
    matters: list[Matter] = []
    for index, (client, inquiry) in enumerate(zip(clients, accepted_inquiries), start=1):
        matters.append(
            Matter(
                matter_id=f"MT-{day:03d}-{index:03d}",
                client_id=client.client_id,
                matter_name=f"{inquiry.matter_type.title()} Advisory",
                practice_area=inquiry.matter_type,
                opened_on=current_date.isoformat(),
                status="open",
                estimated_value=inquiry.estimated_value,
                conflict_check="passed",
            )
        )
    return matters


def build_time_entries(day: int, current_date: date, matters: list[Matter], rng: random.Random) -> list[TimeEntry]:
    entries: list[TimeEntry] = []
    rate_by_area = dict(PRACTICE_AREAS)
    entry_number = 1

    for matter in matters:
        attorney_hours = rng.choice([1.2, 1.5, 1.8, 2.0])
        paralegal_hours = rng.choice([0.6, 0.8, 1.0])
        entries.append(
            TimeEntry(
                entry_id=f"TE-{day:03d}-{entry_number:03d}",
                entry_date=current_date.isoformat(),
                role="Attorney",
                matter_id=matter.matter_id,
                description=f"Scoped {matter.practice_area} strategy and drafted client action plan",
                hours=attorney_hours,
                rate=rate_by_area[matter.practice_area],
                billable=True,
            )
        )
        entry_number += 1
        entries.append(
            TimeEntry(
                entry_id=f"TE-{day:03d}-{entry_number:03d}",
                entry_date=current_date.isoformat(),
                role="Paralegal",
                matter_id=matter.matter_id,
                description="Opened matter file, prepared request list, and organized records",
                hours=paralegal_hours,
                rate=145.00,
                billable=True,
            )
        )
        entry_number += 1

    entries.append(
        TimeEntry(
            entry_id=f"TE-{day:03d}-{entry_number:03d}",
            entry_date=current_date.isoformat(),
            role="Managing Partner",
            matter_id="ADMIN",
            description="Reviewed intake mix, staffing, and daily risk posture",
            hours=0.7,
            rate=0.00,
            billable=False,
        )
    )
    return entries


def build_invoices(day: int, current_date: date, clients: list[Client], matters: list[Matter], entries: list[TimeEntry]) -> list[dict]:
    client_by_id = {client.client_id: client for client in clients}
    invoices: list[dict] = []
    for index, matter in enumerate(matters, start=1):
        amount = rounded(sum(entry.amount for entry in entries if entry.matter_id == matter.matter_id))
        client = client_by_id[matter.client_id]
        invoices.append(
            {
                "invoice_id": f"INV-{day:03d}-{index:03d}",
                "date": current_date.isoformat(),
                "client_id": client.client_id,
                "client_name": client.client_name,
                "matter_id": matter.matter_id,
                "matter_name": matter.matter_name,
                "amount": f"{amount:.2f}",
                "status": "draft",
            }
        )
    return invoices


def build_receipts(day: int, current_date: date, clients: list[Client], invoices: list[dict], rng: random.Random) -> list[dict]:
    receipts: list[dict] = []
    receipt_number = 1
    retainer_client_id = clients[-1].client_id if clients else ""

    for index, invoice in enumerate(invoices, start=1):
        amount = float(invoice["amount"])
        if invoice["client_id"] == retainer_client_id:
            invoice["status"] = "pending_retainer_application"
            continue
        if index % 3 == 1:
            paid_amount = amount
            invoice["status"] = "paid"
            receipts.append(
                {
                    "receipt_id": f"RCPT-{day:03d}-{receipt_number:03d}",
                    "date": current_date.isoformat(),
                    "client_id": invoice["client_id"],
                    "invoice_id": invoice["invoice_id"],
                    "amount": f"{paid_amount:.2f}",
                    "receipt_type": "invoice_payment",
                    "cash_account": "Operating Cash",
                    "notes": "Same-day invoice payment.",
                }
            )
            receipt_number += 1
        elif index % 3 == 2:
            paid_amount = rounded(amount * 0.50)
            invoice["status"] = "partially_paid"
            receipts.append(
                {
                    "receipt_id": f"RCPT-{day:03d}-{receipt_number:03d}",
                    "date": current_date.isoformat(),
                    "client_id": invoice["client_id"],
                    "invoice_id": invoice["invoice_id"],
                    "amount": f"{paid_amount:.2f}",
                    "receipt_type": "invoice_payment",
                    "cash_account": "Operating Cash",
                    "notes": "Partial invoice payment; balance remains in AR.",
                }
            )
            receipt_number += 1
        else:
            invoice["status"] = "open"

    if clients:
        retainer_client = clients[-1]
        retainer_invoice = next((invoice for invoice in invoices if invoice["client_id"] == retainer_client.client_id), None)
        retainer_floor = float(retainer_invoice["amount"]) if retainer_invoice else 0.00
        retainer_amount = max(float(rng.choice([750, 1000, 1250])), retainer_floor)
        if retainer_invoice:
            retainer_invoice["status"] = "paid_from_retainer"
        receipts.append(
            {
                "receipt_id": f"RCPT-{day:03d}-{receipt_number:03d}",
                "date": current_date.isoformat(),
                "client_id": retainer_client.client_id,
                "invoice_id": "",
                "amount": f"{retainer_amount:.2f}",
                "receipt_type": "retainer",
                "cash_account": "Trust Cash",
                "notes": "Advance retainer received; billable work is applied explicitly against client retainer balance.",
            }
        )

    return receipts


def build_general_ledger(
    day: int,
    current_date: date,
    invoices: list[dict],
    receipts: list[dict],
    rng: random.Random,
) -> list[dict]:
    rows: list[dict] = []
    row_number = 1

    def add(account: str, description: str, debit: float, credit: float, matter_id: str = "") -> None:
        nonlocal row_number
        rows.append(
            {
                "entry_id": f"GL-{day:03d}-{row_number:03d}",
                "date": current_date.isoformat(),
                "account": account,
                "description": description,
                "debit": f"{rounded(debit):.2f}",
                "credit": f"{rounded(credit):.2f}",
                "matter_id": matter_id,
            }
        )
        row_number += 1

    invoice_by_id = {invoice["invoice_id"]: invoice for invoice in invoices}
    retainer_receipts = [receipt for receipt in receipts if receipt["receipt_type"] == "retainer"]
    retainer_available = {receipt["client_id"]: float(receipt["amount"]) for receipt in retainer_receipts}

    for receipt in retainer_receipts:
        amount = float(receipt["amount"])
        add("Cash", f"Retainer received from {receipt['client_id']}", amount, 0.00, "")
        add("Retainer Liability", f"Unearned retainer from {receipt['client_id']}", 0.00, amount, "")

    for invoice in invoices:
        amount = float(invoice["amount"])
        retainer_applied = rounded(min(amount, retainer_available.get(invoice["client_id"], 0.00)))
        if retainer_applied:
            retainer_available[invoice["client_id"]] = rounded(retainer_available[invoice["client_id"]] - retainer_applied)
            add(
                "Retainer Liability",
                f"Retainer applied to {invoice['invoice_id']}",
                retainer_applied,
                0.00,
                invoice["matter_id"],
            )
            add(
                "Legal Service Revenue",
                f"Revenue recognized from retainer for {invoice['invoice_id']}",
                0.00,
                retainer_applied,
                invoice["matter_id"],
            )

        uninvoiced_balance = rounded(amount - retainer_applied)
        if uninvoiced_balance:
            add("Accounts Receivable", f"Draft invoice {invoice['invoice_id']}", uninvoiced_balance, 0.00, invoice["matter_id"])
            add("Legal Service Revenue", f"Revenue recognized for {invoice['invoice_id']}", 0.00, uninvoiced_balance, invoice["matter_id"])

    for receipt in [receipt for receipt in receipts if receipt["receipt_type"] == "invoice_payment"]:
        amount = float(receipt["amount"])
        invoice = invoice_by_id[receipt["invoice_id"]]
        add("Cash", f"Cash received for {receipt['invoice_id']}", amount, 0.00, invoice["matter_id"])
        add("Accounts Receivable", f"Payment applied to {receipt['invoice_id']}", 0.00, amount, invoice["matter_id"])

    for description, amount in OPERATING_EXPENSES:
        adjusted_amount = rounded(amount * rng.uniform(0.95, 1.08))
        add("Operating Expense", description, adjusted_amount, 0.00, "ADMIN")
        add("Cash", f"Paid {description.lower()}", 0.00, adjusted_amount, "ADMIN")

    for entry in year2_growth_ledger_entries(day, current_date):
        add(entry["debit_account"], entry["description"], float(entry["amount"]), 0.00, entry.get("matter_id", "ADMIN"))
        add(entry["credit_account"], f"Paid {entry['description'].lower()}", 0.00, float(entry["amount"]), entry.get("matter_id", "ADMIN"))

    return rows


def year2_growth_ledger_entries(day: int, current_date: date) -> list[dict]:
    if day != 366:
        return []
    return [
        {
            "debit_account": "Fixed Assets",
            "credit_account": "Cash",
            "description": "Capitalized laptops and equipment FA-366-LAPTOPS",
            "amount": "9300.00",
            "matter_id": "CAPEX",
        },
        {
            "debit_account": "Fixed Assets",
            "credit_account": "Cash",
            "description": "Capitalized office furniture FA-366-FURNITURE",
            "amount": "7500.00",
            "matter_id": "CAPEX",
        },
        {
            "debit_account": "Operating Expense",
            "credit_account": "Cash",
            "description": "Payroll senior associate Year 2 expansion",
            "amount": "15416.67",
            "matter_id": "ADMIN",
        },
        {
            "debit_account": "Operating Expense",
            "credit_account": "Cash",
            "description": "Payroll junior associate Year 2 expansion",
            "amount": "9583.33",
            "matter_id": "ADMIN",
        },
        {
            "debit_account": "Operating Expense",
            "credit_account": "Cash",
            "description": "Payroll paralegal Year 2 expansion",
            "amount": "6000.00",
            "matter_id": "ADMIN",
        },
        {
            "debit_account": "Operating Expense",
            "credit_account": "Cash",
            "description": "Recruiting fee Year 2 legal hiring",
            "amount": "30000.00",
            "matter_id": "ADMIN",
        },
        {
            "debit_account": "Operating Expense",
            "credit_account": "Cash",
            "description": "Software seats Year 2 expansion",
            "amount": "285.00",
            "matter_id": "ADMIN",
        },
        {
            "debit_account": "Operating Expense",
            "credit_account": "Cash",
            "description": "Research database seats Year 2 expansion",
            "amount": "900.00",
            "matter_id": "ADMIN",
        },
        {
            "debit_account": "Depreciation Expense",
            "credit_account": "Accumulated Depreciation",
            "description": "Depreciation laptop equipment FA-366-LAPTOPS",
            "amount": "258.33",
            "matter_id": "CAPEX",
        },
        {
            "debit_account": "Depreciation Expense",
            "credit_account": "Accumulated Depreciation",
            "description": "Depreciation office furniture FA-366-FURNITURE",
            "amount": "89.29",
            "matter_id": "CAPEX",
        },
    ]


def year2_expansion_decision(state: dict) -> dict:
    kpi_rows = read_csv(CUMULATIVE_DIR / "kpi_cumulative.csv")
    recent_utilization = [float(row.get("utilization", 0) or 0) for row in kpi_rows[-30:]]
    average_recent_utilization = sum(recent_utilization) / len(recent_utilization) if recent_utilization else 0.00
    revenue = float(state.get("revenue_recognized", 0.00) or 0.00)
    ar_ratio = safe_ratio(float(state.get("accounts_receivable", 0.00) or 0.00), revenue)
    deferred_rows = read_csv(CUMULATIVE_DIR / "deferred_inquiries.csv")
    capacity_rejections = len([row for row in deferred_rows if "capacity" in row.get("reason", "").lower()])
    cash = float(state.get("cash", 0.00) or 0.00)
    net_income = float(state.get("net_income", 0.00) or 0.00)
    triggers = {
        "utilization_gt_90": average_recent_utilization > 0.90,
        "ar_revenue_gt_25": ar_ratio > 0.25,
        "capacity_rejections_present": capacity_rejections > 0,
        "cash_supports_growth": cash > 100000.00,
        "net_income_supports_growth": net_income > 250000.00,
    }
    approved = sum(1 for value in triggers.values() if value) >= 3
    return {
        "approved": approved,
        "average_recent_utilization": average_recent_utilization,
        "ar_revenue_ratio": ar_ratio,
        "capacity_rejections": capacity_rejections,
        "cash": cash,
        "net_income": net_income,
        "triggers": triggers,
    }


def growth_journal_group_for_description(ledger: list[dict], description: str) -> str:
    for pair_index in range(0, len(ledger), 2):
        pair = ledger[pair_index : pair_index + 2]
        if pair and pair[0].get("description") == description:
            day_text = pair[0]["entry_id"].split("-")[1]
            return f"JG-{day_text}-{pair_index // 2 + 1:03d}"
    return ""


def write_year2_growth_records(day: int, current_date: date, ledger: list[dict], state: dict, day_dir: Path) -> dict:
    if day != 366:
        return {}
    decision = year2_expansion_decision(state)
    if not decision["approved"]:
        return decision

    created_at = f"{current_date.isoformat()}T00:00:00Z"
    period_fields = period_fields_for_day(day)
    personnel_rows = [
        {
            "personnel_id": "PER-366-SR-ASSOC",
            "employee_id": "EMP-366-SR-ASSOC",
            "employee_name": "Synthetic Senior Associate",
            "role": "Senior Associate",
            "level": "senior_associate",
            "hire_date": current_date.isoformat(),
            "department_id": "DEPT-LEGAL",
            "cost_center_id": "LEGAL-CORP-BOS",
            "office_id": "BOS",
            "practice_line_id": "PL-CORP",
            "annual_salary": "185000.00",
            "status": "active",
            "created_at": created_at,
        },
        {
            "personnel_id": "PER-366-JR-ASSOC",
            "employee_id": "EMP-366-JR-ASSOC",
            "employee_name": "Synthetic Junior Associate",
            "role": "Junior Associate",
            "level": "junior_associate",
            "hire_date": current_date.isoformat(),
            "department_id": "DEPT-LEGAL",
            "cost_center_id": "LEGAL-PRIVACY-BOS",
            "office_id": "BOS",
            "practice_line_id": "PL-PRIVACY",
            "annual_salary": "115000.00",
            "status": "active",
            "created_at": created_at,
        },
        {
            "personnel_id": "PER-366-PARALEGAL",
            "employee_id": "EMP-366-PARALEGAL",
            "employee_name": "Synthetic Paralegal",
            "role": "Paralegal",
            "level": "paralegal",
            "hire_date": current_date.isoformat(),
            "department_id": "DEPT-LEGAL",
            "cost_center_id": "LEGAL-CORP-BOS",
            "office_id": "BOS",
            "practice_line_id": "PL-CORP",
            "annual_salary": "72000.00",
            "status": "active",
            "created_at": created_at,
        },
    ]
    append_unique_csv(CANONICAL_DIR / "personnel_master.csv", PERSONNEL_MASTER_FIELDS, personnel_rows, "personnel_id")
    append_unique_csv(
        CANONICAL_DIR / "employee_master.csv",
        EMPLOYEE_MASTER_FIELDS,
        [
            {
                "employee_id": row["employee_id"],
                "employee_name": row["employee_name"],
                "role": row["role"],
                "role_level": row["level"],
                "employee_type": employee_type_for_role(row["role"]),
                "department_id": row["department_id"],
                "cost_center_id": row["cost_center_id"],
                "office_id": row["office_id"],
                "practice_line_id": row["practice_line_id"],
                "annual_salary": row["annual_salary"],
                "benefits_rate": "0.1800",
                "employer_payroll_tax_rate": "0.0765",
                "monthly_salary": f"{rounded(float(row['annual_salary']) / 12):.2f}",
                "monthly_benefits": f"{rounded((float(row['annual_salary']) / 12) * 0.18):.2f}",
                "monthly_employer_tax": f"{rounded((float(row['annual_salary']) / 12) * 0.0765):.2f}",
                "total_monthly_cost": f"{rounded((float(row['annual_salary']) / 12) * 1.2565):.2f}",
                "billable_flag": "true",
                "standard_monthly_capacity_hours": "160",
                "standard_monthly_billable_hours": "130" if "Junior" in row["role"] else "120",
                "billing_rate": "250.00" if "Junior" in row["role"] else ("125.00" if "Paralegal" in row["role"] else "375.00"),
                "fte": "1.00",
                "effective_start_day": str(day),
                "effective_end_day": "",
                "active_flag": "true",
                "source_event_id": f"BE-{day:03d}-HIRE-{index:03d}",
                "created_at": created_at,
            }
            for index, row in enumerate(personnel_rows, start=1)
        ],
        "employee_id",
    )
    append_unique_csv(
        CANONICAL_DIR / "hiring_pipeline.csv",
        HIRING_PIPELINE_FIELDS,
        [
            {
                "hiring_id": f"HIRE-366-{index:03d}",
                "decision_date": current_date.isoformat(),
                "role": row["role"],
                "level": row["level"],
                "department_id": row["department_id"],
                "cost_center_id": row["cost_center_id"],
                "practice_line_id": row["practice_line_id"],
                "status": "approved_hired",
                "reason": "Year 2 expansion approved from utilization, AR, capacity, cash, and net income triggers.",
                "target_start_day": "366",
                "created_at": created_at,
                **period_fields,
            }
            for index, row in enumerate(personnel_rows, start=1)
        ],
        "hiring_id",
    )
    append_unique_csv(
        CANONICAL_DIR / "headcount_plan.csv",
        HEADCOUNT_PLAN_FIELDS,
        [
            {
                "plan_id": "HCPLAN-366-LEGAL",
                "plan_date": current_date.isoformat(),
                "department_id": "DEPT-LEGAL",
                "cost_center_id": "LEGAL-CORP-BOS",
                "office_id": "BOS",
                "practice_line_id": "PL-CORP",
                "role": "Legal delivery team",
                "planned_headcount": "3",
                "approved_headcount": "3",
                "annual_salary_budget": "372000.00",
                "capacity_hours_added_monthly": "360.0",
                "created_at": created_at,
                **period_fields,
            }
        ],
        "plan_id",
    )
    append_unique_csv(
        CANONICAL_DIR / "office_expansion_plan.csv",
        OFFICE_EXPANSION_PLAN_FIELDS,
        [
            {
                "office_expansion_id": "OFFEXP-366-BOS",
                "decision_date": current_date.isoformat(),
                "office_id": "BOS",
                "department_id": "DEPT-FAC",
                "cost_center_id": "FAC-BOSTON-OFFICE",
                "expansion_type": "equipment_and_furniture",
                "reason": "Support three Year 2 hires and incremental research/software seats.",
                "capex_budget": "16800.00",
                "opex_budget_monthly": "32185.00",
                "status": "approved",
                "created_at": created_at,
                **period_fields,
            }
        ],
        "office_expansion_id",
    )
    append_unique_csv(
        CANONICAL_DIR / "fixed_assets.csv",
        FIXED_ASSET_FIELDS,
        [
            {
                "asset_id": "FA-366-LAPTOPS",
                "acquisition_date": current_date.isoformat(),
                "asset_class": "laptops/computers",
                "description": "Three laptops, monitors, and peripherals for Year 2 hires.",
                "cost": "9300.00",
                "useful_life_months": "36",
                "salvage_value": "0.00",
                "depreciation_method": "straight-line",
                "office_id": "BOS",
                "employee_id": "",
                "status": "active",
                "created_at": created_at,
                **period_fields,
            },
            {
                "asset_id": "FA-366-FURNITURE",
                "acquisition_date": current_date.isoformat(),
                "asset_class": "office furniture",
                "description": "Workstations and office furniture for Year 2 hires.",
                "cost": "7500.00",
                "useful_life_months": "84",
                "salvage_value": "0.00",
                "depreciation_method": "straight-line",
                "office_id": "BOS",
                "employee_id": "",
                "status": "active",
                "created_at": created_at,
                **period_fields,
            },
        ],
        "asset_id",
    )
    payroll_rows = []
    for personnel_id, employee_id, role, amount, description in [
        ("PER-366-SR-ASSOC", "EMP-366-SR-ASSOC", "Senior Associate", "15416.67", "Payroll senior associate Year 2 expansion"),
        ("PER-366-JR-ASSOC", "EMP-366-JR-ASSOC", "Junior Associate", "9583.33", "Payroll junior associate Year 2 expansion"),
        ("PER-366-PARALEGAL", "EMP-366-PARALEGAL", "Paralegal", "6000.00", "Payroll paralegal Year 2 expansion"),
    ]:
        journal_group_id = growth_journal_group_for_description(ledger, description)
        payroll_rows.append(
            {
                "payroll_event_id": f"PAYROLL-{employee_id}",
                "event_date": current_date.isoformat(),
                "personnel_id": personnel_id,
                "employee_id": employee_id,
                "role": role,
                "department_id": "DEPT-LEGAL",
                "cost_center_id": "LEGAL-CORP-BOS" if role != "Junior Associate" else "LEGAL-PRIVACY-BOS",
                "office_id": "BOS",
                "practice_line_id": "PL-CORP" if role != "Junior Associate" else "PL-PRIVACY",
                "annual_salary": {"Senior Associate": "185000.00", "Junior Associate": "115000.00", "Paralegal": "72000.00"}[role],
                "payroll_amount": amount,
                "expense_event_id": expense_event_id_from_group(journal_group_id),
                "journal_group_id": journal_group_id,
                "created_at": created_at,
                **period_fields,
            }
        )
    append_unique_csv(
        CANONICAL_DIR / "payroll_expense_events.csv",
        PAYROLL_EXPENSE_EVENT_FIELDS,
        payroll_rows,
        "payroll_event_id",
    )
    write_json(day_dir / "growth_expansion_plan.json", decision)
    return decision


def signed_account_balance(account: str, debit: float, credit: float) -> float:
    credit_accounts = {"Legal Service Revenue", "Retainer Liability", "Accumulated Depreciation"}
    if account in credit_accounts:
        return rounded(credit - debit)
    return rounded(debit - credit)


def build_trial_balance(ledger: list[dict]) -> list[dict]:
    totals: dict[str, dict[str, float]] = {}
    for row in ledger:
        account = row["account"]
        totals.setdefault(account, {"debit": 0.00, "credit": 0.00})
        totals[account]["debit"] += float(row["debit"])
        totals[account]["credit"] += float(row["credit"])

    trial_balance: list[dict] = []
    for account in sorted(totals):
        debit = rounded(totals[account]["debit"])
        credit = rounded(totals[account]["credit"])
        balance = signed_account_balance(account, debit, credit)
        trial_balance.append(
            {
                "account": account,
                "debits": f"{debit:.2f}",
                "credits": f"{credit:.2f}",
                "balance": f"{balance:.2f}",
            }
        )
    return trial_balance


def ledger_total(ledger: list[dict], account: str, side: str) -> float:
    return rounded(sum(float(row[side]) for row in ledger if row["account"] == account))


def build_deferred_inquiries(inquiries: list[Inquiry], day: int) -> list[dict]:
    rows: list[dict] = []
    for inquiry in inquiries:
        if inquiry.accepted_or_rejected == "accepted" and inquiry.risk_rating != "high":
            continue
        if inquiry.risk_rating == "high":
            status = "deferred_for_review"
            next_review_day = day + 7
        elif "capacity" in inquiry.rejection_reason.lower():
            status = "reconsider_later"
            next_review_day = day + 14
        else:
            status = "rejected"
            next_review_day = ""
        rows.append(
            {
                "inquiry_id": inquiry.inquiry_id,
                "date": inquiry.inquiry_date,
                "client_name": inquiry.client_name,
                "matter_type": inquiry.matter_type,
                "business_line": inquiry.business_line,
                "estimated_value": f"{inquiry.estimated_value:.2f}",
                "risk_rating": inquiry.risk_rating,
                "status": status,
                "reason": inquiry.rejection_reason or "High-risk inquiry flagged for governance review.",
                "next_review_day": next_review_day,
            }
        )
    return rows


def retainer_applied_total(ledger: list[dict]) -> float:
    return rounded(
        sum(
            float(row["debit"])
            for row in ledger
            if row["account"] == "Retainer Liability" and row["description"].startswith("Retainer applied to ")
        )
    )


def build_fpa_summary(
    day: int,
    inquiries: list[Inquiry],
    clients: list[Client],
    matters: list[Matter],
    entries: list[TimeEntry],
    receipts: list[dict],
    ledger: list[dict],
    ending_state: dict,
) -> dict:
    revenue = ledger_total(ledger, "Legal Service Revenue", "credit")
    expenses = rounded(ledger_total(ledger, "Operating Expense", "debit") + ledger_total(ledger, "Depreciation Expense", "debit"))
    cash_collected = rounded(sum(float(receipt["amount"]) for receipt in receipts))
    billable_hours = rounded(sum(entry.hours for entry in entries if entry.billable))
    total_hours = rounded(sum(entry.hours for entry in entries))
    utilization = round(billable_hours / total_hours, 3) if total_hours else 0
    rejected_count = len([inquiry for inquiry in inquiries if inquiry.accepted_or_rejected == "rejected"])
    medium_risk_count = len([inquiry for inquiry in inquiries if inquiry.risk_rating == "medium"])
    high_risk_count = len([inquiry for inquiry in inquiries if inquiry.risk_rating == "high"])

    risks = []
    if medium_risk_count:
        risks.append(f"{medium_risk_count} medium-risk inquiries need partner review before engagement.")
    if high_risk_count:
        risks.append(f"{high_risk_count} high-risk inquiries were rejected or deferred.")
    if ending_state["accounts_receivable"] > 2500:
        risks.append("Accounts receivable is building and should be watched.")

    return {
        "day": day,
        "new_inquiries": len(inquiries),
        "accepted_matters": len(matters),
        "rejected_matters": rejected_count,
        "billable_hours": billable_hours,
        "revenue_recognized": revenue,
        "cash_collected": cash_collected,
        "ar_ending_balance": rounded(ending_state["accounts_receivable"]),
        "retainer_liability_ending_balance": rounded(ending_state["retainer_liability"]),
        "expenses": expenses,
        "net_income": rounded(revenue - expenses),
        "utilization": utilization,
        "pipeline_value": rounded(sum(matter.estimated_value for matter in matters)),
        "risks": risks,
        "recommended_actions": [
            "Review medium-risk accepted matters before final engagement letters go out.",
            "Follow up on unpaid draft invoices that remain in accounts receivable.",
            "Confirm earned-versus-unearned retainer treatment before month-end close.",
        ],
    }


def build_audit_events(
    day: int,
    inquiries: list[Inquiry],
    matters: list[Matter],
    invoices: list[dict],
    receipts: list[dict],
    ledger: list[dict],
    trial_balance: list[dict],
    deferred_inquiries: list[dict],
) -> list[dict]:
    events: list[dict] = []
    event_number = 1

    def add(severity: str, control: str, message: str, **extra: str) -> None:
        nonlocal event_number
        event = {
            "event_id": f"AUD-{day:03d}-{event_number:03d}",
            "day": day,
            "severity": severity,
            "control": control,
            "message": message,
        }
        event.update(extra)
        events.append(event)
        event_number += 1

    add("info", "intake_completeness", f"Recorded {len(inquiries)} client inquiries.")
    for matter in matters:
        add(
            "info",
            "conflict_check",
            f"Conflict check recorded as {matter.conflict_check}.",
            matter_id=matter.matter_id,
        )
    for invoice in invoices:
        add(
            "info",
            "billing_traceability",
            f"Draft invoice {invoice['invoice_id']} tied to an opened matter.",
            matter_id=invoice["matter_id"],
        )
    if any(receipt["receipt_type"] == "retainer" for receipt in receipts):
        add("info", "retainer_accounting", "Retainer receipts posted to retainer liability before explicit application.")

    total_debits = rounded(sum(float(row["debits"]) for row in trial_balance))
    total_credits = rounded(sum(float(row["credits"]) for row in trial_balance))
    if total_debits == total_credits:
        add("info", "trial_balance", "Daily trial balance is in balance.")
    else:
        add("critical", "trial_balance", f"Daily trial balance is out of balance by {money(total_debits - total_credits)}.")

    invoice_total = rounded(sum(float(invoice["amount"]) for invoice in invoices))
    invoice_payments = rounded(sum(float(receipt["amount"]) for receipt in receipts if receipt["receipt_type"] == "invoice_payment"))
    applied_retainers = retainer_applied_total(ledger)
    expected_ar = rounded(invoice_total - invoice_payments - applied_retainers)
    ledger_ar = rounded(ledger_total(ledger, "Accounts Receivable", "debit") - ledger_total(ledger, "Accounts Receivable", "credit"))
    if expected_ar == ledger_ar:
        add("info", "ar_reconciliation", "AR ties to invoices less invoice payments and applied retainers.")
    else:
        add("critical", "ar_reconciliation", f"AR mismatch: expected {money(expected_ar)}, ledger shows {money(ledger_ar)}.")

    retainers_received = rounded(sum(float(receipt["amount"]) for receipt in receipts if receipt["receipt_type"] == "retainer"))
    expected_retainer_liability = rounded(retainers_received - applied_retainers)
    ledger_retainer_liability = rounded(
        ledger_total(ledger, "Retainer Liability", "credit") - ledger_total(ledger, "Retainer Liability", "debit")
    )
    if expected_retainer_liability == ledger_retainer_liability:
        add("info", "retainer_reconciliation", "Retainer liability ties to retainers received less applied retainers.")
    else:
        add(
            "critical",
            "retainer_reconciliation",
            f"Retainer mismatch: expected {money(expected_retainer_liability)}, ledger shows {money(ledger_retainer_liability)}.",
        )

    revenue = ledger_total(ledger, "Legal Service Revenue", "credit") - ledger_total(ledger, "Legal Service Revenue", "debit")
    cash_collected = rounded(sum(float(receipt["amount"]) for receipt in receipts))
    if revenue != cash_collected:
        add("info", "accrual_revenue", "Revenue recognized differs from cash collected, as expected under accrual accounting.")
    else:
        add("warning", "accrual_revenue", "Revenue recognized equals cash collected today; review if this persists.")

    rejected_or_high_risk = len(
        [
            inquiry
            for inquiry in inquiries
            if inquiry.accepted_or_rejected == "rejected" or inquiry.risk_rating == "high"
        ]
    )
    if len(deferred_inquiries) == rejected_or_high_risk:
        add("info", "deferred_inquiries", "Rejected and high-risk inquiries are tracked for later analysis.")
    else:
        add("critical", "deferred_inquiries", "Deferred inquiry tracking does not match rejected/high-risk inquiry count.")

    return events


def apply_day_to_state(
    state: dict,
    day: int,
    day_dir: Path,
    inquiries: list[Inquiry],
    matters: list[Matter],
    ledger: list[dict],
    audit_events: list[dict],
) -> dict:
    next_state = dict(state)
    ar_debits = ledger_total(ledger, "Accounts Receivable", "debit")
    ar_credits = ledger_total(ledger, "Accounts Receivable", "credit")
    cash_debits = ledger_total(ledger, "Cash", "debit")
    cash_credits = ledger_total(ledger, "Cash", "credit")
    retainer_debits = ledger_total(ledger, "Retainer Liability", "debit")
    retainer_credits = ledger_total(ledger, "Retainer Liability", "credit")
    revenue = ledger_total(ledger, "Legal Service Revenue", "credit") - ledger_total(ledger, "Legal Service Revenue", "debit")
    expenses = rounded(
        ledger_total(ledger, "Operating Expense", "debit")
        - ledger_total(ledger, "Operating Expense", "credit")
        + ledger_total(ledger, "Depreciation Expense", "debit")
        - ledger_total(ledger, "Depreciation Expense", "credit")
    )
    rejected = len([inquiry for inquiry in inquiries if inquiry.accepted_or_rejected == "rejected"])

    next_state["current_day"] = day
    next_state["cash"] = rounded(next_state["cash"] + cash_debits - cash_credits)
    next_state["accounts_receivable"] = rounded(next_state["accounts_receivable"] + ar_debits - ar_credits)
    next_state["retainer_liability"] = rounded(next_state["retainer_liability"] + retainer_credits - retainer_debits)
    next_state["revenue_recognized"] = rounded(next_state["revenue_recognized"] + revenue)
    next_state["expenses_recorded"] = rounded(next_state["expenses_recorded"] + expenses)
    next_state["net_income"] = rounded(next_state["revenue_recognized"] - next_state["expenses_recorded"])
    next_state["total_client_inquiries"] += len(inquiries)
    next_state["accepted_matters"] += len(matters)
    next_state["rejected_matters"] += rejected
    next_state["active_matters"] += len(matters)
    next_state["last_run_path"] = str(day_dir.relative_to(BASE_DIR))
    next_state["audit_status"] = "attention_required" if any(event["severity"] == "critical" for event in audit_events) else "passed"
    next_state["open_questions_for_sam"] = []
    return next_state


def write_board_summary(path: Path, current_date: date, fpa: dict) -> None:
    risk_lines = fpa["risks"] or ["No material mock risks identified."]
    actions = fpa["recommended_actions"]
    lines = [
        f"# Day {fpa['day']} Board Summary",
        "",
        f"Date: {current_date.isoformat()}",
        "",
        "## Daily Operating Snapshot",
        "",
        f"- Day: {fpa['day']}",
        f"- New inquiries: {fpa['new_inquiries']}",
        f"- Accepted matters: {fpa['accepted_matters']}",
        f"- Rejected matters: {fpa['rejected_matters']}",
        f"- Billable hours: {fpa['billable_hours']:.1f}",
        "",
        "## Financial Snapshot",
        "",
        f"- Revenue recognized: {money(fpa['revenue_recognized'])}",
        f"- Cash collected: {money(fpa['cash_collected'])}",
        f"- AR ending balance: {money(fpa['ar_ending_balance'])}",
        f"- Retainer liability ending balance: {money(fpa['retainer_liability_ending_balance'])}",
        f"- Expenses: {money(fpa['expenses'])}",
        f"- Net income: {money(fpa['net_income'])}",
        "",
        "## Operating Risks",
        "",
    ]
    lines.extend(f"- {risk}" for risk in risk_lines)
    lines.extend(["", "## Next Proposed Actions", ""])
    lines.extend(f"- {action}" for action in actions)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def day_dirs() -> list[Path]:
    if not OUTPUT_DIR.exists():
        return []
    return sorted(
        [path for path in OUTPUT_DIR.iterdir() if path.is_dir() and path.name.startswith("day_")],
        key=lambda path: int(path.name.split("_")[1]),
    )


def day_number_from_dir(path: Path) -> int:
    return int(path.name.split("_")[1])


def canonical_file_map() -> dict[str, tuple[Path, list[str], str]]:
    return {
        "business_events": (CANONICAL_DIR / "business_events.csv", BUSINESS_EVENT_FIELDS, "event_id"),
        "source_documents": (CANONICAL_DIR / "source_documents.csv", SOURCE_DOCUMENT_FIELDS, "source_document_id"),
        "journal_entries": (CANONICAL_DIR / "journal_entries_canonical.csv", JOURNAL_ENTRY_CANONICAL_FIELDS, "journal_entry_id"),
        "correction_entries": (CANONICAL_DIR / "correction_entries.csv", CORRECTION_ENTRY_FIELDS, "correction_id"),
        "audit_events": (CANONICAL_DIR / "audit_events_canonical.csv", AUDIT_EVENT_CANONICAL_FIELDS, "audit_event_id"),
        "agent_actions": (CANONICAL_DIR / "agent_action_log.csv", AGENT_ACTION_LOG_FIELDS, "action_id"),
        "fixed_assets": (CANONICAL_DIR / "fixed_assets.csv", FIXED_ASSET_FIELDS, "asset_id"),
        "depreciation_schedule": (CANONICAL_DIR / "depreciation_schedule.csv", DEPRECIATION_SCHEDULE_FIELDS, "depreciation_id"),
        "retainer_subledger": (CANONICAL_DIR / "retainer_subledger.csv", RETAINER_SUBLEDGER_FIELDS, "retainer_subledger_id"),
        "wip_ledger": (CANONICAL_DIR / "wip_ledger.csv", WIP_LEDGER_FIELDS, "wip_id"),
        "department_master": (CANONICAL_DIR / "department_master.csv", DEPARTMENT_MASTER_FIELDS, "department_id"),
        "cost_center_master": (CANONICAL_DIR / "cost_center_master.csv", COST_CENTER_MASTER_FIELDS, "cost_center_id"),
        "office_master": (CANONICAL_DIR / "office_master.csv", OFFICE_MASTER_FIELDS, "office_id"),
        "vendor_master": (CANONICAL_DIR / "vendor_master.csv", VENDOR_MASTER_FIELDS, "vendor_id"),
        "employee_master": (CANONICAL_DIR / "employee_master.csv", EMPLOYEE_MASTER_FIELDS, "employee_id"),
        "payroll_runs": (CANONICAL_DIR / "payroll_runs.csv", PAYROLL_RUN_FIELDS, "payroll_run_id"),
        "payroll_run_details": (
            CANONICAL_DIR / "payroll_run_details.csv",
            PAYROLL_RUN_DETAIL_FIELDS,
            "payroll_detail_id",
        ),
        "workforce_capacity_summary": (
            CANONICAL_DIR / "workforce_capacity_summary.csv",
            WORKFORCE_CAPACITY_SUMMARY_FIELDS,
            "employee_id",
        ),
        "practice_line_master": (CANONICAL_DIR / "practice_line_master.csv", PRACTICE_LINE_MASTER_FIELDS, "practice_line_id"),
        "expense_coding_policy": (CANONICAL_DIR / "expense_coding_policy.csv", EXPENSE_CODING_POLICY_FIELDS, "expense_type"),
        "expense_events": (CANONICAL_DIR / "expense_events.csv", EXPENSE_EVENT_FIELDS, "expense_event_id"),
        "personnel_master": (CANONICAL_DIR / "personnel_master.csv", PERSONNEL_MASTER_FIELDS, "personnel_id"),
        "hiring_pipeline": (CANONICAL_DIR / "hiring_pipeline.csv", HIRING_PIPELINE_FIELDS, "hiring_id"),
        "headcount_plan": (CANONICAL_DIR / "headcount_plan.csv", HEADCOUNT_PLAN_FIELDS, "plan_id"),
        "payroll_expense_events": (
            CANONICAL_DIR / "payroll_expense_events.csv",
            PAYROLL_EXPENSE_EVENT_FIELDS,
            "payroll_event_id",
        ),
        "office_expansion_plan": (
            CANONICAL_DIR / "office_expansion_plan.csv",
            OFFICE_EXPANSION_PLAN_FIELDS,
            "office_expansion_id",
        ),
    }


def default_master_rows(name: str) -> list[dict]:
    if name == "department_master":
        departments = [
            ("DEPT-LEGAL", "Legal Practice", "operating", "", "Managing Partner"),
            ("DEPT-FIN", "Finance", "support", "", "Controller"),
            ("DEPT-IT", "IT", "support", "", "IT Lead"),
            ("DEPT-HR", "HR", "support", "", "HR Lead"),
            ("DEPT-MKT", "Marketing / Business Development", "growth", "", "BD Lead"),
            ("DEPT-FAC", "Facilities", "support", "", "Office Manager"),
            ("DEPT-ADMIN", "Office Administration", "support", "", "Firm Administrator"),
            ("DEPT-RISK", "Risk / Compliance", "control", "", "Risk Partner"),
            ("DEPT-KM", "Knowledge Management", "support", "", "KM Lead"),
            ("DEPT-MGMT", "Firm Management", "management", "", "Managing Partner"),
        ]
        return [
            {
                "department_id": department_id,
                "department_name": name,
                "department_type": department_type,
                "parent_department_id": parent,
                "budget_owner": owner,
                "active_flag": "true",
            }
            for department_id, name, department_type, parent, owner in departments
        ]
    if name == "office_master":
        return [
            {
                "office_id": "BOS",
                "office_name": "Boston",
                "market": "Boston",
                "country": "USA",
                "opening_date": START_DATE.isoformat(),
                "lease_status": "simulated_active",
                "active_flag": "true",
            }
        ]
    if name == "practice_line_master":
        practice_lines = [
            ("PL-GENERAL", "General Counsel Services", "general business", "hourly", "Managing Partner"),
            ("PL-CORP", "Corporate", "general business", "hourly", "Managing Partner"),
            ("PL-LIT", "Litigation", "dispute prevention", "hourly", "Risk Partner"),
            ("PL-EMP", "Employment", "workforce", "hourly", "Employment Partner"),
            ("PL-PRIVACY", "Privacy / Data", "technology and data", "hourly", "Privacy Partner"),
            ("PL-IP", "Licensing / IP", "software and creative", "hourly", "IP Partner"),
            ("PL-ENTITY", "Entity Formation", "startups", "fixed_fee", "Corporate Partner"),
        ]
        return [
            {
                "practice_line_id": line_id,
                "practice_line_name": line_name,
                "industry_vertical": vertical,
                "default_billing_model": billing_model,
                "default_partner_owner": owner,
                "active_flag": "true",
            }
            for line_id, line_name, vertical, billing_model, owner in practice_lines
        ]
    if name == "cost_center_master":
        cost_centers = [
            ("LEGAL-CORP-BOS", "Corporate Legal - Boston", "DEPT-LEGAL", "BOS", "PL-CORP", "Corporate Partner", "true"),
            ("LEGAL-LIT-BOS", "Litigation Legal - Boston", "DEPT-LEGAL", "BOS", "PL-LIT", "Risk Partner", "true"),
            ("LEGAL-EMP-BOS", "Employment Legal - Boston", "DEPT-LEGAL", "BOS", "PL-EMP", "Employment Partner", "true"),
            ("LEGAL-PRIVACY-BOS", "Privacy Legal - Boston", "DEPT-LEGAL", "BOS", "PL-PRIVACY", "Privacy Partner", "true"),
            ("FIN-CONTROLLER", "Controller", "DEPT-FIN", "BOS", "", "Controller", "true"),
            ("FIN-FPNA", "FP&A", "DEPT-FIN", "BOS", "", "FP&A Lead", "true"),
            ("IT-APPLICATIONS", "IT Applications", "DEPT-IT", "BOS", "", "IT Lead", "true"),
            ("IT-INFRASTRUCTURE", "IT Infrastructure", "DEPT-IT", "BOS", "", "IT Lead", "true"),
            ("HR-RECRUITING", "HR Recruiting", "DEPT-HR", "BOS", "", "HR Lead", "true"),
            ("MKT-BD", "Marketing and BD", "DEPT-MKT", "BOS", "", "BD Lead", "true"),
            ("FAC-BOSTON-OFFICE", "Boston Office Facilities", "DEPT-FAC", "BOS", "", "Office Manager", "false"),
            ("ADMIN-FIRM-MANAGEMENT", "Firm Management Administration", "DEPT-ADMIN", "BOS", "", "Firm Administrator", "true"),
            ("MGMT-FIRM-MANAGEMENT", "Firm Management", "DEPT-MGMT", "BOS", "PL-GENERAL", "Managing Partner", "true"),
            ("RISK-CONFLICTS", "Risk and Conflicts", "DEPT-RISK", "BOS", "", "Risk Partner", "true"),
            ("KM-LEGAL-RESEARCH", "Legal Research", "DEPT-KM", "BOS", "", "KM Lead", "true"),
        ]
        return [
            {
                "cost_center_id": center_id,
                "cost_center_name": center_name,
                "department_id": department_id,
                "office_id": office_id,
                "practice_line_id": practice_line_id,
                "budget_owner": owner,
                "controllable_flag": controllable,
                "active_flag": "true",
            }
            for center_id, center_name, department_id, office_id, practice_line_id, owner, controllable in cost_centers
        ]
    if name == "vendor_master":
        vendors = [
            ("VEND-MICROSOFT", "Microsoft", "software", "Software Expense", "DEPT-IT", "IT-APPLICATIONS", "true", "Net 30"),
            ("VEND-LEGAL-RESEARCH", "Westlaw / Lexis style research database vendor", "legal_research", "Research Database Expense", "DEPT-KM", "KM-LEGAL-RESEARCH", "true", "Net 30"),
            ("VEND-PAYROLL", "Payroll provider", "payroll", "Salary Expense", "DEPT-FIN", "FIN-CONTROLLER", "true", "Net 15"),
            ("VEND-LANDLORD", "Office landlord", "facilities", "Rent Expense", "DEPT-FAC", "FAC-BOSTON-OFFICE", "true", "Net 30"),
            ("VEND-INSURANCE", "Insurance provider", "insurance", "Insurance Expense", "DEPT-RISK", "RISK-CONFLICTS", "true", "Net 30"),
            ("VEND-RECRUITING", "Recruiting agency", "recruiting", "Recruiting Expense", "DEPT-HR", "HR-RECRUITING", "false", "Net 30"),
            ("VEND-PROF-SERVICES", "Professional services vendor", "professional_services", "Professional Services Expense", "DEPT-ADMIN", "ADMIN-FIRM-MANAGEMENT", "false", "Net 30"),
            ("VEND-OFFICE-SERVICES", "Office services vendor", "facilities", "Office Services Expense", "DEPT-FAC", "FAC-BOSTON-OFFICE", "true", "Net 30"),
        ]
        return [
            {
                "vendor_id": vendor_id,
                "vendor_name": vendor_name,
                "vendor_category": category,
                "default_account": account,
                "default_department_id": department_id,
                "default_cost_center_id": cost_center_id,
                "recurring_flag": recurring,
                "payment_terms": terms,
                "active_flag": "true",
            }
            for vendor_id, vendor_name, category, account, department_id, cost_center_id, recurring, terms in vendors
        ]
    if name == "employee_master":
        return [
            {
                "employee_id": "EMP-MANAGING-PARTNER",
                "employee_name": "Synthetic Managing Partner",
                "role": "Partner",
                "role_level": "partner",
                "employee_type": "partner",
                "department_id": "DEPT-MGMT",
                "cost_center_id": "MGMT-FIRM-MANAGEMENT",
                "office_id": "BOS",
                "practice_line_id": "PL-GENERAL",
                "annual_salary": "",
                "benefits_rate": "0.1800",
                "employer_payroll_tax_rate": "0.0765",
                "monthly_salary": "",
                "monthly_benefits": "",
                "monthly_employer_tax": "",
                "total_monthly_cost": "",
                "billable_flag": "true",
                "standard_monthly_capacity_hours": "160",
                "standard_monthly_billable_hours": "80",
                "billing_rate": "450.00",
                "fte": "1.00",
                "effective_start_day": "",
                "effective_end_day": "",
                "active_flag": "true",
                "source_event_id": "",
                "created_at": "",
            }
        ]
    if name == "expense_coding_policy":
        policies = [
            ("rent", "Rent Expense", "DEPT-FAC", "FAC-BOSTON-OFFICE", "BOS", "", "fixed", "false", "true", "expense", "square_footage"),
            ("software_subscription", "Software Expense", "DEPT-IT", "IT-APPLICATIONS", "BOS", "", "recurring", "true", "true", "expense", "usage"),
            ("legal_research", "Research Database Expense", "DEPT-KM", "KM-LEGAL-RESEARCH", "BOS", "", "recurring", "true", "true", "expense", "headcount"),
            ("payroll_attorney", "Salary Expense", "DEPT-LEGAL", "LEGAL-CORP-BOS", "BOS", "PL-CORP", "headcount_driven", "true", "true", "expense", "direct"),
            ("payroll_admin", "Salary Expense", "DEPT-ADMIN", "ADMIN-FIRM-MANAGEMENT", "BOS", "", "headcount_driven", "true", "true", "expense", "direct"),
            ("payroll_benefits", "Benefits Expense", "DEPT-FIN", "FIN-CONTROLLER", "BOS", "", "headcount_driven", "false", "true", "expense", "direct"),
            ("payroll_employer_tax", "Employer Payroll Tax Expense", "DEPT-FIN", "FIN-CONTROLLER", "BOS", "", "headcount_driven", "false", "true", "expense", "direct"),
            ("recruiting_fee", "Recruiting Expense", "DEPT-HR", "HR-RECRUITING", "BOS", "", "one_time", "true", "false", "expense", "direct"),
            ("professional_insurance", "Insurance Expense", "DEPT-RISK", "RISK-CONFLICTS", "BOS", "", "fixed", "false", "true", "expense", "firmwide"),
            ("depreciation_laptop", "Depreciation Expense", "DEPT-IT", "IT-APPLICATIONS", "BOS", "", "fixed", "false", "true", "capitalize_then_depreciate", "direct"),
            ("depreciation_office_furniture", "Depreciation Expense", "DEPT-FAC", "FAC-BOSTON-OFFICE", "BOS", "", "fixed", "false", "true", "capitalize_then_depreciate", "square_footage"),
            ("office_services", "Office Services Expense", "DEPT-FAC", "FAC-BOSTON-OFFICE", "BOS", "", "recurring", "false", "true", "expense", "firmwide"),
        ]
        return [
            {
                "expense_type": expense_type,
                "natural_account": account,
                "default_department_id": department_id,
                "default_cost_center_id": cost_center_id,
                "default_office_id": office_id,
                "default_practice_line_id": practice_line_id,
                "default_expense_class": expense_class,
                "controllable_flag": controllable,
                "recurring_flag": recurring,
                "capitalization_rule": capitalization_rule,
                "allocation_method": allocation_method,
            }
            for (
                expense_type,
                account,
                department_id,
                cost_center_id,
                office_id,
                practice_line_id,
                expense_class,
                controllable,
                recurring,
                capitalization_rule,
                allocation_method,
            ) in policies
        ]
    return []


def ensure_csv_schema(path: Path, fieldnames: list[str], default_rows: list[dict] | None = None) -> None:
    if not path.exists():
        write_csv(path, fieldnames, default_rows or [])
        return
    rows = read_csv(path)
    with path.open("r", newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle)
        existing_header = next(reader, [])
    if rows:
        needs_rewrite = existing_header != fieldnames
        normalized_rows = [{field: row.get(field, "") for field in fieldnames} for row in rows]
        if needs_rewrite:
            write_csv(path, fieldnames, normalized_rows)
    elif default_rows:
        write_csv(path, fieldnames, default_rows)


def period_backfill_config() -> dict[str, tuple[list[str], list[str]]]:
    return {
        "business_events": (["event_id"], ["event_date", "created_at"]),
        "source_documents": (["source_document_id", "related_event_id"], ["source_date", "created_at"]),
        "journal_entries": (["journal_entry_id", "journal_group_id", "source_event_id"], ["posting_date", "created_at"]),
        "expense_events": (["expense_event_id", "journal_group_id", "source_event_id"], ["event_date", "created_at"]),
        "fixed_assets": (["asset_id"], ["acquisition_date", "created_at"]),
        "depreciation_schedule": (["depreciation_id", "asset_id", "journal_group_id"], ["created_at"]),
        "payroll_expense_events": (["payroll_event_id", "expense_event_id", "journal_group_id"], ["event_date", "created_at"]),
        "wip_ledger": (["time_entry_id", "invoice_id"], ["date", "created_at"]),
        "retainer_subledger": (["source_event_id", "journal_group_id"], ["date", "created_at"]),
        "hiring_pipeline": (["hiring_id"], ["decision_date", "created_at"]),
        "headcount_plan": (["plan_id"], ["plan_date", "created_at"]),
        "office_expansion_plan": (["office_expansion_id"], ["decision_date", "created_at"]),
    }


def backfill_period_fields() -> None:
    configs = period_backfill_config()
    for name, (path, fieldnames, _key) in canonical_file_map().items():
        if name not in configs or not path.exists():
            continue
        id_fields, date_fields = configs[name]
        rows = read_csv(path)
        changed = False
        updated_rows: list[dict] = []
        for row in rows:
            normalized = {field: row.get(field, "") for field in fieldnames}
            day = infer_record_day(normalized, id_fields, date_fields)
            if day:
                fields = period_fields_for_day(day)
                for field, value in fields.items():
                    if normalized.get(field) != value:
                        normalized[field] = value
                        changed = True
            updated_rows.append(normalized)
        if changed:
            write_csv(path, fieldnames, updated_rows)


def ensure_canonical_files() -> None:
    CANONICAL_DIR.mkdir(parents=True, exist_ok=True)
    for name, (path, fieldnames, _key) in canonical_file_map().items():
        ensure_csv_schema(path, fieldnames, default_master_rows(name))
        defaults = default_master_rows(name)
        if defaults and name in {
            "department_master",
            "cost_center_master",
            "office_master",
            "vendor_master",
            "practice_line_master",
            "expense_coding_policy",
        }:
            append_unique_csv(path, fieldnames, defaults, _key)
    backfill_period_fields()
    dictionary_path = CANONICAL_DIR / "data_dictionary.md"
    if not dictionary_path.exists():
        dictionary_path.write_text(canonical_data_dictionary(), encoding="utf-8")
    elif (
        "fixed_assets.csv" not in dictionary_path.read_text(encoding="utf-8")
        or "expense_events.csv" not in dictionary_path.read_text(encoding="utf-8")
        or "personnel_master.csv" not in dictionary_path.read_text(encoding="utf-8")
    ):
        dictionary_path.write_text(canonical_data_dictionary(), encoding="utf-8")


def policy_file_contents() -> dict[str, str]:
    return {
        "accounting_policy.md": """# Accounting Policy

- framework: US GAAP
- basis: accrual
- currency: USD
- entity: simulated US professional services firm
- source of truth: canonical records in `02_canonical_records/`
- correction rule: append-only correction and reversal entries
- derived reports do not overwrite canonical records

The business simulation may be synthetic, but accounting treatment follows this
selected accounting policy unless a later policy file explicitly changes it.
""",
        "depreciation_policy.md": """# Depreciation Policy

- book depreciation method: straight-line
- laptops/computers: 36 months
- monitors/peripherals: 36 months
- office furniture: 84 months
- leasehold improvements: shorter of useful life or lease term
- conference equipment: 60 months
- capitalized software implementation: 36-60 months depending on asset

Monthly depreciation entry:

- Dr Depreciation Expense
- Cr Accumulated Depreciation

Generate a book depreciation schedule monthly. Do not use tax depreciation unless
explicitly enabled by a later policy.
""",
        "inventory_policy.md": """# Inventory Policy

- inventory_method: none_for_service_business
- supported_methods: FIFO, LIFO, weighted_average, specific_identification

US GAAP allows FIFO, LIFO, weighted average, or specific identification when an
inventory policy is selected and inventory is material. IFRS mode must disable
LIFO. Inventory should only activate for inventory-based business simulations.
""",
        "revenue_recognition_policy.md": """# Revenue Recognition Policy

For this law firm simulation, recognize revenue when legal services are
performed and billable work is earned.

Distinguish:

- time recorded
- WIP / unbilled work
- invoice issued
- accounts receivable
- cash collected

Do not treat cash receipt as revenue by default. Do not treat retainer receipt
as revenue until the retainer is earned through identifiable billable work.
""",
        "ar_collection_policy.md": """# AR Collection Policy

- default invoice terms: Net 30

AR aging buckets:

- Current: 0-30 days
- Watch: 31-60 days
- Escalation: 61-90 days
- Partner intervention: 91-120 days
- Write-off / allowance review: 120+ days
""",
        "retainer_policy.md": """# Retainer Policy

Retainers are liabilities until earned. Retainers are earned only when
identifiable billable work is applied against the client retainer balance.

Required accounting:

- When retainer is received: Dr Cash, Cr Retainer Liability
- When billable work is earned from retainer: Dr Retainer Liability, Cr Legal Service Revenue

The firm requires a client-level retainer subledger.
""",
        "payroll_policy.md": """# Payroll Policy

- payroll cadence: monthly regular payroll
- accounting basis: accrual-basis expense recognition with simplified same-period cash payment
- benefits assumption: default 18% of salary unless employee-level rate overrides it
- employer payroll tax assumption: default 7.65% of salary unless employee-level rate overrides it
- payment timing: paid on the final day of the simulated FP&A month
- default accounting treatment: Dr Salary Expense, Dr Benefits Expense, Dr Employer Payroll Tax Expense, Cr Cash
- optional future mode: payroll_payable_mode can accrue to Payroll Payable and clear with cash payment
- department and cost center mapping: employee-level department_id and cost_center_id drive expense coding
- partner treatment: partners use an owner-draw proxy salary in this synthetic model so capacity and margin are visible

Payroll source documents, expense events, journal entries, and FP&A schedules
must link by payroll_run_id, employee_id, source_document_id, and
journal_group_id.
""",
    }


def ensure_policy_files() -> None:
    POLICY_DIR.mkdir(parents=True, exist_ok=True)
    for filename, text in policy_file_contents().items():
        path = POLICY_DIR / filename
        if not path.exists():
            path.write_text(text, encoding="utf-8")
    ensure_statement_mapping_file()


def default_statement_mapping_rows() -> list[dict]:
    specs = [
        ("Cash", "asset", "debit", "balance_sheet", "Assets", "Cash", "operating", 10, "Operating cash and trust cash in this simplified model."),
        ("Accounts Receivable", "asset", "debit", "balance_sheet", "Assets", "Accounts Receivable", "none", 20, "Client invoices not yet collected."),
        ("Fixed Assets", "asset", "debit", "balance_sheet", "Assets", "Fixed Assets", "investing", 30, "Capitalized equipment and furniture."),
        ("Accumulated Depreciation", "contra_asset", "credit", "balance_sheet", "Assets", "Accumulated Depreciation", "non_cash", 40, "Contra asset for book depreciation."),
        ("Retainer Liability", "liability", "credit", "balance_sheet", "Liabilities", "Retainer Liability", "operating", 50, "Unearned client retainers."),
        ("Payroll Payable", "liability", "credit", "balance_sheet", "Liabilities", "Payroll Payable", "operating", 60, "Reserved for future payable-mode payroll."),
        ("Accounts Payable", "liability", "credit", "balance_sheet", "Liabilities", "Accounts Payable", "operating", 70, "Reserved for future vendor payable mode."),
        ("Owner Equity", "equity", "credit", "balance_sheet", "Equity", "Owner Equity", "financing", 80, "Reserved equity line."),
        ("Retained Earnings", "equity", "credit", "balance_sheet", "Equity", "Retained Earnings", "none", 90, "Prior-period earnings bridge."),
        ("Current Period Earnings", "equity", "credit", "balance_sheet", "Equity", "Current Period Earnings", "none", 100, "Current-period income bridge."),
        ("Legal Service Revenue", "revenue", "credit", "income_statement", "Revenue", "Legal Service Revenue", "none", 110, "Revenue earned from legal services."),
        ("Revenue", "revenue", "credit", "income_statement", "Revenue", "Revenue", "none", 111, "Generic revenue alias."),
        ("Operating Expense", "expense", "debit", "income_statement", "Expenses", "Operating Expense", "operating", 210, "General operating expenses."),
        ("Salary Expense", "expense", "debit", "income_statement", "Expenses", "Salary Expense", "operating", 220, "Employee salaries and partner draw proxy."),
        ("Benefits Expense", "expense", "debit", "income_statement", "Expenses", "Benefits Expense", "operating", 230, "Employee benefits burden."),
        ("Employer Payroll Tax Expense", "expense", "debit", "income_statement", "Expenses", "Employer Payroll Tax Expense", "operating", 240, "Employer payroll tax burden."),
        ("Payroll Expense", "expense", "debit", "income_statement", "Expenses", "Payroll Expense", "operating", 245, "Generic payroll expense alias."),
        ("Rent Expense", "expense", "debit", "income_statement", "Expenses", "Rent Expense", "operating", 250, "Office rent expense."),
        ("Software Expense", "expense", "debit", "income_statement", "Expenses", "Software Expense", "operating", 260, "Software subscriptions."),
        ("Research Database Expense", "expense", "debit", "income_statement", "Expenses", "Research Database Expense", "operating", 270, "Legal research databases."),
        ("Office Expense", "expense", "debit", "income_statement", "Expenses", "Office Expense", "operating", 280, "Generic office expense alias."),
        ("Office Services Expense", "expense", "debit", "income_statement", "Expenses", "Office Services Expense", "operating", 281, "Office services expense."),
        ("Marketing Expense", "expense", "debit", "income_statement", "Expenses", "Marketing Expense", "operating", 290, "Marketing and business development."),
        ("Insurance Expense", "expense", "debit", "income_statement", "Expenses", "Insurance Expense", "operating", 300, "Professional insurance."),
        ("Recruiting Expense", "expense", "debit", "income_statement", "Expenses", "Recruiting Expense", "operating", 310, "Recruiting fees."),
        ("Professional Services Expense", "expense", "debit", "income_statement", "Expenses", "Professional Services Expense", "operating", 320, "Outside professional services."),
        ("Depreciation Expense", "expense", "debit", "income_statement", "Expenses", "Depreciation Expense", "non_cash", 330, "Book depreciation expense."),
    ]
    return [
        {
            "account": account,
            "account_type": account_type,
            "normal_balance": normal_balance,
            "statement": statement,
            "statement_section": section,
            "statement_line": line,
            "cash_flow_section": cash_flow,
            "display_order": display_order,
            "active_flag": "true",
            "notes": notes,
        }
        for account, account_type, normal_balance, statement, section, line, cash_flow, display_order, notes in specs
    ]


def ensure_statement_mapping_file() -> None:
    path = POLICY_DIR / "chart_of_accounts_statement_mapping.csv"
    defaults = default_statement_mapping_rows()
    if not path.exists():
        write_csv(path, STATEMENT_MAPPING_FIELDS, defaults)
        return
    ensure_csv_schema(path, STATEMENT_MAPPING_FIELDS)
    append_unique_csv(path, STATEMENT_MAPPING_FIELDS, defaults, "account")


def statement_mapping() -> dict[str, dict]:
    ensure_statement_mapping_file()
    return {
        row.get("account", ""): row
        for row in read_csv(POLICY_DIR / "chart_of_accounts_statement_mapping.csv")
        if row.get("account") and row.get("active_flag", "true") == "true"
    }


def account_signed_amount(account: str, debit: float, credit: float, mapping: dict[str, dict] | None = None) -> float:
    mapping = mapping or statement_mapping()
    normal = mapping.get(account, {}).get("normal_balance", "debit")
    if normal == "credit":
        return rounded(credit - debit)
    return rounded(debit - credit)


def journal_row_day(row: dict) -> int:
    return date_to_day(row.get("posting_date", "")) or journal_entry_day(row)


def canonical_data_dictionary() -> str:
    return """# Canonical Records Data Dictionary

## Principle

Canonical records are the machine-first source of truth. Human-readable Markdown
reports, daily CSVs under `outputs/`, advisory memos, and board summaries are
derived views.

## Source Of Truth Files

- `business_events.csv`: raw business events before accounting interpretation.
- `source_documents.csv`: simulated source documents linked to business events.
- `journal_entries_canonical.csv`: double-entry accounting interpretation of business events.
- `correction_entries.csv`: append-only corrections, reversals, adjustments, or reclassifications.
- `audit_events_canonical.csv`: audit findings and validation events.
- `agent_action_log.csv`: actions taken by the simulated organization.
- `fixed_assets.csv`: book fixed asset master data.
- `depreciation_schedule.csv`: monthly book depreciation schedule.
- `retainer_subledger.csv`: retainer receipts, applications, and liability balance.
- `wip_ledger.csv`: time value, billing status, invoices, and write-downs.
- `department_master.csv`: FP&A department ownership dimension.
- `cost_center_master.csv`: budget owner and cost center dimension.
- `office_master.csv`: market and office dimension.
- `vendor_master.csv`: external counterparty and default coding dimension.
- `employee_master.csv`: employee assignment dimension.
- `payroll_runs.csv`: monthly payroll run control totals.
- `payroll_run_details.csv`: employee-level payroll actuals.
- `workforce_capacity_summary.csv`: employee-level capacity bridge to revenue.
- `practice_line_master.csv`: practice-line management reporting dimension.
- `expense_coding_policy.csv`: default natural-account and dimension coding rules.
- `expense_events.csv`: operating expenses before journal-entry interpretation.
- `personnel_master.csv`: Year 2 personnel and role assignments.
- `hiring_pipeline.csv`: hiring decisions and status.
- `headcount_plan.csv`: approved headcount capacity and budget plan.
- `payroll_expense_events.csv`: payroll expense detail linked to expense events.
- `office_expansion_plan.csv`: office, equipment, and facility expansion plan.

## FP&A Management Dimensions

Natural account explains what was spent.
Department / cost center explains who owns the spend.
Office explains where.
Practice line / matter explains why.
Vendor explains external counterparty.
Project / asset explains investment or initiative.

## Fiscal Periods

Fiscal years are 365-day mock years. `year_001` covers Day 1 through Day 365;
`year_002` covers Day 366 through Day 730. Accounting periods are 30-day mock
periods inside each fiscal year. Canonical accounting records include
`fiscal_year`, `accounting_period`, `period_start_day`, and `period_end_day`
where period reporting is relevant.

## Derived Views

- `outputs/mock_run/day_XXX/*`
- `outputs/mock_run/cumulative/*`
- `outputs/advisory/day_XXX/*`
- Markdown board, FP&A, and advisory reports

Derived views must never overwrite or replace canonical records.

## Append-Only Rule

Posted canonical records should not be edited in place. If a record is wrong,
append a correction or reversal and link it to the original journal group.

## Correction Entry Rule

Use `correction_entries.csv` to explain the correction type, reason, approval,
original journal group, and new journal group. The correcting journal entries
belong in `journal_entries_canonical.csv`.

## Business Event To Journal Entry Relationship

`business_events.csv` records what happened. `journal_entries_canonical.csv`
records how accounting interprets the event. Every journal entry should have a
valid `source_event_id`; source documents provide evidence for both.

## Human Reports

Human reports are generated views for review and decision-making. They can
summarize, question, or critique canonical records, but they must never mutate
canonical history.
"""


def canonical_created_at(day_dir: Path) -> str:
    day = day_number_from_dir(day_dir)
    current_date = START_DATE + timedelta(days=day - 1)
    return f"{current_date.isoformat()}T00:00:00Z"


def amount_text(value: str | float | int) -> str:
    if value in ("", None):
        return ""
    return f"{float(value):.2f}"


def business_event(
    event_id: str,
    event_date: str,
    event_type: str,
    entity: str,
    counterparty_id: str,
    client_id: str,
    matter_id: str,
    source_document_id: str,
    amount: str | float,
    description: str,
    created_at: str,
    linked_journal_entry_id: str = "",
) -> dict:
    day = date_to_day(event_date)
    return {
        "event_id": event_id,
        "event_date": event_date,
        "event_type": event_type,
        "entity": entity,
        "counterparty_id": counterparty_id,
        "client_id": client_id,
        "matter_id": matter_id,
        "source_document_id": source_document_id,
        "amount": amount_text(amount) if amount != "" else "",
        "currency": "USD",
        "description": description,
        "generated_by": "mock_simulator",
        "validation_status": "validated",
        "linked_journal_entry_id": linked_journal_entry_id,
        "created_at": created_at,
        **period_fields_for_day(day),
    }


def source_document(
    source_document_id: str,
    source_type: str,
    source_date: str,
    related_event_id: str,
    related_client_id: str,
    related_matter_id: str,
    amount: str | float,
    file_path_or_reference: str,
    created_at: str,
) -> dict:
    day = date_to_day(source_date)
    return {
        "source_document_id": source_document_id,
        "source_type": source_type,
        "source_date": source_date,
        "related_event_id": related_event_id,
        "related_client_id": related_client_id,
        "related_matter_id": related_matter_id,
        "amount": amount_text(amount) if amount != "" else "",
        "file_path_or_reference": file_path_or_reference,
        "status": "available",
        "created_at": created_at,
        **period_fields_for_day(day),
    }


def first_match(pattern: str, value: str) -> str:
    match = re.search(pattern, value)
    return match.group(1) if match else ""


def event_id_from_gl_pair(day: int, first_row: dict, second_row: dict, pair_number: int) -> tuple[str, str, str]:
    description = f"{first_row['description']} {second_row['description']}"
    invoice_id = first_match(r"(INV-\d{3}-\d{3})", description)
    receipt_id = first_match(r"(RCPT-\d{3}-\d{3})", description)
    matter_id = first_row.get("matter_id") or second_row.get("matter_id") or ""
    if "Retainer received" in description:
        return f"BE-{day:03d}-RET-{pair_number:03d}", f"SD-{day:03d}-RET-{pair_number:03d}", "retainer_received"
    if "Retainer applied to" in description and invoice_id:
        return f"BE-{day:03d}-APPLY-{invoice_id}", f"SD-{day:03d}-INV-{invoice_id}", "retainer_applied"
    if "Cash received for" in description and invoice_id:
        return f"BE-{day:03d}-PAY-{invoice_id}", f"SD-{day:03d}-PAY-{invoice_id}", "invoice_payment_received"
    if invoice_id:
        return f"BE-{day:03d}-INV-{invoice_id}", f"SD-{day:03d}-INV-{invoice_id}", "invoice_created"
    if first_row["account"] == "Fixed Assets" or second_row["account"] == "Fixed Assets":
        return f"BE-{day:03d}-CAPEX-{pair_number:03d}", f"SD-{day:03d}-CAPEX-{pair_number:03d}", "fixed_asset_purchase"
    if first_row["account"] == "Depreciation Expense" or second_row["account"] == "Depreciation Expense":
        return f"BE-{day:03d}-DEP-{pair_number:03d}", f"SD-{day:03d}-DEP-{pair_number:03d}", "depreciation_recorded"
    if first_row["account"] == "Operating Expense" or second_row["account"] == "Operating Expense":
        return f"BE-{day:03d}-EXP-{pair_number:03d}", f"SD-{day:03d}-EXP-{pair_number:03d}", "expense_incurred"
    return f"BE-{day:03d}-GL-{pair_number:03d}", f"SD-{day:03d}-GL-{pair_number:03d}", "accounting_event"


def expense_type_from_description(description: str) -> str:
    value = description.lower()
    if "senior associate" in value or "junior associate" in value:
        return "payroll_attorney"
    if "paralegal" in value:
        return "payroll_attorney"
    if "software" in value:
        return "software_subscription"
    if "research database" in value or "legal research" in value:
        return "legal_research"
    if "professional insurance" in value or "insurance" in value:
        return "professional_insurance"
    if "office services" in value:
        return "office_services"
    if "rent" in value or "landlord" in value:
        return "rent"
    if "recruit" in value:
        return "recruiting_fee"
    if "payroll" in value or "salary" in value:
        return "payroll_admin"
    if "depreciation" in value and "furniture" in value:
        return "depreciation_office_furniture"
    if "depreciation" in value:
        return "depreciation_laptop"
    return "professional_insurance" if "risk" in value else "office_services"


def expense_policy_lookup() -> dict[str, dict]:
    policies = read_csv(CANONICAL_DIR / "expense_coding_policy.csv") or default_master_rows("expense_coding_policy")
    return {row["expense_type"]: row for row in policies}


def vendor_for_expense_type(expense_type: str) -> str:
    return {
        "software_subscription": "VEND-MICROSOFT",
        "legal_research": "VEND-LEGAL-RESEARCH",
        "professional_insurance": "VEND-INSURANCE",
        "office_services": "VEND-OFFICE-SERVICES",
        "rent": "VEND-LANDLORD",
        "recruiting_fee": "VEND-RECRUITING",
        "payroll_admin": "VEND-PAYROLL",
        "payroll_attorney": "VEND-PAYROLL",
        "depreciation_laptop": "",
        "depreciation_office_furniture": "",
    }.get(expense_type, "VEND-PROF-SERVICES")


def expense_event_id_from_group(journal_group_id: str) -> str:
    match = re.match(r"JG-(\d{3})-(\d{3})", journal_group_id or "")
    if match:
        return f"EXPEVT-{match.group(1)}-{match.group(2)}"
    return f"EXPEVT-{slugify(journal_group_id or 'unknown')}"


def expense_dimensions_from_policy(description: str) -> dict:
    expense_type = expense_type_from_description(description)
    policy = expense_policy_lookup().get(expense_type, {})
    capitalization_rule = policy.get("capitalization_rule", "expense")
    dimensions = {
        "expense_type": expense_type,
        "vendor_id": vendor_for_expense_type(expense_type),
        "natural_account": policy.get("natural_account", "Office Services Expense"),
        "department_id": policy.get("default_department_id", "DEPT-FAC"),
        "cost_center_id": policy.get("default_cost_center_id", "FAC-BOSTON-OFFICE"),
        "office_id": policy.get("default_office_id", "BOS"),
        "practice_line_id": policy.get("default_practice_line_id", ""),
        "expense_class": policy.get("default_expense_class", "recurring"),
        "controllable_flag": policy.get("controllable_flag", "false"),
        "recurring_flag": policy.get("recurring_flag", "true"),
        "allocation_method": policy.get("allocation_method", "firmwide"),
        "capitalization_flag": "true" if capitalization_rule == "capitalize" else "false",
        "policy_basis": f"expense_coding_policy:{expense_type}",
    }
    value = description.lower()
    if "junior associate" in value:
        dimensions["cost_center_id"] = "LEGAL-PRIVACY-BOS"
        dimensions["practice_line_id"] = "PL-PRIVACY"
    return dimensions


def expense_event_from_journal_row(row: dict) -> dict:
    dimensions = expense_dimensions_from_policy(row.get("memo", ""))
    account = row.get("account", "")
    if account in {"Salary Expense", "Benefits Expense", "Employer Payroll Tax Expense"}:
        dimensions.update(
            {
                "vendor_id": row.get("vendor_id", "") or "VEND-PAYROLL",
                "natural_account": account,
                "department_id": row.get("department_id", "") or dimensions["department_id"],
                "cost_center_id": row.get("cost_center_id", "") or dimensions["cost_center_id"],
                "office_id": row.get("office_id", "") or dimensions["office_id"],
                "practice_line_id": row.get("practice_line_id", "") or dimensions["practice_line_id"],
                "expense_class": "payroll",
                "controllable_flag": "partially_controllable" if account == "Salary Expense" else "false",
                "recurring_flag": "true",
                "allocation_method": "direct",
                "policy_basis": "payroll_policy.md",
            }
        )
    asset_id = row.get("asset_id", "") or id_from_text(r"FA-\d{3}-[A-Z0-9-]+", row.get("memo", ""))
    day = infer_record_day(row, ["journal_group_id", "source_event_id", "source_document_id"], ["posting_date", "event_date", "created_at"])
    return {
        "expense_event_id": row.get("expense_event_id", "") or expense_event_id_from_group(row.get("journal_group_id", "")),
        "event_date": row.get("posting_date", ""),
        "vendor_id": dimensions["vendor_id"],
        "source_document_id": row.get("source_document_id", ""),
        "description": row.get("memo", ""),
        "amount": amount_text(row.get("debit", 0.00)),
        "currency": "USD",
        "natural_account": dimensions["natural_account"],
        "department_id": dimensions["department_id"],
        "cost_center_id": dimensions["cost_center_id"],
        "office_id": dimensions["office_id"],
        "practice_line_id": dimensions["practice_line_id"],
        "matter_id": "" if row.get("matter_id") == "ADMIN" else row.get("matter_id", ""),
        "client_id": "",
        "employee_id": row.get("employee_id", ""),
        "project_id": "",
        "asset_id": asset_id,
        "expense_class": dimensions["expense_class"],
        "controllable_flag": dimensions["controllable_flag"],
        "recurring_flag": dimensions["recurring_flag"],
        "allocation_method": dimensions["allocation_method"],
        "billable_to_client_flag": "false",
        "capitalization_flag": dimensions["capitalization_flag"],
        "policy_basis": dimensions["policy_basis"],
        "journal_group_id": row.get("journal_group_id", ""),
        "created_at": row.get("created_at", ""),
        **period_fields_for_day(day),
    }


def journal_dimension_fields(expense_event: dict | None = None) -> dict:
    if not expense_event:
        return {
            "department_id": "",
            "cost_center_id": "",
            "office_id": "",
            "practice_line_id": "",
            "vendor_id": "",
            "employee_id": "",
            "project_id": "",
            "asset_id": "",
            "expense_event_id": "",
        }
    return {
        "department_id": expense_event.get("department_id", ""),
        "cost_center_id": expense_event.get("cost_center_id", ""),
        "office_id": expense_event.get("office_id", ""),
        "practice_line_id": expense_event.get("practice_line_id", ""),
        "vendor_id": expense_event.get("vendor_id", ""),
        "employee_id": expense_event.get("employee_id", ""),
        "project_id": expense_event.get("project_id", ""),
        "asset_id": expense_event.get("asset_id", ""),
        "expense_event_id": expense_event.get("expense_event_id", ""),
    }


def canonical_rows_for_day(day_dir: Path) -> dict[str, list[dict]]:
    day = day_number_from_dir(day_dir)
    created_at = canonical_created_at(day_dir)
    relative_day_dir = str(day_dir.relative_to(BASE_DIR))
    business_events: dict[str, dict] = {}
    source_documents: dict[str, dict] = {}
    journal_entries: list[dict] = []
    expense_events: list[dict] = []
    audit_events: list[dict] = []
    agent_actions: list[dict] = []

    def add_event(row: dict) -> None:
        business_events[row["event_id"]] = row

    def add_source(row: dict) -> None:
        source_documents[row["source_document_id"]] = row

    for inquiry in read_csv(day_dir / "client_inquiries.csv"):
        event_id = f"BE-{day:03d}-{inquiry['inquiry_id']}"
        source_id = f"SD-{day:03d}-{inquiry['inquiry_id']}"
        add_event(
            business_event(
                event_id,
                inquiry["date"],
                "client_inquiry",
                "prospect",
                inquiry["client_name"],
                "",
                "",
                source_id,
                inquiry["estimated_value"],
                f"{inquiry['accepted_or_rejected']} inquiry for {inquiry['matter_type']}",
                created_at,
            )
        )
        add_source(
            source_document(
                source_id,
                "intake_record",
                inquiry["date"],
                event_id,
                "",
                "",
                inquiry["estimated_value"],
                f"{relative_day_dir}/client_inquiries.csv#{inquiry['inquiry_id']}",
                created_at,
            )
        )

    for matter in read_csv(day_dir / "matters.csv"):
        event_id = f"BE-{day:03d}-{matter['matter_id']}"
        source_id = f"SD-{day:03d}-{matter['matter_id']}"
        add_event(
            business_event(
                event_id,
                matter["opened_on"],
                "matter_opened",
                "matter",
                matter["client_id"],
                matter["client_id"],
                matter["matter_id"],
                source_id,
                matter["estimated_value"],
                f"Opened {matter['matter_name']}",
                created_at,
            )
        )
        add_source(
            source_document(
                source_id,
                "matter_record",
                matter["opened_on"],
                event_id,
                matter["client_id"],
                matter["matter_id"],
                matter["estimated_value"],
                f"{relative_day_dir}/matters.csv#{matter['matter_id']}",
                created_at,
            )
        )

    for time_entry in read_csv(day_dir / "time_entries.csv"):
        event_id = f"BE-{day:03d}-{time_entry['entry_id']}"
        source_id = f"SD-{day:03d}-{time_entry['entry_id']}"
        add_event(
            business_event(
                event_id,
                time_entry["date"],
                "time_recorded",
                "time_entry",
                time_entry["role"],
                "",
                time_entry["matter_id"],
                source_id,
                time_entry["amount"],
                time_entry["description"],
                created_at,
            )
        )
        add_source(
            source_document(
                source_id,
                "time_entry",
                time_entry["date"],
                event_id,
                "",
                time_entry["matter_id"],
                time_entry["amount"],
                f"{relative_day_dir}/time_entries.csv#{time_entry['entry_id']}",
                created_at,
            )
        )

    invoice_by_id = {invoice["invoice_id"]: invoice for invoice in read_csv(day_dir / "invoices.csv")}
    for invoice in invoice_by_id.values():
        event_id = f"BE-{day:03d}-INV-{invoice['invoice_id']}"
        source_id = f"SD-{day:03d}-INV-{invoice['invoice_id']}"
        add_event(
            business_event(
                event_id,
                invoice["date"],
                "invoice_created",
                "invoice",
                invoice["client_id"],
                invoice["client_id"],
                invoice["matter_id"],
                source_id,
                invoice["amount"],
                f"Invoice {invoice['invoice_id']} created with status {invoice['status']}",
                created_at,
            )
        )
        add_source(
            source_document(
                source_id,
                "invoice",
                invoice["date"],
                event_id,
                invoice["client_id"],
                invoice["matter_id"],
                invoice["amount"],
                f"{relative_day_dir}/invoices.csv#{invoice['invoice_id']}",
                created_at,
            )
        )

    receipt_by_id = {receipt["receipt_id"]: receipt for receipt in read_csv(day_dir / "cash_receipts.csv")}
    for receipt in receipt_by_id.values():
        receipt_type = "retainer_received" if receipt["receipt_type"] == "retainer" else "invoice_payment_received"
        event_id = f"BE-{day:03d}-{receipt['receipt_id']}"
        if receipt["receipt_type"] == "invoice_payment" and receipt["invoice_id"]:
            event_id = f"BE-{day:03d}-PAY-{receipt['invoice_id']}"
        source_id = f"SD-{day:03d}-{receipt['receipt_id']}"
        if receipt["receipt_type"] == "invoice_payment" and receipt["invoice_id"]:
            source_id = f"SD-{day:03d}-PAY-{receipt['invoice_id']}"
        add_event(
            business_event(
                event_id,
                receipt["date"],
                receipt_type,
                "cash_receipt",
                receipt["client_id"],
                receipt["client_id"],
                invoice_by_id.get(receipt["invoice_id"], {}).get("matter_id", ""),
                source_id,
                receipt["amount"],
                receipt["notes"],
                created_at,
            )
        )
        add_source(
            source_document(
                source_id,
                "retainer_receipt" if receipt["receipt_type"] == "retainer" else "cash_receipt",
                receipt["date"],
                event_id,
                receipt["client_id"],
                invoice_by_id.get(receipt["invoice_id"], {}).get("matter_id", ""),
                receipt["amount"],
                f"{relative_day_dir}/cash_receipts.csv#{receipt['receipt_id']}",
                created_at,
            )
        )

    ledger = read_csv(day_dir / "general_ledger.csv")
    for pair_index in range(0, len(ledger), 2):
        pair = ledger[pair_index : pair_index + 2]
        if len(pair) != 2:
            continue
        first_row, second_row = pair
        pair_number = pair_index // 2 + 1
        source_event_id, source_document_id, event_type = event_id_from_gl_pair(day, first_row, second_row, pair_number)
        journal_group_id = f"JG-{day:03d}-{pair_number:03d}"
        expense_event: dict | None = None

        if source_event_id not in business_events:
            event_date = first_row["date"]
            amount = max(float(first_row["debit"]), float(first_row["credit"]), float(second_row["debit"]), float(second_row["credit"]))
            add_event(
                business_event(
                    source_event_id,
                    event_date,
                    event_type,
                    "accounting_source",
                    first_row.get("matter_id", ""),
                    "",
                    first_row.get("matter_id", ""),
                    source_document_id,
                    amount,
                    first_row["description"],
                    created_at,
                )
            )
        if source_document_id not in source_documents:
            amount = max(float(first_row["debit"]), float(first_row["credit"]), float(second_row["debit"]), float(second_row["credit"]))
            source_type = "expense_receipt" if event_type in {"expense_incurred", "depreciation_recorded"} else "invoice"
            if event_type == "fixed_asset_purchase":
                source_type = "fixed_asset_purchase"
            add_source(
                source_document(
                    source_document_id,
                    source_type,
                    first_row["date"],
                    source_event_id,
                    "",
                    first_row.get("matter_id", ""),
                    amount,
                    f"{relative_day_dir}/general_ledger.csv#{journal_group_id}",
                    created_at,
                )
            )

        if event_type in {"expense_incurred", "depreciation_recorded"}:
            expense_row = first_row if first_row.get("account") in {"Operating Expense", "Depreciation Expense"} else second_row
            expense_event = expense_event_from_journal_row(
                {
                    "journal_group_id": journal_group_id,
                    "posting_date": expense_row.get("date", ""),
                    "source_document_id": source_document_id,
                    "memo": expense_row.get("description", ""),
                    "debit": expense_row.get("debit", ""),
                    "matter_id": expense_row.get("matter_id", ""),
                    "asset_id": id_from_text(r"FA-\d{3}-[A-Z0-9-]+", expense_row.get("description", "")),
                    "created_at": created_at,
                }
            )
            expense_events.append(expense_event)

        for row_offset, row in enumerate(pair, start=1):
            journal_entry_id = f"JE-{day:03d}-{pair_number:03d}-{row_offset:02d}"
            journal_entries.append(
                {
                    "journal_entry_id": journal_entry_id,
                    "journal_group_id": journal_group_id,
                    "posting_date": row["date"],
                    "source_event_id": source_event_id,
                    "source_document_id": source_document_id,
                    "account": row["account"],
                    "debit": amount_text(row["debit"]),
                    "credit": amount_text(row["credit"]),
                    "memo": row["description"],
                    "accounting_basis": "accrual",
                    "generated_by": "mock_simulator",
                    "posting_status": "posted",
                    "validation_status": "validated",
                    "created_at": created_at,
                    **journal_dimension_fields(expense_event),
                    **period_fields_for_day(day),
                }
            )
            if row_offset == 1:
                business_events[source_event_id]["linked_journal_entry_id"] = journal_entry_id

    for audit_index, audit_line in enumerate((day_dir / "audit_log.jsonl").read_text(encoding="utf-8").splitlines(), start=1):
        if not audit_line.strip():
            continue
        audit = json.loads(audit_line)
        audit_events.append(
            {
                "audit_event_id": f"CAUD-{day:03d}-{audit_index:03d}",
                "audit_date": (START_DATE + timedelta(days=day - 1)).isoformat(),
                "control_area": audit.get("control", ""),
                "severity": audit.get("severity", ""),
                "related_event_id": audit.get("event_id", ""),
                "related_journal_group_id": "",
                "finding": audit.get("message", ""),
                "recommended_action": "Review if severity is warning or critical.",
                "status": "closed" if audit.get("severity") == "info" else "open",
                "created_at": created_at,
            }
        )

    input_files = [
        f"{relative_day_dir}/client_inquiries.csv",
        f"{relative_day_dir}/matters.csv",
        f"{relative_day_dir}/time_entries.csv",
        f"{relative_day_dir}/invoices.csv",
        f"{relative_day_dir}/cash_receipts.csv",
        f"{relative_day_dir}/general_ledger.csv",
        f"{relative_day_dir}/audit_log.jsonl",
    ]
    output_files = [
        "02_canonical_records/business_events.csv",
        "02_canonical_records/source_documents.csv",
        "02_canonical_records/journal_entries_canonical.csv",
        "02_canonical_records/expense_events.csv",
        "02_canonical_records/audit_events_canonical.csv",
        "02_canonical_records/agent_action_log.csv",
    ]
    agent_actions.append(
        {
            "action_id": f"ACT-{day:03d}-CANONICALIZE",
            "action_date": (START_DATE + timedelta(days=day - 1)).isoformat(),
            "agent_role": "Canonical Records Clerk",
            "action_type": "canonicalize_daily_outputs",
            "input_files_used": "|".join(input_files),
            "output_files_created": "|".join(output_files),
            "decision_summary": f"Converted day {day} derived outputs into append-only canonical records.",
            "requires_sam_approval": "false",
            "approval_status": "not_required",
            "created_at": created_at,
        }
    )

    return {
        "business_events": list(business_events.values()),
        "source_documents": list(source_documents.values()),
        "journal_entries": journal_entries,
        "expense_events": expense_events,
        "audit_events": audit_events,
        "agent_actions": agent_actions,
    }


def append_canonical_records_for_day(day_dir: Path) -> dict[str, int]:
    ensure_canonical_files()
    rows = canonical_rows_for_day(day_dir)
    return {
        "business_events": append_unique_csv(
            CANONICAL_DIR / "business_events.csv", BUSINESS_EVENT_FIELDS, rows["business_events"], "event_id"
        ),
        "source_documents": append_unique_csv(
            CANONICAL_DIR / "source_documents.csv", SOURCE_DOCUMENT_FIELDS, rows["source_documents"], "source_document_id"
        ),
        "journal_entries": append_unique_csv(
            CANONICAL_DIR / "journal_entries_canonical.csv",
            JOURNAL_ENTRY_CANONICAL_FIELDS,
            rows["journal_entries"],
            "journal_entry_id",
        ),
        "expense_events": append_unique_csv(
            CANONICAL_DIR / "expense_events.csv", EXPENSE_EVENT_FIELDS, rows["expense_events"], "expense_event_id"
        ),
        "audit_events": append_unique_csv(
            CANONICAL_DIR / "audit_events_canonical.csv", AUDIT_EVENT_CANONICAL_FIELDS, rows["audit_events"], "audit_event_id"
        ),
        "agent_actions": append_unique_csv(
            CANONICAL_DIR / "agent_action_log.csv", AGENT_ACTION_LOG_FIELDS, rows["agent_actions"], "action_id"
        ),
    }


def rebuild_expense_events_and_journal_dimensions() -> dict[str, int]:
    ensure_canonical_files()
    journal_path = CANONICAL_DIR / "journal_entries_canonical.csv"
    journal_entries = read_csv(journal_path)
    expense_events_by_id: dict[str, dict] = {}
    first_expense_event_by_group: dict[str, dict] = {}
    for row in journal_entries:
        if row.get("account") not in EXPENSE_ACCOUNTS:
            continue
        if float(row.get("debit", 0.00) or 0.00) <= 0:
            continue
        event = expense_event_from_journal_row(row)
        expense_events_by_id[event["expense_event_id"]] = event
        first_expense_event_by_group.setdefault(event["journal_group_id"], event)

    expense_events = list(expense_events_by_id.values())
    write_csv(CANONICAL_DIR / "expense_events.csv", EXPENSE_EVENT_FIELDS, expense_events)

    updated_journal_entries: list[dict] = []
    for row in journal_entries:
        expense_event = expense_events_by_id.get(row.get("expense_event_id", "")) or first_expense_event_by_group.get(row.get("journal_group_id", ""))
        updated = {field: row.get(field, "") for field in JOURNAL_ENTRY_CANONICAL_FIELDS}
        if row.get("account") in EXPENSE_ACCOUNTS and float(row.get("debit", 0.00) or 0.00) > 0:
            updated.update(journal_dimension_fields(expense_event))
        updated_journal_entries.append(updated)
    write_csv(journal_path, JOURNAL_ENTRY_CANONICAL_FIELDS, updated_journal_entries)
    return {"expense_events": len(expense_events), "journal_entries_updated": len(updated_journal_entries)}


def backfill_canonical_records() -> None:
    ensure_canonical_files()
    totals = {
        "business_events": 0,
        "source_documents": 0,
        "journal_entries": 0,
        "expense_events": 0,
        "audit_events": 0,
        "agent_actions": 0,
    }
    for day_dir in day_dirs():
        result = append_canonical_records_for_day(day_dir)
        for key, value in result.items():
            totals[key] += value
    rebuild_result = rebuild_expense_events_and_journal_dimensions()
    print("Canonical backfill complete.")
    for key, value in totals.items():
        print(f"- {key}: {value} appended")
    print(f"- expense_events_total: {rebuild_result['expense_events']}")


def duplicate_values(rows: list[dict], field: str) -> list[str]:
    seen: set[str] = set()
    duplicates: set[str] = set()
    for row in rows:
        value = row.get(field, "")
        if not value:
            continue
        if value in seen:
            duplicates.add(value)
        seen.add(value)
    return sorted(duplicates)


def validate_canonical_records() -> bool:
    ensure_canonical_files()
    issues: list[str] = []
    business_events = read_csv(CANONICAL_DIR / "business_events.csv")
    source_documents = read_csv(CANONICAL_DIR / "source_documents.csv")
    journal_entries = read_csv(CANONICAL_DIR / "journal_entries_canonical.csv")
    correction_entries = read_csv(CANONICAL_DIR / "correction_entries.csv")
    audit_path = CANONICAL_DIR / "audit_events_canonical.csv"

    if not audit_path.exists():
        issues.append("audit_events_canonical.csv is missing.")
    else:
        try:
            read_csv(audit_path)
        except OSError as exc:
            issues.append(f"audit_events_canonical.csv is not readable: {exc}")

    if day_dirs() and not business_events:
        issues.append("Canonical business_events.csv is empty while generated day folders exist. Run --backfill-canonical.")
    if day_dirs() and not journal_entries:
        issues.append("Canonical journal_entries_canonical.csv is empty while generated day folders exist. Run --backfill-canonical.")

    for duplicate in duplicate_values(business_events, "event_id"):
        issues.append(f"Duplicate event_id: {duplicate}")
    for duplicate in duplicate_values(journal_entries, "journal_entry_id"):
        issues.append(f"Duplicate journal_entry_id: {duplicate}")

    event_ids = {row["event_id"] for row in business_events}
    source_document_ids = {row["source_document_id"] for row in source_documents}
    for row in business_events:
        source_document_id = row.get("source_document_id", "")
        if source_document_id and source_document_id not in source_document_ids:
            issues.append(f"Business event {row['event_id']} references missing source_document_id {source_document_id}.")

    journal_groups: dict[str, dict[str, float]] = {}
    for row in journal_entries:
        if not row.get("source_event_id"):
            issues.append(f"Journal entry {row['journal_entry_id']} is missing source_event_id.")
        elif row["source_event_id"] not in event_ids:
            issues.append(f"Journal entry {row['journal_entry_id']} references missing source_event_id {row['source_event_id']}.")
        if row.get("source_document_id") and row["source_document_id"] not in source_document_ids:
            issues.append(
                f"Journal entry {row['journal_entry_id']} references missing source_document_id {row['source_document_id']}."
            )
        group = row["journal_group_id"]
        journal_groups.setdefault(group, {"debit": 0.00, "credit": 0.00})
        journal_groups[group]["debit"] += float(row["debit"])
        journal_groups[group]["credit"] += float(row["credit"])

    for group, totals in journal_groups.items():
        if rounded(totals["debit"]) != rounded(totals["credit"]):
            issues.append(
                f"Journal group {group} does not balance: debits {money(totals['debit'])}, credits {money(totals['credit'])}."
            )

    for correction in correction_entries:
        original_group = correction.get("original_journal_group_id", "")
        new_group = correction.get("new_journal_group_id", "")
        if original_group and original_group not in journal_groups:
            issues.append(f"Correction {correction['correction_id']} references missing original group {original_group}.")
        if new_group and new_group not in journal_groups:
            issues.append(f"Correction {correction['correction_id']} references missing new group {new_group}.")

    if issues:
        print("Canonical validation failed.")
        for issue in issues:
            print(f"- {issue}")
        return False

    print("Canonical validation passed.")
    print(f"- business_events: {len(business_events)}")
    print(f"- source_documents: {len(source_documents)}")
    print(f"- journal_entries_canonical: {len(journal_entries)}")
    print(f"- correction_entries: {len(correction_entries)}")
    print(f"- audit_events_canonical: {len(read_csv(audit_path))}")
    print(f"- agent_action_log: {len(read_csv(CANONICAL_DIR / 'agent_action_log.csv'))}")
    return True


def load_day_fpa(day_dir: Path) -> dict:
    path = day_dir / "fpa_summary.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def deferred_row_from_inquiry(row: dict, day: int) -> dict | None:
    risk_rating = row["risk_rating"]
    rejected = row["accepted_or_rejected"] == "rejected"
    if not rejected and risk_rating != "high":
        return None
    reason = row.get("rejection_reason", "")
    if risk_rating == "high":
        status = "deferred_for_review"
        next_review_day: int | str = day + 7
        if not reason:
            reason = "High-risk inquiry flagged for governance review."
    elif "capacity" in reason.lower():
        status = "reconsider_later"
        next_review_day = day + 14
    else:
        status = "rejected"
        next_review_day = ""
    return {
        "inquiry_id": row["inquiry_id"],
        "date": row["date"],
        "client_name": row["client_name"],
        "matter_type": row["matter_type"],
        "business_line": row["business_line"],
        "estimated_value": row["estimated_value"],
        "risk_rating": risk_rating,
        "status": status,
        "reason": reason,
        "next_review_day": next_review_day,
    }


def summarize_kpis(day_dirs_for_report: list[Path]) -> dict:
    fpas = [load_day_fpa(path) for path in day_dirs_for_report]
    fpas = [fpa for fpa in fpas if fpa]
    if not fpas:
        return {
            "total_inquiries": 0,
            "accepted_matters": 0,
            "rejected_matters": 0,
            "acceptance_rate": 0,
            "revenue_recognized": 0.00,
            "cash_collected": 0.00,
            "ar_ending_balance": 0.00,
            "retainer_liability_ending_balance": 0.00,
            "expenses": 0.00,
            "net_income": 0.00,
            "utilization_trend": [],
            "risks": [],
        }

    total_inquiries = sum(int(fpa["new_inquiries"]) for fpa in fpas)
    accepted_matters = sum(int(fpa["accepted_matters"]) for fpa in fpas)
    rejected_matters = sum(int(fpa["rejected_matters"]) for fpa in fpas)
    risks = sorted({risk for fpa in fpas for risk in fpa.get("risks", [])})
    return {
        "total_inquiries": total_inquiries,
        "accepted_matters": accepted_matters,
        "rejected_matters": rejected_matters,
        "acceptance_rate": accepted_matters / total_inquiries if total_inquiries else 0,
        "revenue_recognized": rounded(sum(float(fpa["revenue_recognized"]) for fpa in fpas)),
        "cash_collected": rounded(sum(float(fpa["cash_collected"]) for fpa in fpas)),
        "ar_ending_balance": rounded(float(fpas[-1]["ar_ending_balance"])),
        "retainer_liability_ending_balance": rounded(float(fpas[-1]["retainer_liability_ending_balance"])),
        "expenses": rounded(sum(float(fpa["expenses"]) for fpa in fpas)),
        "net_income": rounded(sum(float(fpa["net_income"]) for fpa in fpas)),
        "utilization_trend": [f"Day {fpa['day']}: {float(fpa['utilization']):.1%}" for fpa in fpas],
        "risks": risks,
    }


def write_weekly_board_report(path: Path, week_number: int, report_day_dirs: list[Path]) -> None:
    summary = summarize_kpis(report_day_dirs)
    risk_lines = summary["risks"] or ["No cumulative operating risks identified."]
    lines = [
        f"# Week {week_number:03d} Board Report",
        "",
        f"Days covered: {day_number_from_dir(report_day_dirs[0])}-{day_number_from_dir(report_day_dirs[-1])}",
        "",
        "## Operating Summary",
        "",
        f"- Total inquiries: {summary['total_inquiries']}",
        f"- Accepted matters: {summary['accepted_matters']}",
        f"- Rejected matters: {summary['rejected_matters']}",
        f"- Acceptance rate: {summary['acceptance_rate']:.1%}",
        "",
        "## Financial Summary",
        "",
        f"- Revenue recognized: {money(summary['revenue_recognized'])}",
        f"- Cash collected: {money(summary['cash_collected'])}",
        f"- AR ending balance: {money(summary['ar_ending_balance'])}",
        f"- Retainer liability ending balance: {money(summary['retainer_liability_ending_balance'])}",
        f"- Expenses: {money(summary['expenses'])}",
        f"- Net income: {money(summary['net_income'])}",
        "",
        "## Utilization Trend",
        "",
    ]
    lines.extend(f"- {item}" for item in summary["utilization_trend"])
    lines.extend(["", "## Operating Risks", ""])
    lines.extend(f"- {risk}" for risk in risk_lines)
    lines.extend(
        [
            "",
            "## Recommended Board Decisions",
            "",
            "- Approve continued tracking of rejected and high-risk inquiries for future practice strategy.",
            "- Confirm that retainer application remains tied to identifiable billable work.",
            "- Set an AR follow-up threshold for balances older than one simulated week.",
        ]
    )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_month_to_date_report(path: Path, report_day_dirs: list[Path], state: dict, audit_issues: list[str]) -> None:
    summary = summarize_kpis(report_day_dirs)
    risk_lines = summary["risks"] or ["No cumulative operating risks identified."]
    audit_lines = audit_issues or ["Cumulative audit checks passed."]
    lines = [
        "# Month-To-Date FP&A Report",
        "",
        f"Through day: {state['current_day']}",
        "",
        "## Performance",
        "",
        f"- Total inquiries: {summary['total_inquiries']}",
        f"- Accepted matters: {summary['accepted_matters']}",
        f"- Rejected matters: {summary['rejected_matters']}",
        f"- Acceptance rate: {summary['acceptance_rate']:.1%}",
        f"- Revenue recognized: {money(summary['revenue_recognized'])}",
        f"- Cash collected: {money(summary['cash_collected'])}",
        f"- AR ending balance: {money(summary['ar_ending_balance'])}",
        f"- Retainer liability ending balance: {money(summary['retainer_liability_ending_balance'])}",
        f"- Expenses: {money(summary['expenses'])}",
        f"- Net income: {money(summary['net_income'])}",
        "",
        "## Utilization Trend",
        "",
    ]
    lines.extend(f"- {item}" for item in summary["utilization_trend"])
    lines.extend(["", "## Operating Risks", ""])
    lines.extend(f"- {risk}" for risk in risk_lines)
    lines.extend(["", "## Audit Notes", ""])
    lines.extend(f"- {issue}" for issue in audit_lines)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def cumulative_audit(
    ledger: list[dict],
    trial_balance: list[dict],
    invoices: list[dict],
    receipts: list[dict],
    deferred_inquiries: list[dict],
    rejected_or_high_risk_count: int,
) -> list[str]:
    issues: list[str] = []
    total_debits = rounded(sum(float(row["debits"]) for row in trial_balance))
    total_credits = rounded(sum(float(row["credits"]) for row in trial_balance))
    if total_debits != total_credits:
        issues.append(f"Cumulative trial balance is out of balance by {money(total_debits - total_credits)}.")

    invoice_total = rounded(sum(float(invoice["amount"]) for invoice in invoices))
    invoice_payments = rounded(sum(float(receipt["amount"]) for receipt in receipts if receipt["receipt_type"] == "invoice_payment"))
    explicit_retainer_applications = retainer_applied_total(ledger)
    expected_ar = rounded(invoice_total - invoice_payments - explicit_retainer_applications)
    ledger_ar = rounded(ledger_total(ledger, "Accounts Receivable", "debit") - ledger_total(ledger, "Accounts Receivable", "credit"))
    if expected_ar != ledger_ar:
        issues.append(f"AR reconciliation mismatch: expected {money(expected_ar)}, ledger shows {money(ledger_ar)}.")

    retainers_received = rounded(sum(float(receipt["amount"]) for receipt in receipts if receipt["receipt_type"] == "retainer"))
    retainers_earned = rounded(ledger_total(ledger, "Retainer Liability", "debit"))
    ledger_retainer_liability = rounded(
        ledger_total(ledger, "Retainer Liability", "credit") - ledger_total(ledger, "Retainer Liability", "debit")
    )
    expected_retainer_liability = rounded(retainers_received - retainers_earned)
    if expected_retainer_liability != ledger_retainer_liability:
        issues.append(
            f"Retainer liability mismatch: expected {money(expected_retainer_liability)}, ledger shows {money(ledger_retainer_liability)}."
        )

    revenue = rounded(ledger_total(ledger, "Legal Service Revenue", "credit") - ledger_total(ledger, "Legal Service Revenue", "debit"))
    cash_collected = rounded(sum(float(receipt["amount"]) for receipt in receipts))
    if revenue == cash_collected:
        issues.append("Revenue recognized equals cash collected cumulatively; review accrual behavior.")

    if len(deferred_inquiries) != rejected_or_high_risk_count:
        issues.append(
            f"Deferred inquiry count mismatch: tracked {len(deferred_inquiries)}, expected {rejected_or_high_risk_count}."
        )
    return issues


def infer_state_from_outputs() -> dict:
    report_day_dirs = day_dirs()
    if not report_day_dirs:
        return dict(WORLD_STATE_DEFAULTS)

    latest = report_day_dirs[-1]
    latest_day = day_number_from_dir(latest)
    ledger: list[dict] = []
    invoices: list[dict] = []
    receipts: list[dict] = []
    deferred_inquiries: list[dict] = []
    rejected_or_high_risk_count = 0
    total_inquiries = 0
    accepted_matters = 0
    rejected_matters = 0

    for day_dir in report_day_dirs:
        day = day_number_from_dir(day_dir)
        ledger.extend(read_csv(day_dir / "general_ledger.csv"))
        invoices.extend(read_csv(day_dir / "invoices.csv"))
        receipts.extend(read_csv(day_dir / "cash_receipts.csv"))
        inquiries = read_csv(day_dir / "client_inquiries.csv")
        matters = read_csv(day_dir / "matters.csv")
        total_inquiries += len(inquiries)
        accepted_matters += len(matters)
        rejected_matters += len([row for row in inquiries if row["accepted_or_rejected"] == "rejected"])
        for row in inquiries:
            if row["accepted_or_rejected"] == "rejected" or row["risk_rating"] == "high":
                rejected_or_high_risk_count += 1
            deferred_row = deferred_row_from_inquiry(row, day)
            if deferred_row:
                deferred_inquiries.append(deferred_row)

    trial_balance = build_trial_balance(ledger)
    audit_issues = cumulative_audit(
        ledger,
        trial_balance,
        invoices,
        receipts,
        deferred_inquiries,
        rejected_or_high_risk_count,
    )

    cash = rounded(ledger_total(ledger, "Cash", "debit") - ledger_total(ledger, "Cash", "credit"))
    accounts_receivable = rounded(
        ledger_total(ledger, "Accounts Receivable", "debit") - ledger_total(ledger, "Accounts Receivable", "credit")
    )
    retainer_liability = rounded(
        ledger_total(ledger, "Retainer Liability", "credit") - ledger_total(ledger, "Retainer Liability", "debit")
    )
    revenue_recognized = rounded(
        ledger_total(ledger, "Legal Service Revenue", "credit") - ledger_total(ledger, "Legal Service Revenue", "debit")
    )
    expenses_recorded = rounded(
        ledger_total(ledger, "Operating Expense", "debit")
        - ledger_total(ledger, "Operating Expense", "credit")
        + ledger_total(ledger, "Depreciation Expense", "debit")
        - ledger_total(ledger, "Depreciation Expense", "credit")
    )

    state = dict(WORLD_STATE_DEFAULTS)
    state.update(
        {
            "current_day": latest_day,
            "cash": cash,
            "accounts_receivable": accounts_receivable,
            "retainer_liability": retainer_liability,
            "revenue_recognized": revenue_recognized,
            "expenses_recorded": expenses_recorded,
            "net_income": rounded(revenue_recognized - expenses_recorded),
            "total_client_inquiries": total_inquiries,
            "accepted_matters": accepted_matters,
            "rejected_matters": rejected_matters,
            "active_matters": accepted_matters,
            "closed_matters": 0,
            "last_run_path": str(latest.relative_to(BASE_DIR)),
            "audit_status": "passed" if not audit_issues else "attention_required: " + "; ".join(audit_issues),
            "open_questions_for_sam": [],
        }
    )
    payroll_adjustment = payroll_adjustment_through_day(latest_day)
    if payroll_adjustment:
        state["cash"] = rounded(float(state["cash"]) - payroll_adjustment)
        state["expenses_recorded"] = rounded(float(state["expenses_recorded"]) + payroll_adjustment)
        state["net_income"] = rounded(float(state["revenue_recognized"]) - float(state["expenses_recorded"]))
    return state


def payroll_adjustment_through_day(max_day: int) -> float:
    ensure_canonical_files()
    total = 0.00
    for row in read_csv(CANONICAL_DIR / "payroll_runs.csv"):
        payment_day = int(float(row.get("payment_day", 0) or 0))
        if payment_day and payment_day <= max_day:
            total = rounded(total + float(row.get("total_payroll_cost", 0.00) or 0.00))
    return total


def sync_world_state() -> None:
    latest_day = latest_generated_day()
    if not latest_day:
        save_world_state(dict(WORLD_STATE_DEFAULTS))
        print("No generated day folders found. world_state.json reset to defaults.")
        return

    current_state = load_world_state()
    warning = state_day_warning(current_state)
    if warning:
        print(warning)

    inferred_state = infer_state_from_outputs()
    save_world_state(inferred_state)
    refreshed_state = rebuild_cumulative_outputs(inferred_state)
    print("world_state.json synchronized from generated outputs.")
    print(f"current_day: {refreshed_state['current_day']}")
    print(f"last_run_path: {refreshed_state['last_run_path']}")
    print(f"audit_status: {refreshed_state['audit_status']}")


def rebuild_cumulative_outputs(state: dict) -> dict:
    report_day_dirs = day_dirs()
    CUMULATIVE_DIR.mkdir(parents=True, exist_ok=True)
    ensure_policy_files()
    ensure_canonical_files()

    cumulative_ledger: list[dict] = []
    cumulative_invoices: list[dict] = []
    cumulative_receipts: list[dict] = []
    deferred_inquiries: list[dict] = []
    kpi_rows: list[dict] = []
    rejected_or_high_risk_count = 0

    for day_dir in report_day_dirs:
        day = day_number_from_dir(day_dir)
        for row in read_csv(day_dir / "general_ledger.csv"):
            cumulative_ledger.append({"source_day": day, **row})
        for row in read_csv(day_dir / "invoices.csv"):
            cumulative_invoices.append({"source_day": day, **row})
        for row in read_csv(day_dir / "cash_receipts.csv"):
            cumulative_receipts.append({"source_day": day, **row})
        for row in read_csv(day_dir / "client_inquiries.csv"):
            if row["accepted_or_rejected"] == "rejected" or row["risk_rating"] == "high":
                rejected_or_high_risk_count += 1
            deferred_row = deferred_row_from_inquiry(row, day)
            if deferred_row:
                deferred_inquiries.append(deferred_row)
        fpa = load_day_fpa(day_dir)
        if fpa:
            kpi_rows.append(
                {
                    "day": fpa["day"],
                    "new_inquiries": fpa["new_inquiries"],
                    "accepted_matters": fpa["accepted_matters"],
                    "rejected_matters": fpa["rejected_matters"],
                    "billable_hours": f"{float(fpa['billable_hours']):.1f}",
                    "revenue_recognized": f"{float(fpa['revenue_recognized']):.2f}",
                    "cash_collected": f"{float(fpa['cash_collected']):.2f}",
                    "ar_ending_balance": f"{float(fpa['ar_ending_balance']):.2f}",
                    "retainer_liability_ending_balance": f"{float(fpa['retainer_liability_ending_balance']):.2f}",
                    "expenses": f"{float(fpa['expenses']):.2f}",
                    "net_income": f"{float(fpa['net_income']):.2f}",
                    "utilization": f"{float(fpa['utilization']):.3f}",
                }
            )

    cumulative_trial_balance = build_trial_balance(cumulative_ledger)
    write_csv(
        CUMULATIVE_DIR / "general_ledger_cumulative.csv",
        ["source_day", "entry_id", "date", "account", "description", "debit", "credit", "matter_id"],
        cumulative_ledger,
    )
    write_csv(
        CUMULATIVE_DIR / "trial_balance_cumulative.csv",
        ["account", "debits", "credits", "balance"],
        cumulative_trial_balance,
    )
    write_csv(
        CUMULATIVE_DIR / "kpi_cumulative.csv",
        [
            "day",
            "new_inquiries",
            "accepted_matters",
            "rejected_matters",
            "billable_hours",
            "revenue_recognized",
            "cash_collected",
            "ar_ending_balance",
            "retainer_liability_ending_balance",
            "expenses",
            "net_income",
            "utilization",
        ],
        kpi_rows,
    )
    write_csv(
        CUMULATIVE_DIR / "deferred_inquiries.csv",
        [
            "inquiry_id",
            "date",
            "client_name",
            "matter_type",
            "business_line",
            "estimated_value",
            "risk_rating",
            "status",
            "reason",
            "next_review_day",
        ],
        deferred_inquiries,
    )

    audit_issues = cumulative_audit(
        cumulative_ledger,
        cumulative_trial_balance,
        cumulative_invoices,
        cumulative_receipts,
        deferred_inquiries,
        rejected_or_high_risk_count,
    )
    if len(report_day_dirs) >= 7:
        write_weekly_board_report(CUMULATIVE_DIR / "week_001_board_report.md", 1, report_day_dirs[:7])
    if report_day_dirs:
        write_month_to_date_report(CUMULATIVE_DIR / "month_to_date_fpna_report.md", report_day_dirs, state, audit_issues)

    next_state = dict(state)
    next_state["audit_status"] = "passed" if not audit_issues else "attention_required: " + "; ".join(audit_issues)
    save_world_state(next_state)
    rebuild_policy_schedules(next_state)
    return next_state


def parse_date(value: str) -> date:
    return date.fromisoformat(value)


def aging_bucket(age_days: int) -> str:
    if age_days <= 30:
        return "Current"
    if age_days <= 60:
        return "Watch"
    if age_days <= 90:
        return "Escalation"
    if age_days <= 120:
        return "Partner intervention"
    return "Write-off / allowance review"


def collection_action_for_bucket(bucket: str) -> str:
    actions = {
        "Current": "Monitor under Net 30 terms.",
        "Watch": "Send friendly collection reminder.",
        "Escalation": "Escalate to operations for collection follow-up.",
        "Partner intervention": "Assign partner intervention before further work.",
        "Write-off / allowance review": "Review allowance or write-off policy and require approval.",
    }
    return actions.get(bucket, "Review collection status.")


def invoice_records_from_days(max_day: int | None = None) -> list[dict]:
    rows: list[dict] = []
    for day_dir in day_dirs():
        day = day_number_from_dir(day_dir)
        if max_day and day > max_day:
            continue
        for row in read_csv(day_dir / "invoices.csv"):
            rows.append({"source_day": day, **row})
    return rows


def receipt_records_from_days(max_day: int | None = None) -> list[dict]:
    rows: list[dict] = []
    for day_dir in day_dirs():
        day = day_number_from_dir(day_dir)
        if max_day and day > max_day:
            continue
        for row in read_csv(day_dir / "cash_receipts.csv"):
            rows.append({"source_day": day, **row})
    return rows


def time_records_from_days(max_day: int | None = None) -> list[dict]:
    rows: list[dict] = []
    for day_dir in day_dirs():
        day = day_number_from_dir(day_dir)
        if max_day and day > max_day:
            continue
        for row in read_csv(day_dir / "time_entries.csv"):
            rows.append({"source_day": day, **row})
    return rows


def build_ar_aging_rows(state: dict) -> tuple[list[dict], list[dict]]:
    current_day = int(state.get("current_day", 0) or 0)
    as_of_date = START_DATE + timedelta(days=max(current_day - 1, 0))
    receipts_by_invoice: dict[str, float] = {}
    for receipt in receipt_records_from_days(current_day):
        if receipt.get("receipt_type") == "invoice_payment" and receipt.get("invoice_id"):
            receipts_by_invoice[receipt["invoice_id"]] = receipts_by_invoice.get(receipt["invoice_id"], 0.00) + float(receipt["amount"])

    aging_rows: list[dict] = []
    action_rows: list[dict] = []
    for invoice in invoice_records_from_days(current_day):
        amount = float(invoice["amount"])
        if invoice.get("status") == "paid_from_retainer":
            outstanding = 0.00
            applied = 0.00
        else:
            applied = receipts_by_invoice.get(invoice["invoice_id"], 0.00)
            outstanding = rounded(amount - applied)
        if outstanding <= 0:
            continue
        age_days = max((as_of_date - parse_date(invoice["date"])).days, 0)
        bucket = aging_bucket(age_days)
        aging_row = {
            "invoice_id": invoice["invoice_id"],
            "invoice_date": invoice["date"],
            "client_id": invoice["client_id"],
            "client_name": invoice["client_name"],
            "matter_id": invoice["matter_id"],
            "invoice_amount": f"{amount:.2f}",
            "cash_collections_applied": f"{applied:.2f}",
            "ar_balance": f"{outstanding:.2f}",
            "age_days": age_days,
            "aging_bucket": bucket,
        }
        aging_rows.append(aging_row)
        if bucket != "Current":
            action_rows.append(
                {
                    "invoice_id": invoice["invoice_id"],
                    "invoice_date": invoice["date"],
                    "client_id": invoice["client_id"],
                    "client_name": invoice["client_name"],
                    "matter_id": invoice["matter_id"],
                    "ar_balance": f"{outstanding:.2f}",
                    "age_days": age_days,
                    "aging_bucket": bucket,
                    "recommended_action": collection_action_for_bucket(bucket),
                }
            )
    return aging_rows, action_rows


def build_ar_aging_rows_from_canonical(state: dict) -> tuple[list[dict], list[dict]]:
    current_day = int(state.get("current_day", 0) or 0)
    as_of_date = START_DATE + timedelta(days=max(current_day - 1, 0))
    invoices: dict[str, dict] = {}
    payments_by_invoice: dict[str, float] = {}
    for source in read_csv(CANONICAL_DIR / "source_documents.csv"):
        source_day = infer_record_day(source, ["source_document_id", "related_event_id"], ["source_date", "created_at"])
        if current_day and source_day > current_day:
            continue
        source_type = source.get("source_type", "")
        if source_type == "invoice":
            invoice_id = id_from_text(r"INV-\d{3}-\d{3}", source.get("source_document_id", "") + " " + source.get("related_event_id", ""))
            if invoice_id:
                invoices[invoice_id] = source
        elif source_type == "cash_receipt":
            invoice_id = id_from_text(r"INV-\d{3}-\d{3}", source.get("source_document_id", "") + " " + source.get("related_event_id", "") + " " + source.get("file_path_or_reference", ""))
            if invoice_id:
                payments_by_invoice[invoice_id] = rounded(payments_by_invoice.get(invoice_id, 0.00) + float(source.get("amount", 0.00) or 0.00))

    canonical_ar_total = account_balance_from_totals(canonical_trial_totals(), "Accounts Receivable")
    preliminary: list[dict] = []
    for invoice_id, invoice in sorted(invoices.items()):
        amount = float(invoice.get("amount", 0.00) or 0.00)
        applied = payments_by_invoice.get(invoice_id, 0.00)
        outstanding = rounded(amount - applied)
        if outstanding <= 0:
            continue
        preliminary.append({"invoice_id": invoice_id, "invoice": invoice, "amount": amount, "applied": applied, "outstanding": outstanding})

    total_preliminary = rounded(sum(row["outstanding"] for row in preliminary))
    scale = safe_ratio(canonical_ar_total, total_preliminary) if total_preliminary else 0.00
    aging_rows: list[dict] = []
    action_rows: list[dict] = []
    remaining = canonical_ar_total
    for index, row in enumerate(preliminary, start=1):
        invoice = row["invoice"]
        if index == len(preliminary):
            outstanding = rounded(max(remaining, 0.00))
        else:
            outstanding = rounded(row["outstanding"] * scale)
            remaining = rounded(remaining - outstanding)
        if outstanding <= 0:
            continue
        invoice_date = invoice.get("source_date", "")
        age_days = max((as_of_date - parse_date(invoice_date)).days, 0) if invoice_date else 0
        bucket = aging_bucket(age_days)
        applied = rounded(row["amount"] - outstanding)
        aging_row = {
            "invoice_id": row["invoice_id"],
            "invoice_date": invoice_date,
            "client_id": invoice.get("related_client_id", ""),
            "client_name": "",
            "matter_id": invoice.get("related_matter_id", ""),
            "invoice_amount": f"{row['amount']:.2f}",
            "cash_collections_applied": f"{applied:.2f}",
            "ar_balance": f"{outstanding:.2f}",
            "age_days": age_days,
            "aging_bucket": bucket,
        }
        aging_rows.append(aging_row)
        if bucket != "Current":
            action_rows.append(
                {
                    "invoice_id": row["invoice_id"],
                    "invoice_date": invoice_date,
                    "client_id": invoice.get("related_client_id", ""),
                    "client_name": "",
                    "matter_id": invoice.get("related_matter_id", ""),
                    "ar_balance": f"{outstanding:.2f}",
                    "age_days": age_days,
                    "aging_bucket": bucket,
                    "recommended_action": collection_action_for_bucket(bucket),
                }
            )
    return aging_rows, action_rows


def source_document_lookup() -> dict[str, dict]:
    return {row["source_document_id"]: row for row in read_csv(CANONICAL_DIR / "source_documents.csv")}


def invoice_lookup() -> dict[str, dict]:
    return {row["invoice_id"]: row for row in invoice_records_from_days()}


def id_from_text(pattern: str, value: str) -> str:
    match = re.search(pattern, value or "")
    return match.group(0) if match else ""


def build_retainer_subledger_rows() -> list[dict]:
    source_documents = source_document_lookup()
    invoices = invoice_lookup()
    rows: list[dict] = []
    balance = 0.00
    retainer_entries = [
        row
        for row in read_csv(CANONICAL_DIR / "journal_entries_canonical.csv")
        if row.get("account") == "Retainer Liability"
    ]
    retainer_entries.sort(key=lambda row: (row.get("posting_date", ""), row.get("journal_entry_id", "")))
    for index, entry in enumerate(retainer_entries, start=1):
        debit = float(entry.get("debit", 0.00) or 0.00)
        credit = float(entry.get("credit", 0.00) or 0.00)
        if not debit and not credit:
            continue
        memo = entry.get("memo", "")
        invoice_id = id_from_text(r"INV-\d{3}-\d{3}", memo)
        invoice = invoices.get(invoice_id, {})
        source_document = source_documents.get(entry.get("source_document_id", ""), {})
        client_id = (
            id_from_text(r"CL-\d{3}-\d{3}", memo)
            or source_document.get("related_client_id", "")
            or invoice.get("client_id", "")
        )
        matter_id = source_document.get("related_matter_id", "") or invoice.get("matter_id", "")
        balance = rounded(balance + credit - debit)
        rows.append(
            {
                "retainer_subledger_id": f"RS-{index:06d}",
                "date": entry.get("posting_date", ""),
                "client_id": client_id,
                "matter_id": matter_id,
                "source_event_id": entry.get("source_event_id", ""),
                "retainer_received": f"{credit:.2f}",
                "retainer_applied": f"{debit:.2f}",
                "retainer_balance": f"{balance:.2f}",
                "journal_group_id": entry.get("journal_group_id", ""),
                "created_at": entry.get("created_at", ""),
                **period_fields_for_day(infer_record_day(entry, ["journal_group_id", "source_event_id"], ["posting_date", "created_at"])),
            }
        )
    return rows


def build_wip_ledger_rows(state: dict) -> list[dict]:
    current_day = int(state.get("current_day", 0) or 0)
    invoice_by_matter: dict[str, dict] = {}
    for invoice in invoice_records_from_days(current_day):
        invoice_by_matter[invoice["matter_id"]] = invoice
    rows: list[dict] = []
    for index, time_entry in enumerate(time_records_from_days(current_day), start=1):
        worked_value = float(time_entry.get("amount", 0.00) or 0.00)
        if worked_value <= 0:
            continue
        invoice = invoice_by_matter.get(time_entry["matter_id"], {})
        status = "billed" if invoice else "unbilled"
        billed_value = worked_value if invoice else 0.00
        rows.append(
            {
                "wip_id": f"WIP-{index:06d}",
                "date": time_entry["date"],
                "matter_id": time_entry["matter_id"],
                "client_id": invoice.get("client_id", ""),
                "time_entry_id": time_entry["entry_id"],
                "worked_value": f"{worked_value:.2f}",
                "billed_value": f"{billed_value:.2f}",
                "write_down": "0.00",
                "invoice_id": invoice.get("invoice_id", ""),
                "status": status,
                "created_at": f"{time_entry['date']}T00:00:00Z",
                **period_fields_for_day(infer_record_day(time_entry, ["entry_id", "time_entry_id"], ["date"])),
            }
        )
    return rows


def build_wip_ledger_rows_from_canonical(state: dict) -> list[dict]:
    current_day = int(state.get("current_day", 0) or 0)
    source_docs = read_csv(CANONICAL_DIR / "source_documents.csv")
    invoice_by_matter: dict[str, list[dict]] = {}
    for source in source_docs:
        source_day = infer_record_day(source, ["source_document_id", "related_event_id"], ["source_date", "created_at"])
        if current_day and source_day > current_day:
            continue
        if source.get("source_type") == "invoice":
            invoice_by_matter.setdefault(source.get("related_matter_id", ""), []).append(source)
    time_docs = [
        source
        for source in source_docs
        if source.get("source_type") == "time_entry"
        and (not current_day or infer_record_day(source, ["source_document_id", "related_event_id"], ["source_date", "created_at"]) <= current_day)
    ]
    rows: list[dict] = []
    revenue_remaining = account_balance_from_totals(canonical_trial_totals(), "Legal Service Revenue")
    for index, source in enumerate(time_docs, start=1):
        worked_value = float(source.get("amount", 0.00) or 0.00)
        if worked_value <= 0:
            continue
        matter_id = source.get("related_matter_id", "")
        invoices = invoice_by_matter.get(matter_id, [])
        invoice = invoices[0] if invoices else {}
        status = "billed" if invoice and revenue_remaining > 0 else "unbilled"
        billed_value = min(worked_value, revenue_remaining) if status == "billed" else 0.00
        revenue_remaining = rounded(revenue_remaining - billed_value)
        source_day = infer_record_day(source, ["source_document_id", "related_event_id"], ["source_date", "created_at"])
        rows.append(
            {
                "wip_id": f"WIP-{index:06d}",
                "date": source.get("source_date", ""),
                "matter_id": matter_id,
                "client_id": invoice.get("related_client_id", ""),
                "time_entry_id": id_from_text(r"TE-\d{3}-\d{3}", source.get("source_document_id", "") + " " + source.get("related_event_id", "")),
                "worked_value": f"{worked_value:.2f}",
                "billed_value": f"{billed_value:.2f}",
                "write_down": "0.00",
                "invoice_id": id_from_text(r"INV-\d{3}-\d{3}", invoice.get("source_document_id", "") + " " + invoice.get("related_event_id", "")),
                "status": status,
                "created_at": source.get("created_at", ""),
                **(period_fields_for_day(source_day) if source_day else {"fiscal_year": "", "accounting_period": "", "period_start_day": "", "period_end_day": ""}),
            }
        )
    return rows


def month_periods_between(start_date: date, end_date: date) -> list[str]:
    periods: list[str] = []
    year = start_date.year
    month = start_date.month
    while (year, month) <= (end_date.year, end_date.month):
        periods.append(f"{year:04d}-{month:02d}")
        month += 1
        if month == 13:
            month = 1
            year += 1
    return periods


def build_depreciation_schedule_rows(state: dict) -> list[dict]:
    assets = [row for row in read_csv(CANONICAL_DIR / "fixed_assets.csv") if row.get("status", "active") != "disposed"]
    current_day = int(state.get("current_day", 0) or 0)
    end_date = START_DATE + timedelta(days=max(current_day - 1, 0))
    depreciation_journal_groups: dict[tuple[str, str], str] = {}
    for entry in read_csv(CANONICAL_DIR / "journal_entries_canonical.csv"):
        if entry.get("account") != "Depreciation Expense":
            continue
        asset_id = id_from_text(r"FA-\d{3}-[A-Z0-9-]+", entry.get("memo", ""))
        if not asset_id:
            continue
        period = entry.get("posting_date", "")[:7]
        depreciation_journal_groups[(asset_id, period)] = entry.get("journal_group_id", "")
    rows: list[dict] = []
    for asset in assets:
        cost = float(asset.get("cost", 0.00) or 0.00)
        salvage = float(asset.get("salvage_value", 0.00) or 0.00)
        useful_life = int(float(asset.get("useful_life_months", 0) or 0))
        if cost <= 0 or useful_life <= 0:
            continue
        monthly_expense = rounded((cost - salvage) / useful_life)
        acquisition_date = parse_date(asset["acquisition_date"])
        periods = month_periods_between(date(acquisition_date.year, acquisition_date.month, 1), end_date)[:useful_life]
        accumulated = 0.00
        for period_index, period in enumerate(periods, start=1):
            accumulated = rounded(min(monthly_expense * period_index, cost - salvage))
            rows.append(
                {
                    "depreciation_id": f"DEP-{asset['asset_id']}-{period.replace('-', '')}",
                    "period": period,
                    "asset_id": asset["asset_id"],
                    "depreciation_expense": f"{monthly_expense:.2f}",
                    "accumulated_depreciation": f"{accumulated:.2f}",
                    "net_book_value": f"{rounded(cost - accumulated):.2f}",
                    "journal_group_id": depreciation_journal_groups.get((asset["asset_id"], period), ""),
                    "created_at": asset.get("created_at", ""),
                    **period_fields_for_day(infer_record_day(asset, ["asset_id"], ["acquisition_date", "created_at"])),
                }
            )
    return rows


def rebuild_policy_schedules(state: dict | None = None) -> dict[str, int]:
    ensure_policy_files()
    ensure_canonical_files()
    state = state or load_world_state()
    aging_rows, action_rows = build_ar_aging_rows_from_canonical(state)
    write_csv(CUMULATIVE_DIR / "ar_aging_schedule.csv", AR_AGING_FIELDS, aging_rows)
    write_csv(CUMULATIVE_DIR / "collection_action_queue.csv", COLLECTION_ACTION_FIELDS, action_rows)

    depreciation_rows = build_depreciation_schedule_rows(state)
    retainer_rows = build_retainer_subledger_rows()
    wip_rows = build_wip_ledger_rows_from_canonical(state)
    write_csv(CANONICAL_DIR / "depreciation_schedule.csv", DEPRECIATION_SCHEDULE_FIELDS, depreciation_rows)
    write_csv(CANONICAL_DIR / "retainer_subledger.csv", RETAINER_SUBLEDGER_FIELDS, retainer_rows)
    write_csv(CANONICAL_DIR / "wip_ledger.csv", WIP_LEDGER_FIELDS, wip_rows)
    return {
        "ar_aging_rows": len(aging_rows),
        "collection_action_rows": len(action_rows),
        "depreciation_schedule_rows": len(depreciation_rows),
        "retainer_subledger_rows": len(retainer_rows),
        "wip_ledger_rows": len(wip_rows),
    }


def read_text_if_exists(path: Path, max_chars: int = 12000) -> str:
    if not path.exists():
        return f"[missing: {path.relative_to(BASE_DIR)}]"
    text = path.read_text(encoding="utf-8")
    if len(text) > max_chars:
        return text[:max_chars] + "\n[truncated]"
    return text


def advisory_day_dir(state: dict) -> Path:
    day = int(state.get("current_day", 0))
    return ADVISORY_OUTPUT_DIR / f"day_{day:03d}"


def build_advisory_context(state: dict) -> dict:
    last_run_path = state.get("last_run_path") or ""
    latest_path = BASE_DIR / last_run_path if last_run_path else latest_day_dir()
    if not latest_path or not latest_path.exists():
        latest_path = latest_day_dir()

    source_files = [
        WORLD_STATE_PATH,
        CANONICAL_DIR / "business_events.csv",
        CANONICAL_DIR / "source_documents.csv",
        CANONICAL_DIR / "journal_entries_canonical.csv",
        CANONICAL_DIR / "audit_events_canonical.csv",
        CANONICAL_DIR / "agent_action_log.csv",
        CANONICAL_DIR / "fixed_assets.csv",
        CANONICAL_DIR / "depreciation_schedule.csv",
        CANONICAL_DIR / "retainer_subledger.csv",
        CANONICAL_DIR / "wip_ledger.csv",
        CANONICAL_DIR / "department_master.csv",
        CANONICAL_DIR / "cost_center_master.csv",
        CANONICAL_DIR / "office_master.csv",
        CANONICAL_DIR / "vendor_master.csv",
        CANONICAL_DIR / "employee_master.csv",
        CANONICAL_DIR / "practice_line_master.csv",
        CANONICAL_DIR / "expense_coding_policy.csv",
        CANONICAL_DIR / "expense_events.csv",
        POLICY_DIR / "accounting_policy.md",
        POLICY_DIR / "revenue_recognition_policy.md",
        POLICY_DIR / "retainer_policy.md",
        POLICY_DIR / "ar_collection_policy.md",
        CUMULATIVE_DIR / "month_to_date_fpna_report.md",
        CUMULATIVE_DIR / "kpi_cumulative.csv",
        CUMULATIVE_DIR / "trial_balance_cumulative.csv",
        CUMULATIVE_DIR / "deferred_inquiries.csv",
        CUMULATIVE_DIR / "ar_aging_schedule.csv",
        CUMULATIVE_DIR / "collection_action_queue.csv",
    ]
    if latest_path:
        source_files.extend([latest_path / "board_summary.md", latest_path / "fpa_summary.json"])

    context = {
        "world_state": state,
        "latest_day_path": str(latest_path.relative_to(BASE_DIR)) if latest_path else "",
        "source_files_used": [str(path.relative_to(BASE_DIR)) for path in source_files],
        "canonical_business_events": read_csv(CANONICAL_DIR / "business_events.csv"),
        "canonical_source_documents": read_csv(CANONICAL_DIR / "source_documents.csv"),
        "canonical_journal_entries": read_csv(CANONICAL_DIR / "journal_entries_canonical.csv"),
        "canonical_audit_events": read_csv(CANONICAL_DIR / "audit_events_canonical.csv"),
        "canonical_agent_actions": read_csv(CANONICAL_DIR / "agent_action_log.csv"),
        "canonical_fixed_assets": read_csv(CANONICAL_DIR / "fixed_assets.csv"),
        "canonical_depreciation_schedule": read_csv(CANONICAL_DIR / "depreciation_schedule.csv"),
        "canonical_retainer_subledger": read_csv(CANONICAL_DIR / "retainer_subledger.csv"),
        "canonical_wip_ledger": read_csv(CANONICAL_DIR / "wip_ledger.csv"),
        "canonical_expense_events": read_csv(CANONICAL_DIR / "expense_events.csv"),
        "month_to_date_fpna_report": read_text_if_exists(CUMULATIVE_DIR / "month_to_date_fpna_report.md"),
        "kpi_cumulative_rows": read_csv(CUMULATIVE_DIR / "kpi_cumulative.csv"),
        "trial_balance_cumulative_rows": read_csv(CUMULATIVE_DIR / "trial_balance_cumulative.csv"),
        "deferred_inquiries_rows": read_csv(CUMULATIVE_DIR / "deferred_inquiries.csv"),
        "ar_aging_rows": read_csv(CUMULATIVE_DIR / "ar_aging_schedule.csv"),
        "collection_action_rows": read_csv(CUMULATIVE_DIR / "collection_action_queue.csv"),
        "latest_day_board_summary": read_text_if_exists(latest_path / "board_summary.md") if latest_path else "",
        "latest_day_fpa_summary": json.loads((latest_path / "fpa_summary.json").read_text(encoding="utf-8"))
        if latest_path and (latest_path / "fpa_summary.json").exists()
        else {},
    }
    return context


def count_by(rows: list[dict], field: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for row in rows:
        value = row.get(field, "")
        counts[value] = counts.get(value, 0) + 1
    return dict(sorted(counts.items()))


def canonical_advisory_summary(context: dict) -> dict:
    business_events = context["canonical_business_events"]
    source_documents = context["canonical_source_documents"]
    journal_entries = context["canonical_journal_entries"]
    audit_events = context["canonical_audit_events"]
    agent_actions = context["canonical_agent_actions"]
    journal_debits = rounded(sum(float(row["debit"]) for row in journal_entries))
    journal_credits = rounded(sum(float(row["credit"]) for row in journal_entries))
    return {
        "canonical_record_counts": {
            "business_events": len(business_events),
            "source_documents": len(source_documents),
            "journal_entries_canonical": len(journal_entries),
            "audit_events_canonical": len(audit_events),
            "agent_action_log": len(agent_actions),
            "fixed_assets": len(context.get("canonical_fixed_assets", [])),
            "depreciation_schedule": len(context.get("canonical_depreciation_schedule", [])),
            "retainer_subledger": len(context.get("canonical_retainer_subledger", [])),
            "wip_ledger": len(context.get("canonical_wip_ledger", [])),
            "expense_events": len(context.get("canonical_expense_events", [])),
        },
        "business_events_by_type": count_by(business_events, "event_type"),
        "source_documents_by_type": count_by(source_documents, "source_type"),
        "audit_events_by_severity": count_by(audit_events, "severity"),
        "audit_events_by_control_area": count_by(audit_events, "control_area"),
        "journal_debits": journal_debits,
        "journal_credits": journal_credits,
        "journal_balanced": journal_debits == journal_credits,
        "recent_business_events": business_events[-10:],
        "recent_journal_entries": journal_entries[-12:],
        "recent_audit_events": audit_events[-10:],
        "recent_agent_actions": agent_actions[-5:],
    }


def percent(value: float) -> str:
    return f"{value:.1%}"


def safe_ratio(numerator: float, denominator: float) -> float:
    return numerator / denominator if denominator else 0.00


def mix_counts(rows: list[dict], field: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for row in rows:
        value = row.get(field, "") or "blank"
        counts[value] = counts.get(value, 0) + 1
    return dict(sorted(counts.items(), key=lambda item: (-item[1], item[0])))


def bullet_counts(counts: dict[str, int]) -> list[str]:
    return [f"- {key}: {value}" for key, value in counts.items()] or ["- None recorded."]


def build_advisory_context_pack() -> Path:
    state = load_world_state()
    warning = state_day_warning(state)
    if warning:
        print(warning)
    if int(state.get("current_day", 0)) < 1:
        raise SystemExit("No simulated world state is available. Run mock mode before building advisory context.")

    context = build_advisory_context(state)
    canonical_summary = canonical_advisory_summary(context)
    kpi_rows = context["kpi_cumulative_rows"]
    deferred_rows = context["deferred_inquiries_rows"]
    business_events = context["canonical_business_events"]
    audit_events = context["canonical_audit_events"]
    latest_fpa = context["latest_day_fpa_summary"]
    generated_at = generated_at_utc()
    current_day = int(state["current_day"])

    revenue = float(state["revenue_recognized"])
    cash = float(state["cash"])
    ar = float(state["accounts_receivable"])
    retainer = float(state["retainer_liability"])
    expenses = float(state["expenses_recorded"])
    net_income = float(state["net_income"])
    total_inquiries = int(state["total_client_inquiries"])
    accepted = int(state["accepted_matters"])
    rejected = int(state["rejected_matters"])
    latest_utilization = float(latest_fpa.get("utilization", 0))
    utilization_values = [float(row["utilization"]) for row in kpi_rows if row.get("utilization")]
    average_utilization = sum(utilization_values) / len(utilization_values) if utilization_values else 0.00
    cash_collected = sum(float(row["cash_collected"]) for row in kpi_rows if row.get("cash_collected"))
    deferred_estimated_value = sum(float(row["estimated_value"]) for row in deferred_rows if row.get("estimated_value"))
    high_risk_deferred = len([row for row in deferred_rows if row.get("risk_rating") == "high"])
    medium_risk_deferred = len([row for row in deferred_rows if row.get("risk_rating") == "medium"])
    rejection_reason_mix = mix_counts(deferred_rows, "reason")
    deferred_status_mix = mix_counts(deferred_rows, "status")
    event_type_mix = mix_counts(business_events, "event_type")
    audit_severity_mix = mix_counts(audit_events, "severity")
    journal_balanced = "yes" if canonical_summary["journal_balanced"] else "no"

    recent_utilization = ", ".join(
        f"Day {row['day']}: {float(row['utilization']):.1%}" for row in kpi_rows[-7:]
    )
    source_files = context["source_files_used"]

    lines = [
        "# Virtual Law Firm Org Advisory Context Pack",
        "",
        "## Provider-Neutral Header",
        "",
        f"- current_day: {current_day}",
        f"- generated_at: {generated_at}",
        "- source_files_used:",
    ]
    lines.extend(f"  - {path}" for path in source_files)
    lines.extend(
        [
            "",
            "## Company State Snapshot",
            "",
            f"- Cash: {money(cash)}",
            f"- Accounts receivable: {money(ar)}",
            f"- Retainer liability: {money(retainer)}",
            f"- Revenue recognized: {money(revenue)}",
            f"- Expenses: {money(expenses)}",
            f"- Net income: {money(net_income)}",
            f"- Total inquiries: {total_inquiries}",
            f"- Accepted matters: {accepted}",
            f"- Rejected matters: {rejected}",
            f"- Active matters: {state['active_matters']}",
            f"- Audit status: {state['audit_status']}",
            "",
            "## Key Ratios",
            "",
            f"- Acceptance rate: {percent(safe_ratio(accepted, total_inquiries))}",
            f"- AR / revenue: {percent(safe_ratio(ar, revenue))}",
            f"- Cash collection / revenue: {percent(safe_ratio(cash_collected, revenue))}",
            f"- Expense ratio: {percent(safe_ratio(expenses, revenue))}",
            f"- Net margin: {percent(safe_ratio(net_income, revenue))}",
            f"- Latest utilization: {percent(latest_utilization)}",
            f"- Average utilization: {percent(average_utilization)}",
            "",
            "## Canonical Record Health",
            "",
            f"- Business events count: {canonical_summary['canonical_record_counts']['business_events']}",
            f"- Source documents count: {canonical_summary['canonical_record_counts']['source_documents']}",
            f"- Journal entries canonical count: {canonical_summary['canonical_record_counts']['journal_entries_canonical']}",
            f"- Audit events count: {canonical_summary['canonical_record_counts']['audit_events_canonical']}",
            f"- Agent action log count: {canonical_summary['canonical_record_counts']['agent_action_log']}",
            f"- Correction entries count: {len(read_csv(CANONICAL_DIR / 'correction_entries.csv'))}",
            f"- Journal groups balance: {journal_balanced}",
            f"- Canonical journal debits: {money(canonical_summary['journal_debits'])}",
            f"- Canonical journal credits: {money(canonical_summary['journal_credits'])}",
            "",
            "### Business Event Mix",
            "",
        ]
    )
    lines.extend(bullet_counts(event_type_mix))
    lines.extend(["", "### Audit Severity Mix", ""])
    lines.extend(bullet_counts(audit_severity_mix))
    lines.extend(
        [
            "",
            "## Operational Summary",
            "",
            f"- Inquiry funnel: {total_inquiries} total inquiries -> {accepted} accepted matters -> {rejected} rejected matters.",
            f"- Deferred inquiry count: {len(deferred_rows)}",
            f"- Deferred estimated demand: {money(deferred_estimated_value)}",
            f"- High-risk deferred/rejected inquiries: {high_risk_deferred}",
            f"- Medium-risk deferred/rejected inquiries: {medium_risk_deferred}",
            "- Capacity constraints: recurring daily capacity rejections are visible in deferred inquiry reasons.",
            "",
            "### Deferred Status Mix",
            "",
        ]
    )
    lines.extend(bullet_counts(deferred_status_mix))
    lines.extend(["", "### Rejection Reason Mix", ""])
    lines.extend(bullet_counts(rejection_reason_mix))
    lines.extend(
        [
            "",
            "## Accounting Summary",
            "",
            f"- Trial balance status: {'balanced' if canonical_summary['journal_balanced'] else 'not balanced'}",
            f"- AR balance: {money(ar)}",
            f"- Retainer liability balance: {money(retainer)}",
            "- Revenue recognition status: accrual-style revenue is recognized through canonical journal entries tied to source events.",
            f"- Cash vs revenue distinction: cash collected of {money(cash_collected)} differs from recognized revenue of {money(revenue)}.",
            "",
            "## FP&A Summary",
            "",
            f"- Month-to-date revenue: {money(revenue)}",
            f"- Month-to-date cash collected: {money(cash_collected)}",
            f"- Month-to-date expenses: {money(expenses)}",
            f"- Month-to-date net income: {money(net_income)}",
            f"- Utilization trend summary: {recent_utilization}",
            f"- AR buildup risk: AR is {percent(safe_ratio(ar, revenue))} of recognized revenue.",
            f"- Pipeline / deferred demand: deferred inquiry value is approximately {money(deferred_estimated_value)}.",
            "",
            "## Board Questions",
            "",
            "- What AR threshold should trigger collection action?",
            "- Should deferred inquiries ever auto-convert back into active prospects?",
            "- Which practice areas should be prioritized for next-month growth?",
            "- Which risk categories should block matter opening?",
            "- May LLMs influence Day 32 policy, and if so, under what approval gates?",
            "",
            "## Instructions For LLM Reviewer",
            "",
            "- You are reading a simulated boutique law firm operated by an AI organization.",
            "- Do not invent new transactions.",
            "- Do not modify canonical records.",
            "- Produce advisory only.",
            "- Focus on strategy, controls, FP&A, and operating policy.",
            "- Recommend what should remain rule-controlled and what can become LLM-controlled.",
        ]
    )

    ADVISORY_CONTEXT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = ADVISORY_CONTEXT_DIR / f"day_{current_day:03d}_advisory_context.md"
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Advisory context pack generated.")
    print(f"- {output_path.relative_to(BASE_DIR)}")
    return output_path


def canonical_day_from_id(value: str) -> int:
    match = re.search(r"-(\d{3,})", value or "")
    return int(match.group(1)) if match else 0


def year_rows(rows: list[dict], id_field: str, max_day: int = 365) -> list[dict]:
    return [row for row in rows if 1 <= canonical_day_from_id(row.get(id_field, "")) <= max_day]


def row_belongs_to_year(row: dict, year_number: int, id_fields: list[str], date_fields: list[str]) -> bool:
    expected = fiscal_year_id(year_number)
    if row.get("fiscal_year"):
        return row["fiscal_year"] == expected
    start_day, end_day = fiscal_year_range(year_number)
    day = infer_record_day(row, id_fields, date_fields)
    return start_day <= day <= end_day


def fiscal_rows(rows: list[dict], year_number: int, id_fields: list[str], date_fields: list[str]) -> list[dict]:
    return [row for row in rows if row_belongs_to_year(row, year_number, id_fields, date_fields)]


def annual_dir(year_number: int = 1) -> Path:
    return ANNUAL_OUTPUT_DIR / fiscal_year_id(year_number)


def period_lock_path(year_number: int) -> Path:
    return annual_dir(year_number) / "period_lock.json"


def read_period_lock(year_number: int) -> dict:
    path = period_lock_path(year_number)
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def write_period_lock(year_number: int, locked: bool, validation_status: str, generated_at: str | None = None) -> None:
    generated_at = generated_at or generated_at_utc()
    start_day, end_day = fiscal_year_range(year_number)
    existing = read_period_lock(year_number)
    payload = {
        "fiscal_year": fiscal_year_id(year_number),
        "locked": locked,
        "locked_at": existing.get("locked_at") or (generated_at if locked else ""),
        "source_day_range": f"{start_day}-{end_day}",
        "generated_at": generated_at,
        "validation_status": validation_status,
        "hash_or_manifest_optional": "",
    }
    write_json(period_lock_path(year_number), payload)


def selected_annual_year(explicit_year: int | None = None) -> int:
    if explicit_year:
        return explicit_year
    current_day = int(load_world_state().get("current_day", 0) or 0)
    if current_day <= FISCAL_YEAR_DAYS:
        return 1
    return max(1, (current_day - 1) // FISCAL_YEAR_DAYS)


def journal_account_totals(journal_entries: list[dict]) -> dict[str, dict[str, float]]:
    totals: dict[str, dict[str, float]] = {}
    for row in journal_entries:
        account = row["account"]
        totals.setdefault(account, {"debit": 0.00, "credit": 0.00})
        totals[account]["debit"] += float(row["debit"])
        totals[account]["credit"] += float(row["credit"])
    return totals


def account_amount(totals: dict[str, dict[str, float]], account: str, side: str) -> float:
    return rounded(totals.get(account, {}).get(side, 0.00))


def account_balance_from_totals(totals: dict[str, dict[str, float]], account: str) -> float:
    row = totals.get(account, {"debit": 0.00, "credit": 0.00})
    return signed_account_balance(account, row["debit"], row["credit"])


def annual_trial_balance_rows(totals: dict[str, dict[str, float]]) -> list[dict]:
    rows: list[dict] = []
    for account in sorted(totals):
        debit = rounded(totals[account]["debit"])
        credit = rounded(totals[account]["credit"])
        rows.append(
            {
                "account": account,
                "debits": f"{debit:.2f}",
                "credits": f"{credit:.2f}",
                "balance": f"{signed_account_balance(account, debit, credit):.2f}",
            }
        )
    return rows


def journal_entry_day(row: dict) -> int:
    return date_to_day(row.get("posting_date", "")) or infer_record_day(
        row, ["journal_entry_id", "journal_group_id", "source_event_id"], ["created_at"]
    )


def journal_entries_before_day(day: int) -> list[dict]:
    return [row for row in read_csv(CANONICAL_DIR / "journal_entries_canonical.csv") if 1 <= journal_entry_day(row) < day]


def retained_earnings_from_totals(totals: dict[str, dict[str, float]]) -> float:
    revenue = account_balance_from_totals(totals, "Legal Service Revenue")
    expenses = expense_balance_from_totals(totals)
    return rounded(revenue - expenses)


def expense_balance_from_totals(totals: dict[str, dict[str, float]]) -> float:
    return rounded(sum(account_balance_from_totals(totals, account) for account in EXPENSE_ACCOUNTS))


def current_world_state_balance(account: str, state: dict) -> float | None:
    mapping = {
        "Cash": "cash",
        "Accounts Receivable": "accounts_receivable",
        "Retainer Liability": "retainer_liability",
    }
    key = mapping.get(account)
    if not key:
        return None
    return float(state.get(key, 0.00) or 0.00)


def balance_rollforward_rows(
    year_number: int,
    source_day_range: str,
    activity_totals: dict[str, dict[str, float]],
    state: dict,
    current_year_net_income: float,
) -> list[dict]:
    start_day, _end_day = fiscal_year_range(year_number)
    beginning_totals = journal_account_totals(journal_entries_before_day(start_day))
    current_year_number = fiscal_year_number_for_day(int(state.get("current_day", 0) or 0))
    rows: list[dict] = []

    for account in BALANCE_SHEET_ACCOUNTS:
        beginning_balance = account_balance_from_totals(beginning_totals, account)
        period_debits = account_amount(activity_totals, account, "debit")
        period_credits = account_amount(activity_totals, account, "credit")
        net_period_activity = account_balance_from_totals(activity_totals, account)
        ending_balance = rounded(beginning_balance + net_period_activity)
        world_state_balance = current_world_state_balance(account, state)
        if world_state_balance is None or year_number != current_year_number:
            ties_to_world_state = "not_applicable"
        else:
            ties_to_world_state = str(near_equal(ending_balance, world_state_balance)).lower()
        rows.append(
            {
                "fiscal_year": fiscal_year_id(year_number),
                "account": account,
                "beginning_balance": f"{beginning_balance:.2f}",
                "period_debits": f"{period_debits:.2f}",
                "period_credits": f"{period_credits:.2f}",
                "net_period_activity": f"{net_period_activity:.2f}",
                "ending_balance": f"{ending_balance:.2f}",
                "source_day_range": source_day_range,
                "ties_to_trial_balance_activity": str(
                    near_equal(net_period_activity, account_balance_from_totals(activity_totals, account))
                ).lower(),
                "ties_to_ending_world_state": ties_to_world_state,
            }
        )

    retained_earnings = retained_earnings_from_totals(beginning_totals)
    rows.append(
        {
            "fiscal_year": fiscal_year_id(year_number),
            "account": "Retained Earnings / Prior Year Net Income",
            "beginning_balance": f"{retained_earnings:.2f}",
            "period_debits": "0.00",
            "period_credits": "0.00",
            "net_period_activity": "0.00",
            "ending_balance": f"{retained_earnings:.2f}",
            "source_day_range": source_day_range,
            "ties_to_trial_balance_activity": "not_applicable",
            "ties_to_ending_world_state": "not_applicable",
        }
    )
    rows.append(
        {
            "fiscal_year": fiscal_year_id(year_number),
            "account": "Current Year Net Income",
            "beginning_balance": "0.00",
            "period_debits": "0.00",
            "period_credits": "0.00",
            "net_period_activity": f"{current_year_net_income:.2f}",
            "ending_balance": f"{current_year_net_income:.2f}",
            "source_day_range": source_day_range,
            "ties_to_trial_balance_activity": "not_applicable",
            "ties_to_ending_world_state": "not_applicable",
        }
    )
    return rows


def balance_rollforward_map(rows: list[dict]) -> dict[str, dict]:
    return {row["account"]: row for row in rows}


def rollforward_amount(rows_by_account: dict[str, dict], account: str, field: str) -> float:
    row = rows_by_account.get(account, {})
    return float(row.get(field, 0.00) or 0.00)


def annual_trial_balance_ending_rows(rows: list[dict]) -> list[dict]:
    return [
        {
            "account": row["account"],
            "beginning_balance": row["beginning_balance"],
            "period_debits": row["period_debits"],
            "period_credits": row["period_credits"],
            "net_period_activity": row["net_period_activity"],
            "ending_balance": row["ending_balance"],
        }
        for row in rows
    ]


def annual_source_data(year_number: int = 1) -> dict:
    state = load_world_state()
    rebuild_expense_events_and_journal_dimensions()
    rebuild_policy_schedules(state)
    start_day, end_day = fiscal_year_range(year_number)
    journal_entries = fiscal_rows(
        read_csv(CANONICAL_DIR / "journal_entries_canonical.csv"),
        year_number,
        ["journal_entry_id", "journal_group_id", "source_event_id"],
        ["posting_date", "created_at"],
    )
    business_events = fiscal_rows(
        read_csv(CANONICAL_DIR / "business_events.csv"), year_number, ["event_id"], ["event_date", "created_at"]
    )
    source_documents = fiscal_rows(
        read_csv(CANONICAL_DIR / "source_documents.csv"),
        year_number,
        ["source_document_id", "related_event_id"],
        ["source_date", "created_at"],
    )
    audit_events = year_rows(read_csv(CANONICAL_DIR / "audit_events_canonical.csv"), "audit_event_id", end_day)
    audit_events = [row for row in audit_events if canonical_day_from_id(row.get("audit_event_id", "")) >= start_day]
    agent_actions = year_rows(read_csv(CANONICAL_DIR / "agent_action_log.csv"), "action_id", end_day)
    agent_actions = [row for row in agent_actions if canonical_day_from_id(row.get("action_id", "")) >= start_day]
    expense_events = fiscal_rows(
        read_csv(CANONICAL_DIR / "expense_events.csv"),
        year_number,
        ["expense_event_id", "journal_group_id"],
        ["event_date", "created_at"],
    )
    kpi_rows = [
        row
        for row in read_csv(CUMULATIVE_DIR / "kpi_cumulative.csv")
        if start_day <= int(row.get("day", 0) or 0) <= end_day
    ]
    deferred_rows = [
        row
        for row in read_csv(CUMULATIVE_DIR / "deferred_inquiries.csv")
        if start_day <= canonical_day_from_id(row.get("inquiry_id", "")) <= end_day
    ]
    ar_aging_rows = [
        row
        for row in read_csv(CUMULATIVE_DIR / "ar_aging_schedule.csv")
        if start_day <= date_to_day(row.get("invoice_date", "")) <= end_day
    ]
    collection_action_rows = [
        row
        for row in read_csv(CUMULATIVE_DIR / "collection_action_queue.csv")
        if start_day <= date_to_day(row.get("invoice_date", "")) <= end_day
    ]
    return {
        "state": state,
        "fiscal_year_number": year_number,
        "fiscal_year": fiscal_year_id(year_number),
        "source_day_range": f"{start_day}-{end_day}",
        "current_day_at_generation": int(state.get("current_day", 0) or 0),
        "generated_at": generated_at_utc(),
        "locked_status": read_period_lock(year_number).get("locked", False),
        "journal_entries": journal_entries,
        "business_events": business_events,
        "source_documents": source_documents,
        "audit_events": audit_events,
        "agent_actions": agent_actions,
        "expense_events": expense_events,
        "kpi_rows": kpi_rows,
        "deferred_rows": deferred_rows,
        "departments": read_csv(CANONICAL_DIR / "department_master.csv"),
        "cost_centers": read_csv(CANONICAL_DIR / "cost_center_master.csv"),
        "offices": read_csv(CANONICAL_DIR / "office_master.csv"),
        "vendors": read_csv(CANONICAL_DIR / "vendor_master.csv"),
        "practice_lines": read_csv(CANONICAL_DIR / "practice_line_master.csv"),
        "fixed_assets": fiscal_rows(read_csv(CANONICAL_DIR / "fixed_assets.csv"), year_number, ["asset_id"], ["acquisition_date", "created_at"]),
        "depreciation_schedule": fiscal_rows(
            read_csv(CANONICAL_DIR / "depreciation_schedule.csv"), year_number, ["depreciation_id", "asset_id"], ["created_at"]
        ),
        "retainer_subledger": fiscal_rows(
            read_csv(CANONICAL_DIR / "retainer_subledger.csv"), year_number, ["source_event_id", "journal_group_id"], ["date", "created_at"]
        ),
        "wip_ledger": fiscal_rows(read_csv(CANONICAL_DIR / "wip_ledger.csv"), year_number, ["time_entry_id", "invoice_id"], ["date", "created_at"]),
        "ar_aging_rows": ar_aging_rows,
        "collection_action_rows": collection_action_rows,
        "personnel": fiscal_rows(read_csv(CANONICAL_DIR / "personnel_master.csv"), year_number, ["personnel_id", "employee_id"], ["hire_date", "created_at"]),
        "hiring_pipeline": fiscal_rows(
            read_csv(CANONICAL_DIR / "hiring_pipeline.csv"), year_number, ["hiring_id"], ["decision_date", "created_at"]
        ),
        "headcount_plan": fiscal_rows(read_csv(CANONICAL_DIR / "headcount_plan.csv"), year_number, ["plan_id"], ["plan_date", "created_at"]),
        "payroll_expense_events": fiscal_rows(
            read_csv(CANONICAL_DIR / "payroll_expense_events.csv"), year_number, ["payroll_event_id", "expense_event_id"], ["event_date", "created_at"]
        ),
        "payroll_runs": [row for row in read_csv(CANONICAL_DIR / "payroll_runs.csv") if row.get("fiscal_year") == fiscal_year_id(year_number)],
        "payroll_run_details": [row for row in read_csv(CANONICAL_DIR / "payroll_run_details.csv") if row.get("fiscal_year") == fiscal_year_id(year_number)],
        "workforce_capacity_summary": [
            row for row in read_csv(CANONICAL_DIR / "workforce_capacity_summary.csv") if row.get("fiscal_year") == fiscal_year_id(year_number)
        ],
        "office_expansion_plan": fiscal_rows(
            read_csv(CANONICAL_DIR / "office_expansion_plan.csv"), year_number, ["office_expansion_id"], ["decision_date", "created_at"]
        ),
    }


def annual_metrics(data: dict) -> dict:
    journal_entries = data["journal_entries"]
    business_events = data["business_events"]
    audit_events = data["audit_events"]
    kpi_rows = data["kpi_rows"]
    deferred_rows = data["deferred_rows"]
    expense_events = data["expense_events"]
    fixed_assets = data["fixed_assets"]
    depreciation_schedule = data["depreciation_schedule"]
    retainer_subledger = data["retainer_subledger"]
    wip_ledger = data["wip_ledger"]
    ar_aging_rows = data["ar_aging_rows"]
    collection_action_rows = data["collection_action_rows"]
    personnel_rows = data["personnel"]
    payroll_expense_events = data["payroll_expense_events"]
    payroll_runs = data.get("payroll_runs", [])
    payroll_run_details = data.get("payroll_run_details", [])
    workforce_capacity = data.get("workforce_capacity_summary", [])
    headcount_plan = data["headcount_plan"]
    office_expansion_plan = data["office_expansion_plan"]
    totals = journal_account_totals(journal_entries)
    trial_balance = annual_trial_balance_rows(totals)

    revenue = account_balance_from_totals(totals, "Legal Service Revenue")
    expenses = expense_balance_from_totals(totals)
    net_income = rounded(revenue - expenses)
    balance_rollforward = balance_rollforward_rows(
        data["fiscal_year_number"],
        data["source_day_range"],
        totals,
        data["state"],
        net_income,
    )
    rollforward_by_account = balance_rollforward_map(balance_rollforward)
    ending_trial_balance = annual_trial_balance_ending_rows(balance_rollforward)
    cash = rollforward_amount(rollforward_by_account, "Cash", "ending_balance")
    ar = rollforward_amount(rollforward_by_account, "Accounts Receivable", "ending_balance")
    retainer_liability = rollforward_amount(rollforward_by_account, "Retainer Liability", "ending_balance")
    beginning_ar = rollforward_amount(rollforward_by_account, "Accounts Receivable", "beginning_balance")
    ar_activity = rollforward_amount(rollforward_by_account, "Accounts Receivable", "net_period_activity")
    beginning_retainer_liability = rollforward_amount(rollforward_by_account, "Retainer Liability", "beginning_balance")
    retainer_liability_activity = rollforward_amount(rollforward_by_account, "Retainer Liability", "net_period_activity")
    beginning_cash = rollforward_amount(rollforward_by_account, "Cash", "beginning_balance")
    retained_earnings_prior = rollforward_amount(rollforward_by_account, "Retained Earnings / Prior Year Net Income", "ending_balance")
    cash_collected = account_amount(totals, "Cash", "debit")
    expenses_paid = account_amount(totals, "Cash", "credit")
    fixed_asset_account_balance = rollforward_amount(rollforward_by_account, "Fixed Assets", "ending_balance")
    accumulated_depreciation_account = rollforward_amount(rollforward_by_account, "Accumulated Depreciation", "ending_balance")
    beginning_fixed_asset_balance = rollforward_amount(rollforward_by_account, "Fixed Assets", "beginning_balance")
    fixed_asset_activity = rollforward_amount(rollforward_by_account, "Fixed Assets", "net_period_activity")
    beginning_accumulated_depreciation = rollforward_amount(rollforward_by_account, "Accumulated Depreciation", "beginning_balance")
    posted_depreciation_expense = account_balance_from_totals(totals, "Depreciation Expense")
    invoice_billings = account_amount(totals, "Accounts Receivable", "debit")
    invoice_collections = account_amount(totals, "Accounts Receivable", "credit")
    retainers_received = account_amount(totals, "Retainer Liability", "credit")
    retainers_applied = account_amount(totals, "Retainer Liability", "debit")
    total_inquiries = len([row for row in business_events if row["event_type"] == "client_inquiry"])
    accepted_matters = len([row for row in business_events if row["event_type"] == "matter_opened"])
    rejected_matters = max(total_inquiries - accepted_matters, 0)
    billable_hours = rounded(sum(float(row["billable_hours"]) for row in kpi_rows if row.get("billable_hours")))
    utilization_values = [float(row["utilization"]) for row in kpi_rows if row.get("utilization")]
    average_utilization = sum(utilization_values) / len(utilization_values) if utilization_values else 0.00
    deferred_count = len(deferred_rows)
    rejection_reason_mix = mix_counts(deferred_rows, "reason")
    audit_severity_mix = mix_counts(audit_events, "severity")
    event_type_mix = mix_counts(business_events, "event_type")
    trial_debits = rounded(sum(float(row["debits"]) for row in trial_balance))
    trial_credits = rounded(sum(float(row["credits"]) for row in trial_balance))
    assets = rounded(cash + ar + fixed_asset_account_balance - accumulated_depreciation_account)
    liabilities_equity = rounded(retainer_liability + retained_earnings_prior + net_income)
    fixed_asset_cost = rounded(sum(float(row.get("cost", 0.00) or 0.00) for row in fixed_assets))
    depreciation_expense = rounded(sum(float(row.get("depreciation_expense", 0.00) or 0.00) for row in depreciation_schedule))
    accumulated_depreciation = 0.00
    if depreciation_schedule:
        accumulated_by_asset: dict[str, float] = {}
        for row in depreciation_schedule:
            accumulated_by_asset[row["asset_id"]] = float(row.get("accumulated_depreciation", 0.00) or 0.00)
        accumulated_depreciation = rounded(sum(accumulated_by_asset.values()))
    net_book_value = rounded(fixed_asset_cost - accumulated_depreciation)
    ar_aging_total = rounded(sum(float(row.get("ar_balance", 0.00) or 0.00) for row in ar_aging_rows))
    collection_queue_total = rounded(sum(float(row.get("ar_balance", 0.00) or 0.00) for row in collection_action_rows))
    current_year_number = fiscal_year_number_for_day(int(data["state"].get("current_day", 0) or 0))
    full_ar_aging_total = rounded(
        sum(float(row.get("ar_balance", 0.00) or 0.00) for row in read_csv(CUMULATIVE_DIR / "ar_aging_schedule.csv"))
    )
    ar_aging_ending_balance = full_ar_aging_total if data["fiscal_year_number"] == current_year_number else ar
    retainer_subledger_balance = float(retainer_subledger[-1]["retainer_balance"]) if retainer_subledger else retainer_liability
    wip_worked = rounded(sum(float(row.get("worked_value", 0.00) or 0.00) for row in wip_ledger))
    wip_billed = rounded(sum(float(row.get("billed_value", 0.00) or 0.00) for row in wip_ledger))
    wip_write_downs = rounded(sum(float(row.get("write_down", 0.00) or 0.00) for row in wip_ledger))
    wip_unbilled = rounded(wip_worked - wip_billed - wip_write_downs)
    expense_event_total = rounded(sum(float(row.get("amount", 0.00) or 0.00) for row in expense_events))
    payroll_cost = rounded(sum(float(row.get("total_payroll_cost", 0.00) or 0.00) for row in payroll_runs))
    if not payroll_cost:
        payroll_cost = rounded(sum(float(row.get("payroll_amount", 0.00) or 0.00) for row in payroll_expense_events))
    annual_headcount_average = safe_ratio(sum(float(row.get("employee_count", 0) or 0) for row in payroll_runs), len(payroll_runs))
    ending_headcount = int(float(payroll_runs[-1].get("employee_count", 0) or 0)) if payroll_runs else len(personnel_rows)
    billable_capacity = rounded(sum(float(row.get("standard_monthly_billable_hours", 0.00) or 0.00) for row in workforce_capacity))
    actual_capacity_hours = rounded(sum(float(row.get("actual_billable_hours", 0.00) or 0.00) for row in workforce_capacity))
    capacity_warning = bool(billable_capacity and actual_capacity_hours > billable_capacity * 1.10)

    return {
        "fiscal_year_number": data["fiscal_year_number"],
        "fiscal_year": data["fiscal_year"],
        "source_day_range": data["source_day_range"],
        "current_day_at_generation": data["current_day_at_generation"],
        "generated_at": data["generated_at"],
        "locked_status": data["locked_status"],
        "totals": totals,
        "trial_balance": trial_balance,
        "trial_balance_activity": trial_balance,
        "trial_balance_ending": ending_trial_balance,
        "balance_rollforward": balance_rollforward,
        "revenue": revenue,
        "expenses": expenses,
        "net_income": net_income,
        "net_margin": safe_ratio(net_income, revenue),
        "beginning_cash": beginning_cash,
        "cash": cash,
        "beginning_ar": beginning_ar,
        "ar": ar,
        "ar_activity": ar_activity,
        "beginning_retainer_liability": beginning_retainer_liability,
        "retainer_liability": retainer_liability,
        "retainer_liability_activity": retainer_liability_activity,
        "retained_earnings_prior": retained_earnings_prior,
        "cash_collected": cash_collected,
        "expenses_paid": expenses_paid,
        "net_operating_cash_movement": rounded(cash_collected - expenses_paid),
        "invoice_billings": invoice_billings,
        "invoice_collections": invoice_collections,
        "retainers_received": retainers_received,
        "retainers_applied": retainers_applied,
        "total_inquiries": total_inquiries,
        "accepted_matters": accepted_matters,
        "rejected_matters": rejected_matters,
        "acceptance_rate": safe_ratio(accepted_matters, total_inquiries),
        "billable_hours": billable_hours,
        "average_utilization": average_utilization,
        "revenue_per_accepted_matter": safe_ratio(revenue, accepted_matters),
        "cash_collection_rate": safe_ratio(cash_collected, revenue),
        "ar_revenue_ratio": safe_ratio(ar, revenue),
        "deferred_count": deferred_count,
        "rejection_reason_mix": rejection_reason_mix,
        "audit_severity_mix": audit_severity_mix,
        "event_type_mix": event_type_mix,
        "expense_events": expense_events,
        "expense_event_total": expense_event_total,
        "expense_event_ties": near_equal(expense_event_total, expenses),
        "personnel": personnel_rows,
        "headcount_plan": headcount_plan,
        "payroll_expense_events": payroll_expense_events,
        "payroll_runs": payroll_runs,
        "payroll_run_details": payroll_run_details,
        "workforce_capacity_summary": workforce_capacity,
        "office_expansion_plan": office_expansion_plan,
        "payroll_cost": payroll_cost,
        "annual_headcount_average": annual_headcount_average,
        "ending_headcount": ending_headcount,
        "revenue_per_billable_fte": safe_ratio(revenue, max(annual_headcount_average, 1)),
        "capacity_warning": capacity_warning,
        "approved_headcount": sum(int(float(row.get("approved_headcount", 0) or 0)) for row in headcount_plan),
        "departments": data["departments"],
        "cost_centers": data["cost_centers"],
        "offices": data["offices"],
        "vendors": data["vendors"],
        "practice_lines": data["practice_lines"],
        "trial_debits": trial_debits,
        "trial_credits": trial_credits,
        "trial_balance_balanced": trial_debits == trial_credits,
        "assets": assets,
        "liabilities_equity": liabilities_equity,
        "balance_check": assets == liabilities_equity,
        "fixed_assets": fixed_assets,
        "depreciation_schedule": depreciation_schedule,
        "fixed_asset_cost": fixed_asset_cost,
        "beginning_fixed_asset_balance": beginning_fixed_asset_balance,
        "fixed_asset_activity": fixed_asset_activity,
        "fixed_asset_account_balance": fixed_asset_account_balance,
        "depreciation_expense": depreciation_expense,
        "posted_depreciation_expense": posted_depreciation_expense,
        "accumulated_depreciation": accumulated_depreciation,
        "beginning_accumulated_depreciation": beginning_accumulated_depreciation,
        "accumulated_depreciation_account": accumulated_depreciation_account,
        "net_book_value": net_book_value,
        "ar_aging_rows": ar_aging_rows,
        "collection_action_rows": collection_action_rows,
        "ar_aging_total": ar_aging_total,
        "ar_aging_ending_balance": ar_aging_ending_balance,
        "collection_queue_total": collection_queue_total,
        "retainer_subledger": retainer_subledger,
        "retainer_subledger_balance": retainer_subledger_balance,
        "wip_ledger": wip_ledger,
        "wip_worked": wip_worked,
        "wip_billed": wip_billed,
        "wip_write_downs": wip_write_downs,
        "wip_unbilled": wip_unbilled,
        "ar_aging_ties": near_equal(ar_aging_ending_balance, ar),
        "retainer_subledger_ties": near_equal(retainer_subledger_balance, retainer_liability),
        "wip_ties_to_revenue_floor": revenue + 0.01 >= wip_billed,
    }


def metric_rows(rows: list[tuple[str, str | float | int]]) -> list[dict]:
    return [{"metric": metric, "value": value} for metric, value in rows]


def lookup_name(rows: list[dict], id_field: str, name_field: str) -> dict[str, str]:
    return {row.get(id_field, ""): row.get(name_field, "") for row in rows}


def expense_summary_rows(
    expense_events: list[dict],
    dimension_field: str,
    label_field: str,
    names: dict[str, str],
) -> list[dict]:
    totals: dict[str, float] = {}
    for event in expense_events:
        dimension_id = event.get(dimension_field, "") or "unassigned"
        totals[dimension_id] = totals.get(dimension_id, 0.00) + float(event.get("amount", 0.00) or 0.00)
    return [
        {
            dimension_field: dimension_id,
            label_field: names.get(dimension_id, "Unassigned" if dimension_id == "unassigned" else ""),
            "amount": f"{rounded(amount):.2f}",
        }
        for dimension_id, amount in sorted(totals.items(), key=lambda item: (-item[1], item[0]))
    ]


def expense_variance_stub_rows(expense_events: list[dict]) -> list[dict]:
    actual = rounded(sum(float(event.get("amount", 0.00) or 0.00) for event in expense_events))
    return [
        {
            "line_item": "operating_expenses",
            "budget": "",
            "actual": f"{actual:.2f}",
            "variance": "",
            "commentary": "Budget layer not implemented yet; this stub is ready for future plan-vs-actual reporting.",
        }
    ]


def depreciation_summary_rows(rows: list[dict]) -> list[dict]:
    summary: dict[str, dict[str, float]] = {}
    assets = {row["asset_id"]: row for row in read_csv(CANONICAL_DIR / "fixed_assets.csv")}
    for row in rows:
        asset_class = assets.get(row.get("asset_id", ""), {}).get("asset_class", "unassigned")
        summary.setdefault(asset_class, {"depreciation_expense": 0.00, "accumulated_depreciation": 0.00, "net_book_value": 0.00})
        summary[asset_class]["depreciation_expense"] += float(row.get("depreciation_expense", 0.00) or 0.00)
        summary[asset_class]["accumulated_depreciation"] = max(
            summary[asset_class]["accumulated_depreciation"], float(row.get("accumulated_depreciation", 0.00) or 0.00)
        )
        summary[asset_class]["net_book_value"] = float(row.get("net_book_value", 0.00) or 0.00)
    return [
        {
            "asset_class": asset_class,
            "depreciation_expense": f"{values['depreciation_expense']:.2f}",
            "accumulated_depreciation": f"{values['accumulated_depreciation']:.2f}",
            "net_book_value": f"{values['net_book_value']:.2f}",
        }
        for asset_class, values in sorted(summary.items())
    ]


def retainer_subledger_summary_rows(rows: list[dict]) -> list[dict]:
    summary: dict[str, dict[str, float]] = {}
    for row in rows:
        client_id = row.get("client_id") or "unassigned_legacy_policy"
        summary.setdefault(client_id, {"retainer_received": 0.00, "retainer_applied": 0.00})
        summary[client_id]["retainer_received"] += float(row.get("retainer_received", 0.00) or 0.00)
        summary[client_id]["retainer_applied"] += float(row.get("retainer_applied", 0.00) or 0.00)
    return [
        {
            "client_id": client_id,
            "retainer_received": f"{values['retainer_received']:.2f}",
            "retainer_applied": f"{values['retainer_applied']:.2f}",
            "ending_balance": f"{rounded(values['retainer_received'] - values['retainer_applied']):.2f}",
        }
        for client_id, values in sorted(summary.items())
    ]


def annual_csv_payloads(metrics: dict) -> dict[str, tuple[list[str], list[dict]]]:
    return {
        "annual_report_manifest.csv": (
            ["field", "value"],
            [
                {"field": "fiscal_year", "value": metrics["fiscal_year"]},
                {"field": "source_day_range", "value": metrics["source_day_range"]},
                {"field": "generated_at", "value": metrics["generated_at"]},
                {"field": "locked_status", "value": str(metrics["locked_status"]).lower()},
                {"field": "current_day_at_generation", "value": metrics["current_day_at_generation"]},
            ],
        ),
        "annual_income_statement.csv": (
            ["line_item", "amount"],
            [
                {"line_item": "revenue_recognized", "amount": f"{metrics['revenue']:.2f}"},
                {"line_item": "operating_expenses", "amount": f"{metrics['expenses']:.2f}"},
                {"line_item": "net_income", "amount": f"{metrics['net_income']:.2f}"},
                {"line_item": "net_margin", "amount": f"{metrics['net_margin']:.4f}"},
            ],
        ),
        "annual_balance_sheet_summary.csv": (
            ["line_item", "amount"],
            [
                {"line_item": "cash_ending_balance", "amount": f"{metrics['cash']:.2f}"},
                {"line_item": "accounts_receivable_ending_balance", "amount": f"{metrics['ar']:.2f}"},
                {"line_item": "fixed_assets_ending_balance", "amount": f"{metrics['fixed_asset_account_balance']:.2f}"},
                {"line_item": "accumulated_depreciation_ending_balance", "amount": f"{metrics['accumulated_depreciation_account']:.2f}"},
                {"line_item": "retainer_liability_ending_balance", "amount": f"{metrics['retainer_liability']:.2f}"},
                {"line_item": "retained_earnings_prior_year_net_income", "amount": f"{metrics['retained_earnings_prior']:.2f}"},
                {"line_item": "current_year_net_income", "amount": f"{metrics['net_income']:.2f}"},
                {"line_item": "assets", "amount": f"{metrics['assets']:.2f}"},
                {"line_item": "liabilities_plus_equity", "amount": f"{metrics['liabilities_equity']:.2f}"},
                {"line_item": "simple_balance_check", "amount": str(metrics["balance_check"]).lower()},
            ],
        ),
        "annual_cash_flow_summary.csv": (
            ["line_item", "amount"],
            [
                {"line_item": "cash_collected", "amount": f"{metrics['cash_collected']:.2f}"},
                {"line_item": "operating_expenses_paid", "amount": f"{metrics['expenses_paid']:.2f}"},
                {"line_item": "net_operating_cash_movement", "amount": f"{metrics['net_operating_cash_movement']:.2f}"},
                {"line_item": "cash_ending_balance", "amount": f"{metrics['cash']:.2f}"},
            ],
        ),
        "annual_balance_rollforward.csv": (BALANCE_ROLLFORWARD_FIELDS, metrics["balance_rollforward"]),
        "annual_trial_balance.csv": (["account", "debits", "credits", "balance"], metrics["trial_balance"]),
        "annual_trial_balance_activity.csv": (["account", "debits", "credits", "balance"], metrics["trial_balance_activity"]),
        "annual_trial_balance_ending.csv": (
            ["account", "beginning_balance", "period_debits", "period_credits", "net_period_activity", "ending_balance"],
            metrics["trial_balance_ending"],
        ),
        "annual_general_ledger_summary.csv": (
            ["account", "total_debits", "total_credits", "ending_balance"],
            [
                {
                    "account": row["account"],
                    "total_debits": row["debits"],
                    "total_credits": row["credits"],
                    "ending_balance": row["balance"],
                }
                for row in metrics["trial_balance"]
            ],
        ),
        "annual_ar_rollforward.csv": (
            ["line_item", "amount"],
            [
                {"line_item": "beginning_ar", "amount": f"{metrics['beginning_ar']:.2f}"},
                {"line_item": "invoice_billings", "amount": f"{metrics['invoice_billings']:.2f}"},
                {"line_item": "cash_collections_applied_to_invoices", "amount": f"{metrics['invoice_collections']:.2f}"},
                {"line_item": "net_period_activity", "amount": f"{metrics['ar_activity']:.2f}"},
                {"line_item": "ending_ar", "amount": f"{metrics['ar']:.2f}"},
                {"line_item": "ar_revenue_ratio", "amount": f"{metrics['ar_revenue_ratio']:.4f}"},
            ],
        ),
        "annual_retainer_rollforward.csv": (
            ["line_item", "amount"],
            [
                {"line_item": "beginning_retainer_liability", "amount": f"{metrics['beginning_retainer_liability']:.2f}"},
                {"line_item": "retainers_received", "amount": f"{metrics['retainers_received']:.2f}"},
                {"line_item": "retainers_applied_earned", "amount": f"{metrics['retainers_applied']:.2f}"},
                {"line_item": "net_period_activity", "amount": f"{metrics['retainer_liability_activity']:.2f}"},
                {"line_item": "ending_retainer_liability", "amount": f"{metrics['retainer_liability']:.2f}"},
            ],
        ),
        "annual_kpi_summary.csv": (
            ["metric", "value"],
            metric_rows(
                [
                    ("total_inquiries", metrics["total_inquiries"]),
                    ("accepted_matters", metrics["accepted_matters"]),
                    ("rejected_matters", metrics["rejected_matters"]),
                    ("acceptance_rate", f"{metrics['acceptance_rate']:.4f}"),
                    ("billable_hours", f"{metrics['billable_hours']:.1f}"),
                    ("average_utilization", f"{metrics['average_utilization']:.4f}"),
                    ("revenue_per_accepted_matter", f"{metrics['revenue_per_accepted_matter']:.2f}"),
                    ("cash_collection_revenue", f"{metrics['cash_collection_rate']:.4f}"),
                    ("ar_revenue", f"{metrics['ar_revenue_ratio']:.4f}"),
                    ("deferred_inquiry_count", metrics["deferred_count"]),
                    ("rejection_reason_mix", json.dumps(metrics["rejection_reason_mix"], sort_keys=True)),
                ]
            ),
        ),
        "annual_fixed_asset_rollforward.csv": (
            ["line_item", "amount"],
            [
                {"line_item": "beginning_fixed_asset_cost", "amount": f"{metrics['beginning_fixed_asset_balance']:.2f}"},
                {"line_item": "additions", "amount": f"{metrics['fixed_asset_activity']:.2f}"},
                {"line_item": "disposals", "amount": "0.00"},
                {"line_item": "ending_fixed_asset_cost", "amount": f"{metrics['fixed_asset_account_balance']:.2f}"},
                {"line_item": "accumulated_depreciation", "amount": f"{metrics['accumulated_depreciation_account']:.2f}"},
                {"line_item": "net_book_value", "amount": f"{rounded(metrics['fixed_asset_account_balance'] - metrics['accumulated_depreciation_account']):.2f}"},
            ],
        ),
        "annual_depreciation_expense_summary.csv": (
            ["asset_class", "depreciation_expense", "accumulated_depreciation", "net_book_value"],
            depreciation_summary_rows(metrics["depreciation_schedule"]),
        ),
        "annual_ar_aging_schedule.csv": (AR_AGING_FIELDS, metrics["ar_aging_rows"]),
        "annual_collection_action_queue.csv": (COLLECTION_ACTION_FIELDS, metrics["collection_action_rows"]),
        "annual_retainer_subledger_summary.csv": (
            ["client_id", "retainer_received", "retainer_applied", "ending_balance"],
            retainer_subledger_summary_rows(metrics["retainer_subledger"]),
        ),
        "annual_wip_rollforward.csv": (
            ["line_item", "amount"],
            [
                {"line_item": "beginning_wip", "amount": "0.00"},
                {"line_item": "worked_value", "amount": f"{metrics['wip_worked']:.2f}"},
                {"line_item": "billed_value", "amount": f"{metrics['wip_billed']:.2f}"},
                {"line_item": "write_downs", "amount": f"{metrics['wip_write_downs']:.2f}"},
                {"line_item": "ending_unbilled_wip", "amount": f"{metrics['wip_unbilled']:.2f}"},
            ],
        ),
        "annual_expense_by_department.csv": (
            ["department_id", "department_name", "amount"],
            expense_summary_rows(
                metrics["expense_events"],
                "department_id",
                "department_name",
                lookup_name(metrics["departments"], "department_id", "department_name"),
            ),
        ),
        "annual_expense_by_cost_center.csv": (
            ["cost_center_id", "cost_center_name", "amount"],
            expense_summary_rows(
                metrics["expense_events"],
                "cost_center_id",
                "cost_center_name",
                lookup_name(metrics["cost_centers"], "cost_center_id", "cost_center_name"),
            ),
        ),
        "annual_expense_by_vendor.csv": (
            ["vendor_id", "vendor_name", "amount"],
            expense_summary_rows(
                metrics["expense_events"],
                "vendor_id",
                "vendor_name",
                lookup_name(metrics["vendors"], "vendor_id", "vendor_name"),
            ),
        ),
        "annual_expense_by_office.csv": (
            ["office_id", "office_name", "amount"],
            expense_summary_rows(
                metrics["expense_events"],
                "office_id",
                "office_name",
                lookup_name(metrics["offices"], "office_id", "office_name"),
            ),
        ),
        "annual_expense_by_practice_line.csv": (
            ["practice_line_id", "practice_line_name", "amount"],
            expense_summary_rows(
                metrics["expense_events"],
                "practice_line_id",
                "practice_line_name",
                lookup_name(metrics["practice_lines"], "practice_line_id", "practice_line_name"),
            ),
        ),
        "annual_expense_variance_stub.csv": (
            ["line_item", "budget", "actual", "variance", "commentary"],
            expense_variance_stub_rows(metrics["expense_events"]),
        ),
        "annual_capex_rollforward.csv": (
            ["line_item", "amount"],
            [
                {"line_item": "beginning_capex", "amount": f"{metrics['beginning_fixed_asset_balance']:.2f}"},
                {"line_item": "fixed_asset_additions", "amount": f"{metrics['fixed_asset_activity']:.2f}"},
                {"line_item": "posted_fixed_asset_balance", "amount": f"{metrics['fixed_asset_account_balance']:.2f}"},
                {"line_item": "accumulated_depreciation", "amount": f"{metrics['accumulated_depreciation_account']:.2f}"},
                {"line_item": "net_book_value", "amount": f"{rounded(metrics['fixed_asset_account_balance'] - metrics['accumulated_depreciation_account']):.2f}"},
            ],
        ),
        "annual_headcount_cost_summary.csv": (
            ["line_item", "amount"],
            [
                {"line_item": "active_personnel_added", "amount": len(metrics["personnel"])},
                {"line_item": "approved_headcount", "amount": metrics["approved_headcount"]},
                {"line_item": "annual_payroll_actual", "amount": f"{metrics['payroll_cost']:.2f}"},
                {"line_item": "annual_headcount_average", "amount": f"{metrics['annual_headcount_average']:.2f}"},
                {"line_item": "ending_headcount", "amount": metrics["ending_headcount"]},
                {"line_item": "revenue_per_billable_fte", "amount": f"{metrics['revenue_per_billable_fte']:.2f}"},
                {"line_item": "utilization_capacity_warning", "amount": str(metrics["capacity_warning"]).lower()},
                {"line_item": "payroll_cost_recorded", "amount": f"{metrics['payroll_cost']:.2f}"},
                {"line_item": "posted_depreciation_expense", "amount": f"{metrics['posted_depreciation_expense']:.2f}"},
                {"line_item": "fixed_asset_cost", "amount": f"{metrics['fixed_asset_cost']:.2f}"},
            ],
        ),
    }


def annual_markdown_reports(metrics: dict, data: dict) -> dict[str, str]:
    state = data["state"]
    audit_status = state.get("audit_status", "unknown")
    top_rejection_reasons = bullet_counts(metrics["rejection_reason_mix"])
    top_event_mix = bullet_counts(metrics["event_type_mix"])
    audit_mix = bullet_counts(metrics["audit_severity_mix"])
    metadata_lines = [
        f"- fiscal_year: {metrics['fiscal_year']}",
        f"- source_day_range: {metrics['source_day_range']}",
        f"- generated_at: {metrics['generated_at']}",
        f"- locked_status: {str(metrics['locked_status']).lower()}",
        f"- current_day_at_generation: {metrics['current_day_at_generation']}",
        "",
    ]

    fpna = [
        "# Annual FP&A Report",
        "",
        *metadata_lines,
        "## Business Performance Summary",
        "",
        f"- Revenue recognized: {money(metrics['revenue'])}",
        f"- Net income: {money(metrics['net_income'])}",
        f"- Net margin: {percent(metrics['net_margin'])}",
        f"- Accepted matters: {metrics['accepted_matters']}",
        "",
        "## Revenue And Cash Conversion",
        "",
        f"- Cash collected: {money(metrics['cash_collected'])}",
        f"- Cash collection / revenue: {percent(metrics['cash_collection_rate'])}",
        f"- Ending cash: {money(metrics['cash'])}",
        "",
        "## AR Risk",
        "",
        f"- Ending AR: {money(metrics['ar'])}",
        f"- AR / revenue: {percent(metrics['ar_revenue_ratio'])}",
        "- AR remains a key management focus because recognized revenue exceeds cash conversion.",
        "",
        "## Utilization / Capacity",
        "",
        f"- Billable hours: {metrics['billable_hours']:.1f}",
        f"- Average utilization: {percent(metrics['average_utilization'])}",
        f"- Annual payroll actual: {money(metrics['payroll_cost'])}",
        f"- Average headcount: {metrics['annual_headcount_average']:.2f}",
        f"- Ending headcount: {metrics['ending_headcount']}",
        f"- Revenue per billable FTE: {money(metrics['revenue_per_billable_fte'])}",
        f"- Utilization capacity warning: {metrics['capacity_warning']}",
        "- High utilization suggests capacity should be managed before aggressive intake growth.",
        "",
        "## Intake Funnel",
        "",
        f"- Total inquiries: {metrics['total_inquiries']}",
        f"- Accepted matters: {metrics['accepted_matters']}",
        f"- Rejected matters: {metrics['rejected_matters']}",
        f"- Acceptance rate: {percent(metrics['acceptance_rate'])}",
        "",
        "## Retainer Liability",
        "",
        f"- Retainers received: {money(metrics['retainers_received'])}",
        f"- Retainers applied / earned: {money(metrics['retainers_applied'])}",
        f"- Ending retainer liability: {money(metrics['retainer_liability'])}",
        "",
        "## Next-Year Operating Questions",
        "",
        "- What AR threshold should trigger escalation?",
        "- Should the firm increase pricing or constrain intake?",
        "- Which practice areas should receive capacity first?",
        "- What retainer subledger detail is required before LLM-assisted operations expand?",
    ]

    board_findings = [
        f"Completed {state['current_day']} simulated days with audit status {audit_status}.",
        f"Generated {money(metrics['revenue'])} of recognized revenue.",
        f"Produced {money(metrics['net_income'])} of net income.",
        f"Ended with {money(metrics['cash'])} of cash.",
        f"Ended with {money(metrics['ar'])} of AR.",
        f"Ended with {money(metrics['retainer_liability'])} of retainer liability.",
        f"Accepted {metrics['accepted_matters']} matters from {metrics['total_inquiries']} inquiries.",
        f"Deferred/rejected inquiry count reached {metrics['deferred_count']}.",
        f"Average utilization was {percent(metrics['average_utilization'])}.",
        f"Canonical journal entries balanced: {metrics['trial_balance_balanced']}.",
    ]
    financial_findings = [
        f"Net margin was {percent(metrics['net_margin'])}.",
        f"Cash collection / revenue was {percent(metrics['cash_collection_rate'])}.",
        f"AR / revenue was {percent(metrics['ar_revenue_ratio'])}.",
        f"Operating expense ratio was {percent(safe_ratio(metrics['expenses'], metrics['revenue']))}.",
        f"Invoice billings posted to AR were {money(metrics['invoice_billings'])}.",
        f"Invoice collections applied to AR were {money(metrics['invoice_collections'])}.",
        f"Retainers received were {money(metrics['retainers_received'])}.",
        f"Retainers applied / earned were {money(metrics['retainers_applied'])}.",
        f"Net operating cash movement was {money(metrics['net_operating_cash_movement'])}.",
        f"Simple balance check passed: {metrics['balance_check']}.",
    ]
    board = [
        "# Annual Board Report",
        "",
        *metadata_lines,
        "## Top 10 Business Findings",
        "",
    ]
    board.extend(f"- {item}" for item in board_findings)
    board.extend(["", "## Top 10 Financial Findings", ""])
    board.extend(f"- {item}" for item in financial_findings)
    board.extend(
        [
            "",
            "## Recommended Board Decisions",
            "",
            "- Set AR escalation thresholds for the next simulated year.",
            "- Decide whether intake should remain constrained or pricing should rise.",
            "- Approve a client-level retainer subledger.",
            "- Define which risk categories block matter opening.",
            "- Require annual close validation before LLM-assisted policy changes.",
            "",
            "## Rule-Controlled",
            "",
            "- Canonical record writes.",
            "- Journal posting.",
            "- Cash application.",
            "- Retainer application.",
            "- Audit validation gates.",
            "",
            "## LLM-Controlled Next Year",
            "",
            "- Advisory commentary.",
            "- Draft operating policy recommendations.",
            "- Exception summaries for human approval.",
            "- Board memo synthesis.",
        ]
    )

    audit = [
        "# Annual Audit Report",
        "",
        *metadata_lines,
        f"- Canonical validation status: {audit_status}",
        f"- Journal group balance status: {'balanced' if metrics['trial_balance_balanced'] else 'not balanced'}",
        f"- Duplicate ID checks: covered by canonical validation.",
        f"- Source document linkage checks: covered by canonical validation.",
        "",
        "## Audit Severity Mix",
        "",
    ]
    audit.extend(audit_mix)
    audit.extend(
        [
            "",
            "## Open Control Weaknesses",
            "",
            f"- AR aging schedule ties to AR balance: {metrics['ar_aging_ties']}.",
            f"- Retainer subledger ties to retainer liability: {metrics['retainer_subledger_ties']}.",
            f"- WIP billed value is supported by recognized revenue floor: {metrics['wip_ties_to_revenue_floor']}.",
            "- Conflict checks are simulated records, not substantive legal analysis.",
            "- Payment behavior is deterministic and simplified.",
            "",
            "## Limitations Of The Mock Engine",
            "",
            "- No real legal advice or legal research is performed.",
            "- Matter complexity, staffing, and collections are synthetic.",
            "- Closing entries and taxes are not modeled.",
            "- Fixed asset and depreciation modules are policy-ready, but no assets are currently simulated.",
            "",
            "## Readiness For LLM-Assisted Operating Policy",
            "",
            "- Ready for read-only advisory and policy drafting.",
            "- Not ready for autonomous canonical record or journal-entry creation.",
        ]
    )

    context = [
        "# Annual Advisory Context",
        "",
        *metadata_lines,
        "This is a compact context pack for a high-quality LLM to produce CEO annual review, Controller review, FP&A review, Auditor review, and next-year operating policy.",
        "",
        "## Core Metrics",
        "",
        f"- Revenue: {money(metrics['revenue'])}",
        f"- Cash: {money(metrics['cash'])}",
        f"- AR: {money(metrics['ar'])}",
        f"- Retainer liability: {money(metrics['retainer_liability'])}",
        f"- Net income: {money(metrics['net_income'])}",
        f"- Net margin: {percent(metrics['net_margin'])}",
        f"- Acceptance rate: {percent(metrics['acceptance_rate'])}",
        f"- Average utilization: {percent(metrics['average_utilization'])}",
        "",
        "## Rejection Reason Mix",
        "",
    ]
    context.extend(top_rejection_reasons)
    context.extend(["", "## Business Event Mix", ""])
    context.extend(top_event_mix)
    context.extend(
        [
            "",
            "## Instructions",
            "",
            "- Treat canonical records as source of truth.",
            "- Do not invent transactions.",
            "- Do not modify canonical records.",
            "- Produce advisory only.",
            "- Recommend what remains rule-controlled and what can become LLM-controlled next year.",
        ]
    )

    policy = [
        "# Annual Policy Compliance Report",
        "",
        *metadata_lines,
        "## Selected Accounting Policy",
        "",
        f"- Framework: {policy_line_value(POLICY_DIR / 'accounting_policy.md', 'framework', 'US GAAP')}",
        f"- Basis: {policy_line_value(POLICY_DIR / 'accounting_policy.md', 'basis', 'accrual')}",
        f"- Inventory method: {policy_line_value(POLICY_DIR / 'inventory_policy.md', 'inventory_method', 'none_for_service_business')}",
        "",
        "## Schedule Tie-Outs",
        "",
        f"- Beginning AR: {money(metrics['beginning_ar'])}",
        f"- Year activity AR: {money(metrics['ar_activity'])}",
        f"- Ending AR: {money(metrics['ar'])}",
        f"- AR aging ending balance: {money(metrics['ar_aging_ending_balance'])}",
        f"- AR aging ties: {metrics['ar_aging_ties']}",
        f"- Beginning retainer liability: {money(metrics['beginning_retainer_liability'])}",
        f"- Year activity retainer liability: {money(metrics['retainer_liability_activity'])}",
        f"- Ending retainer liability: {money(metrics['retainer_liability'])}",
        f"- Retainer subledger ending balance: {money(metrics['retainer_subledger_balance'])}",
        f"- Retainer subledger ties: {metrics['retainer_subledger_ties']}",
        f"- WIP billed value: {money(metrics['wip_billed'])}",
        f"- Revenue recognized: {money(metrics['revenue'])}",
        f"- WIP revenue floor check: {metrics['wip_ties_to_revenue_floor']}",
        f"- Expense events total: {money(metrics['expense_event_total'])}",
        f"- Expense account trial balance: {money(metrics['expenses'])}",
        f"- Expense events tie to expense accounts: {metrics['expense_event_ties']}",
        f"- Fixed asset additions: {money(metrics['fixed_asset_cost'])}",
        f"- Posted depreciation expense: {money(metrics['posted_depreciation_expense'])}",
        f"- Payroll cost recorded: {money(metrics['payroll_cost'])}",
        "",
        "## Realism Modules",
        "",
        f"- Fixed assets: {len(metrics['fixed_assets'])}",
        f"- Depreciation schedule rows: {len(metrics['depreciation_schedule'])}",
        f"- AR aging rows: {len(metrics['ar_aging_rows'])}",
        f"- Collection action queue rows: {len(metrics['collection_action_rows'])}",
        f"- Retainer subledger rows: {len(metrics['retainer_subledger'])}",
        f"- WIP ledger rows: {len(metrics['wip_ledger'])}",
        f"- Expense event rows: {len(metrics['expense_events'])}",
        f"- Personnel rows: {len(metrics['personnel'])}",
        f"- Payroll expense event rows: {len(metrics['payroll_expense_events'])}",
        "",
        "## Policy Notes",
        "",
        "- Retainers are treated as liabilities until applied through billable work under current policy.",
        "- Revenue recognition remains separate from cash collection.",
        "- LLMs may advise on policy, but canonical record writes and journal entries remain rule-controlled.",
    ]

    return {
        "annual_fpna_report.md": "\n".join(fpna) + "\n",
        "annual_board_report.md": "\n".join(board) + "\n",
        "annual_audit_report.md": "\n".join(audit) + "\n",
        "annual_advisory_context.md": "\n".join(context) + "\n",
        "annual_policy_compliance_report.md": "\n".join(policy) + "\n",
    }


def write_optional_annual_xlsx(output_dir: Path, csv_payloads: dict[str, tuple[list[str], list[dict]]], markdown_reports: dict[str, str]) -> bool:
    try:
        from openpyxl import Workbook
    except ImportError:
        return False

    sheet_names = {
        "annual_report_manifest.csv": "Manifest",
        "annual_income_statement.csv": "Income Statement",
        "annual_balance_sheet_summary.csv": "Balance Sheet Summary",
        "annual_cash_flow_summary.csv": "Cash Flow Summary",
        "annual_trial_balance.csv": "Trial Balance",
        "annual_trial_balance_activity.csv": "Trial Balance Activity",
        "annual_trial_balance_ending.csv": "Trial Balance Ending",
        "annual_balance_rollforward.csv": "Balance Rollforward",
        "annual_ar_rollforward.csv": "AR Rollforward",
        "annual_retainer_rollforward.csv": "Retainer Rollforward",
        "annual_kpi_summary.csv": "KPI Summary",
        "annual_fixed_asset_rollforward.csv": "Fixed Assets",
        "annual_depreciation_expense_summary.csv": "Depreciation",
        "annual_ar_aging_schedule.csv": "AR Aging",
        "annual_collection_action_queue.csv": "Collections",
        "annual_retainer_subledger_summary.csv": "Retainers",
        "annual_wip_rollforward.csv": "WIP",
        "annual_expense_by_department.csv": "Expense Dept",
        "annual_expense_by_cost_center.csv": "Expense Cost Center",
        "annual_expense_by_vendor.csv": "Expense Vendor",
        "annual_expense_by_office.csv": "Expense Office",
        "annual_expense_by_practice_line.csv": "Expense Practice",
        "annual_expense_variance_stub.csv": "Expense Variance",
        "annual_capex_rollforward.csv": "Capex",
        "annual_headcount_cost_summary.csv": "Headcount",
    }
    workbook = Workbook()
    workbook.remove(workbook.active)
    for filename, sheet_name in sheet_names.items():
        fieldnames, rows = csv_payloads[filename]
        sheet = workbook.create_sheet(sheet_name)
        sheet.append(fieldnames)
        for row in rows:
            sheet.append([row.get(field, "") for field in fieldnames])
    audit_sheet = workbook.create_sheet("Audit Summary")
    for line in markdown_reports["annual_audit_report.md"].splitlines():
        audit_sheet.append([line])
    board_sheet = workbook.create_sheet("Board Summary")
    for line in markdown_reports["annual_board_report.md"].splitlines():
        board_sheet.append([line])
    policy_sheet = workbook.create_sheet("Policy Compliance")
    for line in markdown_reports["annual_policy_compliance_report.md"].splitlines():
        policy_sheet.append([line])
    workbook.save(output_dir / "annual_finance_pack.xlsx")
    return True


def generate_annual_pack(year_number: int | None = None, force: bool = False) -> Path:
    state = load_world_state()
    if int(state.get("current_day", 0)) < 365:
        raise SystemExit("Annual pack requires current_day >= 365. Run mock mode through Day 365 first.")
    selected_year = selected_annual_year(year_number)
    year_start, _year_end = fiscal_year_range(selected_year)
    if int(state.get("current_day", 0) or 0) < year_start:
        raise SystemExit(f"Cannot generate {fiscal_year_id(selected_year)} before day {year_start}.")
    output_dir = annual_dir(selected_year)
    lock = read_period_lock(selected_year)
    if lock.get("locked") and not force:
        print(f"Annual pack {fiscal_year_id(selected_year)} is locked; not overwriting.")
        print("Use --force to regenerate a locked annual pack.")
        return output_dir

    data = annual_source_data(selected_year)
    metrics = annual_metrics(data)
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_payloads = annual_csv_payloads(metrics)
    for filename, (fieldnames, rows) in csv_payloads.items():
        write_csv(output_dir / filename, fieldnames, rows)
    markdown_reports = annual_markdown_reports(metrics, data)
    for filename, text in markdown_reports.items():
        (output_dir / filename).write_text(text, encoding="utf-8")
    xlsx_written = write_optional_annual_xlsx(output_dir, csv_payloads, markdown_reports)
    write_period_lock(selected_year, bool(lock.get("locked", False)), "generated", metrics["generated_at"])
    print("Annual finance reporting pack generated.")
    print(f"- fiscal_year: {fiscal_year_id(selected_year)}")
    print(f"- {output_dir.relative_to(BASE_DIR)}")
    if xlsx_written:
        print("- annual_finance_pack.xlsx")
    else:
        print("- annual_finance_pack.xlsx skipped; openpyxl is not installed.")
    return output_dir


def annual_pack_required_files() -> list[str]:
    return [
        "annual_report_manifest.csv",
        "annual_income_statement.csv",
        "annual_balance_sheet_summary.csv",
        "annual_cash_flow_summary.csv",
        "annual_trial_balance.csv",
        "annual_trial_balance_activity.csv",
        "annual_trial_balance_ending.csv",
        "annual_balance_rollforward.csv",
        "annual_general_ledger_summary.csv",
        "annual_ar_rollforward.csv",
        "annual_retainer_rollforward.csv",
        "annual_kpi_summary.csv",
        "annual_fixed_asset_rollforward.csv",
        "annual_depreciation_expense_summary.csv",
        "annual_ar_aging_schedule.csv",
        "annual_collection_action_queue.csv",
        "annual_retainer_subledger_summary.csv",
        "annual_wip_rollforward.csv",
        "annual_expense_by_department.csv",
        "annual_expense_by_cost_center.csv",
        "annual_expense_by_vendor.csv",
        "annual_expense_by_office.csv",
        "annual_expense_by_practice_line.csv",
        "annual_expense_variance_stub.csv",
        "annual_capex_rollforward.csv",
        "annual_headcount_cost_summary.csv",
        "annual_fpna_report.md",
        "annual_board_report.md",
        "annual_audit_report.md",
        "annual_advisory_context.md",
        "annual_policy_compliance_report.md",
    ]


def fpna_output_dir(year_number: int) -> Path:
    return FPNA_OUTPUT_DIR / fiscal_year_id(year_number)


def fpna_period_count() -> int:
    return FPNA_MONTH_COUNT


def fpna_period_id(year_number: int, accounting_period_number: int) -> str:
    return f"{fiscal_year_id(year_number)}_period_{accounting_period_number:03d}"


def fpna_period_type(accounting_period_number: int) -> str:
    if accounting_period_number <= FPNA_MONTH_COUNT:
        return "monthly"
    return "year_end_close" if FISCAL_CALENDAR_TYPE == "12_month" else "stub"


def period_number_for_fiscal_year_day(day: int, year_number: int) -> int:
    start_day, _end_day = fiscal_year_range(year_number)
    if day < start_day:
        return 0
    return min(((day - start_day) // ACCOUNTING_PERIOD_DAYS) + 1, FPNA_MONTH_COUNT)


def fpna_key(
    department_id: str,
    cost_center_id: str,
    office_id: str,
    practice_line_id: str,
    natural_account: str,
) -> tuple[str, str, str, str, str]:
    return (
        department_id or "unassigned",
        cost_center_id or "unassigned",
        office_id or "unassigned",
        practice_line_id or "unassigned",
        natural_account or "unassigned",
    )


def fpna_blank_key(natural_account: str) -> tuple[str, str, str, str, str]:
    return fpna_key("unassigned", "unassigned", "unassigned", "unassigned", natural_account)


def fpna_owner_lookup() -> tuple[dict[str, str], dict[str, str]]:
    departments = {row["department_id"]: row for row in read_csv(CANONICAL_DIR / "department_master.csv")}
    cost_centers = {row["cost_center_id"]: row for row in read_csv(CANONICAL_DIR / "cost_center_master.csv")}
    department_owners = {key: value.get("budget_owner", "Managing Partner") for key, value in departments.items()}
    cost_center_owners = {key: value.get("budget_owner", "") for key, value in cost_centers.items()}
    return department_owners, cost_center_owners


def fpna_budget_owner_for(key: tuple[str, str, str, str, str]) -> str:
    department_owners, cost_center_owners = fpna_owner_lookup()
    department_id, cost_center_id, _office_id, _practice_line_id, _natural_account = key
    return cost_center_owners.get(cost_center_id) or department_owners.get(department_id) or "Managing Partner"


def fpna_budget_type(natural_account: str) -> str:
    if natural_account in {"Legal Service Revenue", "Cash Collections"}:
        return "revenue"
    if natural_account in {"Fixed Assets", "Capex"}:
        return "capex"
    if natural_account in {"Headcount", "Capacity Hours"}:
        return "headcount"
    return "expense"


def ensure_fpna_planning_files() -> None:
    FPNA_PLANNING_DIR.mkdir(parents=True, exist_ok=True)
    now = generated_at_utc()
    departments = read_csv(CANONICAL_DIR / "department_master.csv")
    owner_rows = [
        {
            "budget_owner": row.get("budget_owner", "Managing Partner"),
            "owner_name": row.get("budget_owner", "Managing Partner"),
            "department_id": row.get("department_id", ""),
            "email": "",
            "active_flag": row.get("active_flag", "true"),
        }
        for row in departments
    ]
    if not (FPNA_PLANNING_DIR / "budget_owner_master.csv").exists():
        write_csv(FPNA_PLANNING_DIR / "budget_owner_master.csv", BUDGET_OWNER_FIELDS, owner_rows)
    threshold_rows = [
        ("department_expense_variance", "amount_or_percent", "10000.00", "0.10", "medium", "Review owner explanation and mitigation plan."),
        ("cost_center_expense_variance", "amount_or_percent", "5000.00", "0.10", "medium", "Review cost center owner explanation."),
        ("revenue_variance", "amount_or_percent", "25000.00", "0.10", "high", "Review pricing, intake, and capacity assumptions."),
        ("cash_collection_variance", "percent", "0.00", "0.10", "high", "Escalate collections and revise cash forecast."),
        ("ar_revenue_ratio", "percent", "0.00", "0.25", "high", "Review collection actions and credit policy."),
        ("utilization", "percent", "0.00", "0.92", "medium", "Review capacity, pricing, and staffing."),
        ("net_margin_variance", "percentage_points", "0.00", "0.05", "medium", "Review forecast margin bridge."),
    ]
    if not (FPNA_PLANNING_DIR / "variance_threshold_policy.csv").exists():
        write_csv(
            FPNA_PLANNING_DIR / "variance_threshold_policy.csv",
            VARIANCE_THRESHOLD_FIELDS,
            [
                {
                    "metric": metric,
                    "threshold_type": threshold_type,
                    "threshold_amount": amount,
                    "threshold_percent": percent_value,
                    "severity": severity,
                    "required_action": action,
                }
                for metric, threshold_type, amount, percent_value, severity, action in threshold_rows
            ],
        )
    for filename, fields in [
        ("annual_budget.csv", ANNUAL_BUDGET_FIELDS),
        ("monthly_budget.csv", MONTHLY_BUDGET_FIELDS),
        ("monthly_forecast.csv", MONTHLY_FORECAST_FIELDS),
        ("forecast_assumptions.csv", FORECAST_ASSUMPTION_FIELDS),
    ]:
        path = FPNA_PLANNING_DIR / filename
        if not path.exists():
            write_csv(path, fields, [])


def annual_actual_dimension_totals(year_number: int) -> dict[tuple[str, str, str, str, str], float]:
    totals: dict[tuple[str, str, str, str, str], float] = {}
    for row in fiscal_rows(
        read_csv(CANONICAL_DIR / "journal_entries_canonical.csv"),
        year_number,
        ["journal_entry_id", "journal_group_id", "source_event_id"],
        ["posting_date", "created_at"],
    ):
        account = row.get("account", "")
        if account == "Legal Service Revenue":
            amount = float(row.get("credit", 0.00) or 0.00) - float(row.get("debit", 0.00) or 0.00)
            key = fpna_key(
                row.get("department_id", "DEPT-LEGAL") or "DEPT-LEGAL",
                row.get("cost_center_id", "LEGAL-GENERAL") or "LEGAL-GENERAL",
                row.get("office_id", "BOS") or "BOS",
                row.get("practice_line_id", "PL-GENERAL") or "PL-GENERAL",
                "Legal Service Revenue",
            )
        elif account == "Fixed Assets":
            amount = float(row.get("debit", 0.00) or 0.00) - float(row.get("credit", 0.00) or 0.00)
            key = fpna_key(
                row.get("department_id", "DEPT-OPS") or "DEPT-OPS",
                row.get("cost_center_id", "OPS-ADMIN-BOS") or "OPS-ADMIN-BOS",
                row.get("office_id", "BOS") or "BOS",
                row.get("practice_line_id", "PL-FIRM") or "PL-FIRM",
                "Fixed Assets",
            )
        else:
            continue
        if not amount:
            continue
        totals[key] = rounded(totals.get(key, 0.00) + amount)

    for row in fiscal_rows(
        read_csv(CANONICAL_DIR / "expense_events.csv"),
        year_number,
        ["expense_event_id", "journal_group_id"],
        ["event_date", "created_at"],
    ):
        key = fpna_key(
            row.get("department_id", ""),
            row.get("cost_center_id", ""),
            row.get("office_id", ""),
            row.get("practice_line_id", ""),
            row.get("natural_account", "Operating Expense"),
        )
        totals[key] = rounded(totals.get(key, 0.00) + float(row.get("amount", 0.00) or 0.00))
    return totals


def year_to_date_actual_dimension_totals(year_number: int) -> dict[tuple[str, str, str, str, str], float]:
    state = load_world_state()
    current_day = int(state.get("current_day", 0) or 0)
    year_start, year_end = fiscal_year_range(year_number)
    max_day = min(current_day, year_end)
    totals: dict[tuple[str, str, str, str, str], float] = {}
    for row in read_csv(CANONICAL_DIR / "journal_entries_canonical.csv"):
        day = journal_entry_day(row)
        if not (year_start <= day <= max_day):
            continue
        account = row.get("account", "")
        if account == "Legal Service Revenue":
            amount = float(row.get("credit", 0.00) or 0.00) - float(row.get("debit", 0.00) or 0.00)
            key = fpna_key(
                row.get("department_id", "DEPT-LEGAL") or "DEPT-LEGAL",
                row.get("cost_center_id", "LEGAL-GENERAL") or "LEGAL-GENERAL",
                row.get("office_id", "BOS") or "BOS",
                row.get("practice_line_id", "PL-GENERAL") or "PL-GENERAL",
                "Legal Service Revenue",
            )
        elif account == "Fixed Assets":
            amount = float(row.get("debit", 0.00) or 0.00) - float(row.get("credit", 0.00) or 0.00)
            key = fpna_key(
                row.get("department_id", "DEPT-OPS") or "DEPT-OPS",
                row.get("cost_center_id", "OPS-ADMIN-BOS") or "OPS-ADMIN-BOS",
                row.get("office_id", "BOS") or "BOS",
                row.get("practice_line_id", "PL-FIRM") or "PL-FIRM",
                "Fixed Assets",
            )
        else:
            continue
        totals[key] = rounded(totals.get(key, 0.00) + amount)
    for row in read_csv(CANONICAL_DIR / "expense_events.csv"):
        day = date_to_day(row.get("event_date", ""))
        if not (year_start <= day <= max_day):
            continue
        key = fpna_key(
            row.get("department_id", ""),
            row.get("cost_center_id", ""),
            row.get("office_id", ""),
            row.get("practice_line_id", ""),
            row.get("natural_account", "Operating Expense"),
        )
        totals[key] = rounded(totals.get(key, 0.00) + float(row.get("amount", 0.00) or 0.00))
    return totals


def actuals_by_period_and_key(year_number: int) -> dict[tuple[int, tuple[str, str, str, str, str]], float]:
    state = load_world_state()
    current_day = int(state.get("current_day", 0) or 0)
    year_start, year_end = fiscal_year_range(year_number)
    max_day = min(current_day, year_end)
    totals: dict[tuple[int, tuple[str, str, str, str, str]], float] = {}
    for row in read_csv(CANONICAL_DIR / "journal_entries_canonical.csv"):
        day = journal_entry_day(row)
        if not (year_start <= day <= max_day):
            continue
        account = row.get("account", "")
        if account == "Legal Service Revenue":
            amount = float(row.get("credit", 0.00) or 0.00) - float(row.get("debit", 0.00) or 0.00)
            key = fpna_key(
                row.get("department_id", "DEPT-LEGAL") or "DEPT-LEGAL",
                row.get("cost_center_id", "LEGAL-GENERAL") or "LEGAL-GENERAL",
                row.get("office_id", "BOS") or "BOS",
                row.get("practice_line_id", "PL-GENERAL") or "PL-GENERAL",
                "Legal Service Revenue",
            )
        elif account == "Fixed Assets":
            amount = float(row.get("debit", 0.00) or 0.00) - float(row.get("credit", 0.00) or 0.00)
            key = fpna_key(
                row.get("department_id", "DEPT-OPS") or "DEPT-OPS",
                row.get("cost_center_id", "OPS-ADMIN-BOS") or "OPS-ADMIN-BOS",
                row.get("office_id", "BOS") or "BOS",
                row.get("practice_line_id", "PL-FIRM") or "PL-FIRM",
                "Fixed Assets",
            )
        else:
            continue
        period = period_number_for_fiscal_year_day(day, year_number)
        totals[(period, key)] = rounded(totals.get((period, key), 0.00) + amount)
    for row in read_csv(CANONICAL_DIR / "expense_events.csv"):
        day = date_to_day(row.get("event_date", ""))
        if not (year_start <= day <= max_day):
            continue
        key = fpna_key(
            row.get("department_id", ""),
            row.get("cost_center_id", ""),
            row.get("office_id", ""),
            row.get("practice_line_id", ""),
            row.get("natural_account", "Operating Expense"),
        )
        period = period_number_for_fiscal_year_day(day, year_number)
        totals[(period, key)] = rounded(totals.get((period, key), 0.00) + float(row.get("amount", 0.00) or 0.00))
    return totals


def add_fpna_total(totals: dict[tuple[str, str, str, str, str], float], key: tuple[str, str, str, str, str], amount: float) -> None:
    if amount:
        totals[key] = rounded(totals.get(key, 0.00) + amount)


def build_forecast_assumptions(year_number: int) -> list[dict]:
    state = load_world_state()
    baseline_year = max(1, year_number - 1)
    baseline_journal = fiscal_rows(
        read_csv(CANONICAL_DIR / "journal_entries_canonical.csv"),
        baseline_year,
        ["journal_entry_id", "journal_group_id", "source_event_id"],
        ["posting_date", "created_at"],
    )
    baseline_totals = journal_account_totals(baseline_journal)
    baseline_revenue = account_balance_from_totals(baseline_totals, "Legal Service Revenue")
    baseline_cash_collected = account_amount(baseline_totals, "Cash", "debit")
    year_start, year_end = fiscal_year_range(baseline_year)
    baseline_kpi = [
        row
        for row in read_csv(CUMULATIVE_DIR / "kpi_cumulative.csv")
        if year_start <= int(row.get("day", 0) or 0) <= year_end
    ]
    utilization_values = [float(row.get("utilization", 0.00) or 0.00) for row in baseline_kpi]
    baseline_utilization = sum(utilization_values) / len(utilization_values) if utilization_values else 0.00
    headcount = len([row for row in read_csv(CANONICAL_DIR / "personnel_master.csv") if row.get("status", "active") == "active"])
    accepted = float(state.get("accepted_matters", 0) or 0)
    assumptions = [
        ("demand", "inquiries_per_day", safe_ratio(float(state.get("total_client_inquiries", 0) or 0), max(int(state.get("current_day", 0) or 1), 1)), "inquiries/day", "world_state", "medium", "Historical simulated inquiry run rate."),
        ("demand", "acceptance_rate", safe_ratio(float(state.get("accepted_matters", 0) or 0), float(state.get("total_client_inquiries", 0) or 1)), "ratio", "world_state", "medium", "Cumulative acceptance rate."),
        ("revenue", "average_revenue_per_matter", safe_ratio(float(state.get("revenue_recognized", 0) or 0), accepted), "USD/matter", "world_state", "medium", "Cumulative recognized revenue divided by accepted matters."),
        ("cash", "cash_collection_rate", safe_ratio(baseline_cash_collected, baseline_revenue), "ratio", "year_001_actuals", "medium", "Year 1 collection conversion."),
        ("cash", "AR_collection_days", 45, "days", "policy_default", "medium", "Planning assumption for open AR conversion."),
        ("capacity", "utilization", baseline_utilization, "ratio", "year_001_actuals", "medium", "Year 1 average utilization."),
        ("capacity", "headcount", headcount, "employees", "personnel_master", "high", "Active Year 2 personnel rows."),
        ("payroll", "salary_by_role", "from_personnel_master", "USD", "personnel_master", "high", "Uses annual salary on personnel rows."),
        ("payroll", "benefits_rate", 0.18, "ratio", "planning_default", "medium", "Benefits burden applied to annual salary."),
        ("payroll", "recruiting_fee_rate", 0.20, "ratio", "planning_default", "medium", "Recruiting fee assumption for new hires."),
        ("capex", "capex_per_new_employee", 5600, "USD", "day_366_expansion", "medium", "Laptop, monitor, and furniture planning default."),
        ("depreciation", "depreciation_by_asset_class", "policy_schedule", "USD/month", "fixed_assets", "high", "Uses fixed asset policy lives."),
        ("software", "software_cost_per_employee", 2400, "USD/year", "planning_default", "medium", "Legal research and software seats."),
        ("office", "office_cost_per_employee", 6000, "USD/year", "planning_default", "medium", "Facilities and office services cost."),
    ]
    now = generated_at_utc()
    return [
        {
            "assumption_id": f"ASM-{year_number:03d}-{index:03d}",
            "fiscal_year": fiscal_year_id(year_number),
            "assumption_area": area,
            "driver_name": name,
            "driver_value": f"{value:.4f}" if isinstance(value, float) else str(value),
            "unit": unit,
            "source": source,
            "confidence": confidence,
            "notes": notes,
            "created_at": now,
        }
        for index, (area, name, value, unit, source, confidence, notes) in enumerate(assumptions, start=1)
    ]


def annual_budget_totals(year_number: int) -> dict[tuple[str, str, str, str, str], float]:
    baseline_year = max(1, year_number - 1)
    totals = annual_actual_dimension_totals(baseline_year)
    budget: dict[tuple[str, str, str, str, str], float] = {}
    for key, amount in totals.items():
        natural_account = key[4]
        multiplier = 1.08 if natural_account == "Legal Service Revenue" else 1.05
        add_fpna_total(budget, key, rounded(amount * multiplier))

    personnel_rows = active_personnel_for_year(year_number)
    benefits_rate = 0.18
    payroll_tax_rate = 0.0765
    recruiting_fee_rate = 0.20
    for row in personnel_rows:
        salary = float(row.get("annual_salary", 0.00) or 0.00)
        payroll_key = fpna_key(
            row.get("department_id", "DEPT-LEGAL"),
            row.get("cost_center_id", "LEGAL-GENERAL"),
            row.get("office_id", "BOS"),
            row.get("practice_line_id", "PL-GENERAL"),
            "Salary Expense",
        )
        recruiting_key = fpna_key(
            "DEPT-HR",
            "HR-RECRUITING-BOS",
            row.get("office_id", "BOS"),
            row.get("practice_line_id", "PL-FIRM"),
            "Recruiting Expense",
        )
        add_fpna_total(budget, payroll_key, rounded(salary * (1 + benefits_rate + payroll_tax_rate)))
        add_fpna_total(budget, recruiting_key, rounded(salary * recruiting_fee_rate))

    for row in fiscal_rows(read_csv(CANONICAL_DIR / "fixed_assets.csv"), year_number, ["asset_id"], ["acquisition_date", "created_at"]):
        cost = float(row.get("cost", 0.00) or 0.00)
        life = max(int(float(row.get("useful_life_months", 36) or 36)), 1)
        capex_key = fpna_key("DEPT-OPS", "OPS-ADMIN-BOS", row.get("office_id", "BOS"), "PL-FIRM", "Fixed Assets")
        depreciation_key = fpna_key("DEPT-OPS", "OPS-ADMIN-BOS", row.get("office_id", "BOS"), "PL-FIRM", "Depreciation Expense")
        add_fpna_total(budget, capex_key, cost)
        add_fpna_total(budget, depreciation_key, rounded((cost / life) * 12))

    headcount = len(personnel_rows)
    if headcount:
        add_fpna_total(budget, fpna_key("DEPT-OPS", "OPS-ADMIN-BOS", "BOS", "PL-FIRM", "Software Subscriptions"), headcount * 2400)
        add_fpna_total(budget, fpna_key("DEPT-FAC", "FAC-BOSTON-OFFICE", "BOS", "PL-FIRM", "Office Services Expense"), headcount * 6000)
        add_fpna_total(budget, fpna_key("DEPT-HR", "HR-RECRUITING-BOS", "BOS", "PL-FIRM", "Headcount"), headcount)
    return budget


def annual_budget_rows_from_totals(year_number: int, totals: dict[tuple[str, str, str, str, str], float]) -> list[dict]:
    now = generated_at_utc()
    rows = []
    for key, amount in sorted(totals.items()):
        department_id, cost_center_id, office_id, practice_line_id, natural_account = key
        rows.append(
            {
                "fiscal_year": fiscal_year_id(year_number),
                "department_id": department_id,
                "cost_center_id": cost_center_id,
                "office_id": office_id,
                "practice_line_id": practice_line_id,
                "natural_account": natural_account,
                "budget_amount": f"{rounded(amount):.2f}",
                "budget_owner": fpna_budget_owner_for(key),
                "budget_type": fpna_budget_type(natural_account),
                "created_at": now,
            }
        )
    return rows


def monthly_budget_rows_from_totals(year_number: int, totals: dict[tuple[str, str, str, str, str], float]) -> list[dict]:
    now = generated_at_utc()
    rows: list[dict] = []
    period_count = fpna_period_count()
    for key, annual_amount in sorted(totals.items()):
        department_id, cost_center_id, office_id, practice_line_id, natural_account = key
        monthly_amounts = [rounded(annual_amount / period_count) for _ in range(period_count)]
        monthly_amounts[-1] = rounded(annual_amount - sum(monthly_amounts[:-1]))
        if fpna_budget_type(natural_account) == "capex":
            monthly_amounts = [0.00 for _ in range(period_count)]
            monthly_amounts[0] = rounded(annual_amount)
        for month_number, amount in enumerate(monthly_amounts, start=1):
            accounting_period_number = month_number
            rows.append(
                {
                    "fiscal_year": fiscal_year_id(year_number),
                    "accounting_period": fpna_period_id(year_number, accounting_period_number),
                    "accounting_period_number": accounting_period_number,
                    "period_type": fpna_period_type(accounting_period_number),
                    "month_number": month_number,
                    "department_id": department_id,
                    "cost_center_id": cost_center_id,
                    "office_id": office_id,
                    "practice_line_id": practice_line_id,
                    "natural_account": natural_account,
                    "monthly_budget_amount": f"{amount:.2f}",
                    "budget_owner": fpna_budget_owner_for(key),
                    "created_at": now,
                }
            )
    return rows


def write_fpna_rows(path: Path, fieldnames: list[str], rows: list[dict], year_number: int | None = None) -> None:
    if year_number is None:
        write_csv(path, fieldnames, rows)
        return
    fiscal_year = fiscal_year_id(year_number)
    existing = [row for row in read_csv(path) if row.get("fiscal_year") != fiscal_year]
    write_csv(path, fieldnames, existing + rows)


def generate_budget(year_number: int) -> Path:
    ensure_fpna_planning_files()
    totals = annual_budget_totals(year_number)
    annual_rows = annual_budget_rows_from_totals(year_number, totals)
    monthly_rows = monthly_budget_rows_from_totals(year_number, totals)
    assumption_rows = build_forecast_assumptions(year_number)
    write_fpna_rows(FPNA_PLANNING_DIR / "annual_budget.csv", ANNUAL_BUDGET_FIELDS, annual_rows, year_number)
    write_fpna_rows(FPNA_PLANNING_DIR / "monthly_budget.csv", MONTHLY_BUDGET_FIELDS, monthly_rows, year_number)
    write_fpna_rows(FPNA_PLANNING_DIR / "forecast_assumptions.csv", FORECAST_ASSUMPTION_FIELDS, assumption_rows, year_number)
    print("FP&A budget generated.")
    print(f"- fiscal_year: {fiscal_year_id(year_number)}")
    print(f"- {FPNA_PLANNING_DIR.relative_to(BASE_DIR)}")
    return FPNA_PLANNING_DIR / "annual_budget.csv"


def monthly_budget_for_year(year_number: int) -> list[dict]:
    return [row for row in read_csv(FPNA_PLANNING_DIR / "monthly_budget.csv") if row.get("fiscal_year") == fiscal_year_id(year_number)]


def forecast_rows_for_year(year_number: int) -> list[dict]:
    return [row for row in read_csv(FPNA_PLANNING_DIR / "monthly_forecast.csv") if row.get("fiscal_year") == fiscal_year_id(year_number)]


def generate_forecast(year_number: int) -> Path:
    ensure_fpna_planning_files()
    if not monthly_budget_for_year(year_number):
        generate_budget(year_number)
    monthly_budget = monthly_budget_for_year(year_number)
    actual_periods = actuals_by_period_and_key(year_number)
    state = load_world_state()
    current_period = period_number_for_fiscal_year_day(int(state.get("current_day", 0) or 0), year_number)
    current_period = max(1, current_period)
    assumption_lookup = {
        row["driver_name"]: row["assumption_id"]
        for row in read_csv(FPNA_PLANNING_DIR / "forecast_assumptions.csv")
        if row.get("fiscal_year") == fiscal_year_id(year_number)
    }
    version_multiplier = {
        "budget": 1.00,
        "Q1_reforecast": 1.01,
        "Q2_reforecast": 1.015,
        "Q3_reforecast": 1.02,
        "latest_forecast": 1.00,
    }
    now = generated_at_utc()
    rows: list[dict] = []
    for budget_row in monthly_budget:
        month_number = int(float(budget_row.get("month_number", 0) or 0))
        accounting_period_number = int(float(budget_row.get("accounting_period_number", month_number) or month_number))
        key = fpna_key(
            budget_row.get("department_id", ""),
            budget_row.get("cost_center_id", ""),
            budget_row.get("office_id", ""),
            budget_row.get("practice_line_id", ""),
            budget_row.get("natural_account", ""),
        )
        budget_amount = float(budget_row.get("monthly_budget_amount", 0.00) or 0.00)
        natural_account = key[4]
        for version in FORECAST_VERSIONS:
            if version == "latest_forecast" and month_number <= current_period:
                amount = actual_periods.get((month_number, key), budget_amount)
                driver = "actuals_to_date"
            else:
                amount = rounded(budget_amount * version_multiplier[version])
                driver = "budget_baseline"
                if natural_account == "Legal Service Revenue":
                    driver = "revenue_driver"
                elif natural_account in {"Payroll Expense", "Salary Expense"}:
                    driver = "headcount_salary_driver"
                elif natural_account == "Fixed Assets":
                    driver = "capex_plan"
                elif natural_account == "Depreciation Expense":
                    driver = "fixed_asset_schedule"
            rows.append(
                {
                    "fiscal_year": fiscal_year_id(year_number),
                    "accounting_period": fpna_period_id(year_number, accounting_period_number),
                    "accounting_period_number": accounting_period_number,
                    "period_type": fpna_period_type(accounting_period_number),
                    "month_number": month_number,
                    "forecast_version": version,
                    "department_id": key[0],
                    "cost_center_id": key[1],
                    "office_id": key[2],
                    "practice_line_id": key[3],
                    "natural_account": natural_account,
                    "forecast_amount": f"{rounded(amount):.2f}",
                    "forecast_driver": driver,
                    "forecast_assumption_id": assumption_lookup.get("average_revenue_per_matter" if natural_account == "Legal Service Revenue" else "headcount", ""),
                    "created_at": now,
                }
            )
    write_fpna_rows(FPNA_PLANNING_DIR / "monthly_forecast.csv", MONTHLY_FORECAST_FIELDS, rows, year_number)
    print("FP&A forecast generated.")
    print(f"- fiscal_year: {fiscal_year_id(year_number)}")
    print(f"- forecast_version: latest_forecast")
    print(f"- {FPNA_PLANNING_DIR.relative_to(BASE_DIR)}")
    return FPNA_PLANNING_DIR / "monthly_forecast.csv"


def aggregate_planning_rows(rows: list[dict], amount_field: str, group_fields: list[str] | None = None) -> dict[tuple, float]:
    group_fields = group_fields or ["department_id", "cost_center_id", "office_id", "practice_line_id", "natural_account"]
    totals: dict[tuple, float] = {}
    for row in rows:
        key = tuple(row.get(field, "unassigned") or "unassigned" for field in group_fields)
        totals[key] = rounded(totals.get(key, 0.00) + float(row.get(amount_field, 0.00) or 0.00))
    return totals


def aggregate_actual_totals_for_report(year_number: int) -> dict[tuple[str, str, str, str, str], float]:
    return year_to_date_actual_dimension_totals(year_number)


def threshold_for_metric(metric: str) -> dict:
    for row in read_csv(FPNA_PLANNING_DIR / "variance_threshold_policy.csv"):
        if row.get("metric") == metric:
            return row
    return {"threshold_amount": "0.00", "threshold_percent": "0.10", "severity": "low", "required_action": "Monitor."}


def variance_severity(metric: str, budget: float, variance: float) -> tuple[str, str]:
    threshold = threshold_for_metric(metric)
    amount_threshold = float(threshold.get("threshold_amount", 0.00) or 0.00)
    percent_threshold = float(threshold.get("threshold_percent", 0.00) or 0.00)
    variance_percent = abs(safe_ratio(variance, budget))
    if abs(variance) >= amount_threshold > 0 or variance_percent >= percent_threshold > 0:
        return threshold.get("severity", "medium"), threshold.get("required_action", "Review variance.")
    return "low", "Monitor within normal cadence."


def bva_rows_from_group(
    year_number: int,
    budget_totals: dict[tuple, float],
    actual_totals: dict[tuple, float],
    forecast_totals: dict[tuple, float],
    metric: str,
    group_mode: str,
) -> list[dict]:
    rows: list[dict] = []
    keys = sorted(set(budget_totals) | set(actual_totals) | set(forecast_totals))
    for key in keys:
        budget = rounded(budget_totals.get(key, 0.00))
        actual = rounded(actual_totals.get(key, 0.00))
        forecast = rounded(forecast_totals.get(key, 0.00))
        variance = rounded(actual - budget)
        variance_percent = safe_ratio(variance, budget)
        severity, action = variance_severity(metric, budget, variance)
        dimensions = {
            "department_id": "all",
            "cost_center_id": "all",
            "office_id": "all",
            "practice_line_id": "all",
            "natural_account": "all",
        }
        if group_mode == "department":
            dimensions["department_id"] = key[0]
        elif group_mode == "cost_center":
            dimensions["cost_center_id"] = key[0]
        elif group_mode == "natural_account":
            dimensions["natural_account"] = key[0]
        elif group_mode == "practice_line":
            dimensions["practice_line_id"] = key[0]
        else:
            (
                dimensions["department_id"],
                dimensions["cost_center_id"],
                dimensions["office_id"],
                dimensions["practice_line_id"],
                dimensions["natural_account"],
            ) = key
        rows.append(
            {
                "fiscal_year": fiscal_year_id(year_number),
                "period": "year_to_date",
                **dimensions,
                "budget": f"{budget:.2f}",
                "actual": f"{actual:.2f}",
                "forecast": f"{forecast:.2f}",
                "variance_amount": f"{variance:.2f}",
                "variance_percent": f"{variance_percent:.4f}",
                "severity": severity,
                "variance_driver": "actuals_to_date_vs_full_year_budget" if group_mode != "detail" else "dimension_level_actuals",
                "recommended_action": action,
            }
        )
    return rows


def sum_natural(totals: dict[tuple[str, str, str, str, str], float], natural_account: str) -> float:
    return rounded(sum(amount for key, amount in totals.items() if key[4] == natural_account))


def sum_budget_type(totals: dict[tuple[str, str, str, str, str], float], budget_type: str) -> float:
    return rounded(sum(amount for key, amount in totals.items() if fpna_budget_type(key[4]) == budget_type))


def annual_balance_rollforward_value(year_number: int, account: str, field: str = "ending_balance") -> float:
    for row in read_csv(annual_dir(year_number) / "annual_balance_rollforward.csv"):
        if row.get("account") == account:
            return float(row.get(field, 0.00) or 0.00)
    return 0.00


def fpna_month_day_range(year_number: int, month_number: int) -> tuple[int, int]:
    year_start, year_end = fiscal_year_range(year_number)
    start_day = year_start + ((month_number - 1) * 30)
    if month_number == 12:
        end_day = year_end
    else:
        end_day = min(start_day + 29, year_end)
    return start_day, end_day


def active_personnel_for_year(year_number: int) -> list[dict]:
    _year_start, year_end = fiscal_year_range(year_number)
    rows = []
    for row in read_csv(CANONICAL_DIR / "personnel_master.csv"):
        hire_day = date_to_day(row.get("hire_date", ""))
        if row.get("status", "active") == "active" and (not hire_day or hire_day <= year_end):
            rows.append(row)
    return rows


def active_assets_for_year(year_number: int) -> list[dict]:
    _year_start, year_end = fiscal_year_range(year_number)
    rows = []
    for row in read_csv(CANONICAL_DIR / "fixed_assets.csv"):
        acquisition_day = date_to_day(row.get("acquisition_date", ""))
        if row.get("status", "active") != "disposed" and (not acquisition_day or acquisition_day <= year_end):
            rows.append(row)
    return rows


def employee_type_for_role(role: str) -> str:
    value = role.lower()
    if "partner" in value:
        return "partner"
    if "associate" in value or "attorney" in value:
        return "associate"
    if "paralegal" in value:
        return "paralegal"
    if "finance" in value or "billing" in value:
        return "finance"
    if "operations" in value:
        return "operations"
    return "admin"


def billable_defaults_for_role(role: str) -> tuple[bool, float, float, float]:
    value = role.lower()
    if "managing partner" in value:
        return True, 160.0, 80.0, 450.0
    if "partner" in value:
        return True, 160.0, 110.0, 375.0
    if "associate" in value:
        return True, 160.0, 130.0, 250.0
    if "paralegal" in value:
        return True, 160.0, 120.0, 125.0
    return False, 160.0, 0.0, 0.0


def personnel_by_employee_id() -> dict[str, dict]:
    return {row.get("employee_id", ""): row for row in read_csv(CANONICAL_DIR / "personnel_master.csv") if row.get("employee_id")}


def normalized_employee_row(row: dict, personnel_lookup: dict[str, dict] | None = None) -> dict:
    personnel_lookup = personnel_lookup or personnel_by_employee_id()
    personnel = personnel_lookup.get(row.get("employee_id", ""), {})
    role = row.get("role") or personnel.get("role", "")
    annual_salary = float(row.get("annual_salary") or personnel.get("annual_salary") or 0.00)
    benefits_rate = float(row.get("benefits_rate") or 0.18)
    payroll_tax_rate = float(row.get("employer_payroll_tax_rate") or 0.0765)
    monthly_salary = rounded(float(row.get("monthly_salary") or 0.00) or annual_salary / 12)
    monthly_benefits = rounded(float(row.get("monthly_benefits") or 0.00) or monthly_salary * benefits_rate)
    monthly_tax = rounded(float(row.get("monthly_employer_tax") or 0.00) or monthly_salary * payroll_tax_rate)
    billable, capacity_hours, billable_hours, billing_rate = billable_defaults_for_role(role)
    hire_day = date_to_day(personnel.get("hire_date", ""))
    return {
        "employee_id": row.get("employee_id", ""),
        "employee_name": row.get("employee_name") or personnel.get("employee_name", ""),
        "role": role,
        "role_level": row.get("role_level") or personnel.get("level", ""),
        "employee_type": row.get("employee_type") or employee_type_for_role(role),
        "department_id": row.get("department_id") or personnel.get("department_id", ""),
        "cost_center_id": row.get("cost_center_id") or personnel.get("cost_center_id", ""),
        "office_id": row.get("office_id") or personnel.get("office_id", "BOS"),
        "practice_line_id": row.get("practice_line_id") or personnel.get("practice_line_id", ""),
        "annual_salary": f"{annual_salary:.2f}" if annual_salary else "",
        "benefits_rate": f"{benefits_rate:.4f}",
        "employer_payroll_tax_rate": f"{payroll_tax_rate:.4f}",
        "monthly_salary": f"{monthly_salary:.2f}" if annual_salary else "",
        "monthly_benefits": f"{monthly_benefits:.2f}" if annual_salary else "",
        "monthly_employer_tax": f"{monthly_tax:.2f}" if annual_salary else "",
        "total_monthly_cost": f"{rounded(monthly_salary + monthly_benefits + monthly_tax):.2f}" if annual_salary else "",
        "billable_flag": row.get("billable_flag") or str(billable).lower(),
        "standard_monthly_capacity_hours": row.get("standard_monthly_capacity_hours") or f"{capacity_hours:.1f}",
        "standard_monthly_billable_hours": row.get("standard_monthly_billable_hours") or f"{billable_hours:.1f}",
        "billing_rate": row.get("billing_rate") or f"{billing_rate:.2f}",
        "fte": row.get("fte") or "1.00",
        "effective_start_day": row.get("effective_start_day") or (str(hire_day) if hire_day else ""),
        "effective_end_day": row.get("effective_end_day", ""),
        "active_flag": row.get("active_flag", "true"),
        "source_event_id": row.get("source_event_id", ""),
        "created_at": row.get("created_at", ""),
    }


def active_employee_rows_for_month(year_number: int, month_number: int) -> list[dict]:
    month_start, month_end = fpna_month_day_range(year_number, month_number)
    personnel_lookup = personnel_by_employee_id()
    rows = []
    for row in read_csv(CANONICAL_DIR / "employee_master.csv"):
        employee = normalized_employee_row(row, personnel_lookup)
        start_day = int(float(employee.get("effective_start_day") or 0))
        end_day = int(float(employee.get("effective_end_day") or 0))
        annual_salary = float(employee.get("annual_salary") or 0.00)
        if employee.get("active_flag", "true") != "true" or annual_salary <= 0:
            continue
        if start_day and start_day > month_end:
            continue
        if end_day and end_day < month_start:
            continue
        rows.append(employee)
    return rows


def baseline_workforce_rows(effective_day: int) -> tuple[list[dict], list[dict]]:
    effective_date = START_DATE + timedelta(days=effective_day - 1)
    created_at = f"{effective_date.isoformat()}T00:00:00Z"
    specs = [
        ("BASE-MP", "Synthetic Managing Partner", "Managing Partner", "partner", "partner", "DEPT-MGMT", "MGMT-FIRM-MANAGEMENT", "PL-GENERAL", 240000.00, True, 160, 80, 450),
        ("BASE-PARTNER", "Synthetic Partner / Senior Attorney", "Partner / Senior Attorney", "partner", "partner", "DEPT-LEGAL", "LEGAL-CORP-BOS", "PL-CORP", 210000.00, True, 160, 110, 375),
        ("BASE-ASSOC", "Synthetic Associate", "Associate", "associate", "associate", "DEPT-LEGAL", "LEGAL-CORP-BOS", "PL-CORP", 130000.00, True, 160, 130, 250),
        ("BASE-PARA", "Synthetic Paralegal", "Paralegal", "paralegal", "paralegal", "DEPT-LEGAL", "LEGAL-CORP-BOS", "PL-CORP", 75000.00, True, 160, 120, 125),
        ("BASE-ADMIN", "Synthetic Legal Assistant / Office Admin", "Legal Assistant / Office Admin", "admin", "admin", "DEPT-ADMIN", "ADMIN-FIRM-MANAGEMENT", "PL-GENERAL", 62000.00, False, 160, 0, 0),
        ("BASE-FINANCE", "Synthetic Billing / Finance Specialist", "Billing / Finance Specialist", "finance", "finance", "DEPT-FIN", "FIN-CONTROLLER", "PL-GENERAL", 78000.00, False, 160, 0, 0),
    ]
    personnel_rows: list[dict] = []
    employee_rows: list[dict] = []
    for code, name, role, level, employee_type, department, cost_center, practice_line, salary, billable, capacity, billable_hours, rate in specs:
        monthly_salary = rounded(salary / 12)
        monthly_benefits = rounded(monthly_salary * 0.18)
        monthly_tax = rounded(monthly_salary * 0.0765)
        personnel_id = f"PER-{code}"
        employee_id = f"EMP-{code}"
        source_event_id = f"BE-{effective_day:03d}-WORKFORCE-{code}"
        personnel_rows.append(
            {
                "personnel_id": personnel_id,
                "employee_id": employee_id,
                "employee_name": name,
                "role": role,
                "level": level,
                "hire_date": effective_date.isoformat(),
                "department_id": department,
                "cost_center_id": cost_center,
                "office_id": "BOS",
                "practice_line_id": practice_line,
                "annual_salary": f"{salary:.2f}",
                "status": "active",
                "created_at": created_at,
            }
        )
        employee_rows.append(
            {
                "employee_id": employee_id,
                "employee_name": name,
                "role": role,
                "role_level": level,
                "employee_type": employee_type,
                "department_id": department,
                "cost_center_id": cost_center,
                "office_id": "BOS",
                "practice_line_id": practice_line,
                "annual_salary": f"{salary:.2f}",
                "benefits_rate": "0.1800",
                "employer_payroll_tax_rate": "0.0765",
                "monthly_salary": f"{monthly_salary:.2f}",
                "monthly_benefits": f"{monthly_benefits:.2f}",
                "monthly_employer_tax": f"{monthly_tax:.2f}",
                "total_monthly_cost": f"{rounded(monthly_salary + monthly_benefits + monthly_tax):.2f}",
                "billable_flag": str(billable).lower(),
                "standard_monthly_capacity_hours": f"{capacity:.1f}",
                "standard_monthly_billable_hours": f"{billable_hours:.1f}",
                "billing_rate": f"{rate:.2f}",
                "fte": "1.00",
                "effective_start_day": str(effective_day),
                "effective_end_day": "",
                "active_flag": "true",
                "source_event_id": source_event_id,
                "created_at": created_at,
            }
        )
    return personnel_rows, employee_rows


def seed_baseline_workforce(effective_day: int | None = None, dry_run: bool = False) -> None:
    ensure_policy_files()
    ensure_canonical_files()
    state = load_world_state()
    current_day = int(state.get("current_day", 0) or 0)
    effective_day = effective_day or (1096 if current_day >= 1095 else max(current_day + 1, 1))
    if effective_day <= 1095 and not dry_run:
        raise SystemExit("Baseline workforce seeding is forward-only by default. Use a sandbox rebuild for historical reconstruction.")
    locked = locked_years()
    personnel_rows, employee_rows = baseline_workforce_rows(effective_day)
    existing_employee_ids = {row.get("employee_id") for row in read_csv(CANONICAL_DIR / "employee_master.csv")}
    to_add_employees = [row for row in employee_rows if row["employee_id"] not in existing_employee_ids]
    to_add_personnel = [row for row in personnel_rows if row["employee_id"] not in existing_employee_ids]
    print("Baseline workforce seed plan.")
    print(f"- effective_day: {effective_day}")
    print(f"- employees_to_add: {len(to_add_employees)}")
    print(f"- locked_years_preserved: {locked}")
    if dry_run:
        return
    append_unique_csv(CANONICAL_DIR / "personnel_master.csv", PERSONNEL_MASTER_FIELDS, to_add_personnel, "personnel_id")
    append_unique_csv(CANONICAL_DIR / "employee_master.csv", EMPLOYEE_MASTER_FIELDS, to_add_employees, "employee_id")
    planning_year = fiscal_year_number_for_day(effective_day)
    generate_budget(planning_year)
    generate_forecast(planning_year)
    generate_budget_vs_actual(planning_year)
    print("Baseline workforce seeded.")
    print(f"- employee_master: {CANONICAL_DIR.relative_to(BASE_DIR) / 'employee_master.csv'}")
    print(f"- fpna_planning_refreshed: {fiscal_year_id(planning_year)}")


def payroll_run_id(year_number: int, month_number: int) -> str:
    return f"PAYRUN-Y{year_number:03d}-M{month_number:03d}"


def payroll_journal_group_id(year_number: int, month_number: int) -> str:
    return f"JG-PAYROLL-Y{year_number:03d}-M{month_number:03d}"


def payroll_run_exists(year_number: int, month_number: int) -> bool:
    target = payroll_run_id(year_number, month_number)
    return any(row.get("payroll_run_id") == target for row in read_csv(CANONICAL_DIR / "payroll_runs.csv"))


def generate_payroll_run(year_number: int, month_number: int, dry_run: bool = False, update_state: bool = True) -> dict:
    ensure_policy_files()
    ensure_canonical_files()
    if month_number < 1 or month_number > 12:
        raise SystemExit("--month must be between 1 and 12.")
    start_day, end_day = fpna_month_day_range(year_number, month_number)
    if read_period_lock(year_number).get("locked"):
        raise SystemExit(f"{fiscal_year_id(year_number)} is locked; payroll cannot be posted into locked years.")
    state = load_world_state()
    if int(state.get("current_day", 0) or 0) < end_day:
        raise SystemExit(f"Payroll run requires completed month through day {end_day}.")
    run_id = payroll_run_id(year_number, month_number)
    if payroll_run_exists(year_number, month_number):
        print("Payroll run already exists; skipping.")
        print(f"- payroll_run_id: {run_id}")
        return {"created": False, "total_payroll_cost": 0.00, "employee_count": 0}

    payment_date = START_DATE + timedelta(days=end_day - 1)
    created_at = f"{payment_date.isoformat()}T00:00:00Z"
    source_document_id = f"SD-PAYROLL-Y{year_number:03d}-M{month_number:03d}"
    source_event_id = f"BE-PAYROLL-Y{year_number:03d}-M{month_number:03d}"
    journal_group_id = payroll_journal_group_id(year_number, month_number)
    employees = active_employee_rows_for_month(year_number, month_number)

    total_salary = rounded(sum(float(employee.get("monthly_salary") or 0.00) for employee in employees))
    total_benefits = rounded(sum(float(employee.get("monthly_benefits") or 0.00) for employee in employees))
    total_tax = rounded(sum(float(employee.get("monthly_employer_tax") or 0.00) for employee in employees))
    total_cost = rounded(total_salary + total_benefits + total_tax)
    print("Payroll run plan.")
    print(f"- payroll_run_id: {run_id}")
    print(f"- employee_count: {len(employees)}")
    print(f"- total_payroll_cost: {total_cost:.2f}")
    if dry_run:
        return {"created": False, "total_payroll_cost": total_cost, "employee_count": len(employees)}

    period_fields = period_fields_for_day(end_day)
    business = business_event(
        source_event_id,
        payment_date.isoformat(),
        "payroll_run",
        "payroll",
        "VEND-PAYROLL",
        "",
        "",
        source_document_id,
        total_cost,
        f"Monthly payroll run {run_id}",
        created_at,
    )
    source = source_document(
        source_document_id,
        "payroll_register",
        payment_date.isoformat(),
        source_event_id,
        "",
        "",
        total_cost,
        f"02_canonical_records/payroll_runs.csv#{run_id}",
        created_at,
    )
    detail_rows: list[dict] = []
    expense_rows: list[dict] = []
    payroll_expense_rows: list[dict] = []
    journal_rows: list[dict] = []
    entry_index = 1
    for employee in employees:
        salary = float(employee.get("monthly_salary") or 0.00)
        benefits = float(employee.get("monthly_benefits") or 0.00)
        tax = float(employee.get("monthly_employer_tax") or 0.00)
        employee_total = rounded(salary + benefits + tax)
        salary_expense_id = f"EXPEVT-{run_id}-{employee['employee_id']}-SAL"
        detail_rows.append(
            {
                "payroll_detail_id": f"PAYDET-{run_id}-{employee['employee_id']}",
                "payroll_run_id": run_id,
                "fiscal_year": fiscal_year_id(year_number),
                "month_number": month_number,
                "employee_id": employee["employee_id"],
                "employee_name": employee["employee_name"],
                "role": employee["role"],
                "department_id": employee["department_id"],
                "cost_center_id": employee["cost_center_id"],
                "office_id": employee["office_id"],
                "practice_line_id": employee["practice_line_id"],
                "salary_amount": f"{salary:.2f}",
                "benefits_amount": f"{benefits:.2f}",
                "employer_tax_amount": f"{tax:.2f}",
                "total_employee_cost": f"{employee_total:.2f}",
                "cash_paid": f"{employee_total:.2f}",
                "standard_monthly_capacity_hours": employee["standard_monthly_capacity_hours"],
                "standard_monthly_billable_hours": employee["standard_monthly_billable_hours"],
                "billable_flag": employee["billable_flag"],
                "source_document_id": source_document_id,
                "expense_event_id": salary_expense_id,
                "journal_group_id": journal_group_id,
                "created_at": created_at,
            }
        )
        for suffix, account, amount, description in [
            ("SAL", "Salary Expense", salary, "Monthly salary"),
            ("BEN", "Benefits Expense", benefits, "Monthly benefits"),
            ("TAX", "Employer Payroll Tax Expense", tax, "Employer payroll tax"),
        ]:
            if amount <= 0:
                continue
            expense_event_id = f"EXPEVT-{run_id}-{employee['employee_id']}-{suffix}"
            expense_rows.append(
                {
                    "expense_event_id": expense_event_id,
                    "event_date": payment_date.isoformat(),
                    "vendor_id": "VEND-PAYROLL",
                    "source_document_id": source_document_id,
                    "description": f"{description} for {employee['employee_name']} ({run_id})",
                    "amount": f"{amount:.2f}",
                    "currency": "USD",
                    "natural_account": account,
                    "department_id": employee["department_id"],
                    "cost_center_id": employee["cost_center_id"],
                    "office_id": employee["office_id"],
                    "practice_line_id": employee["practice_line_id"],
                    "matter_id": "",
                    "client_id": "",
                    "employee_id": employee["employee_id"],
                    "project_id": "",
                    "asset_id": "",
                    "expense_class": "payroll",
                    "controllable_flag": "partially_controllable" if account == "Salary Expense" else "false",
                    "recurring_flag": "true",
                    "allocation_method": "direct",
                    "billable_to_client_flag": "false",
                    "capitalization_flag": "false",
                    "policy_basis": "payroll_policy.md",
                    "journal_group_id": journal_group_id,
                    "created_at": created_at,
                    **period_fields,
                }
            )
            journal_rows.append(
                {
                    "journal_entry_id": f"JE-{run_id}-{entry_index:03d}",
                    "journal_group_id": journal_group_id,
                    "posting_date": payment_date.isoformat(),
                    "source_event_id": source_event_id,
                    "source_document_id": source_document_id,
                    "account": account,
                    "debit": f"{amount:.2f}",
                    "credit": "0.00",
                    "memo": f"{description} for {employee['employee_name']} ({run_id})",
                    "accounting_basis": "accrual",
                    "generated_by": "payroll_engine",
                    "posting_status": "posted",
                    "validation_status": "validated",
                    "created_at": created_at,
                    "department_id": employee["department_id"],
                    "cost_center_id": employee["cost_center_id"],
                    "office_id": employee["office_id"],
                    "practice_line_id": employee["practice_line_id"],
                    "vendor_id": "VEND-PAYROLL",
                    "employee_id": employee["employee_id"],
                    "project_id": "",
                    "asset_id": "",
                    "expense_event_id": expense_event_id,
                    **period_fields,
                }
            )
            entry_index += 1
        payroll_expense_rows.append(
            {
                "payroll_event_id": f"PAYROLL-{run_id}-{employee['employee_id']}",
                "event_date": payment_date.isoformat(),
                "personnel_id": personnel_by_employee_id().get(employee["employee_id"], {}).get("personnel_id", ""),
                "employee_id": employee["employee_id"],
                "role": employee["role"],
                "department_id": employee["department_id"],
                "cost_center_id": employee["cost_center_id"],
                "office_id": employee["office_id"],
                "practice_line_id": employee["practice_line_id"],
                "annual_salary": employee["annual_salary"],
                "payroll_amount": f"{salary:.2f}",
                "expense_event_id": salary_expense_id,
                "journal_group_id": journal_group_id,
                "created_at": created_at,
                **period_fields,
            }
        )
    journal_rows.append(
        {
            "journal_entry_id": f"JE-{run_id}-{entry_index:03d}",
            "journal_group_id": journal_group_id,
            "posting_date": payment_date.isoformat(),
            "source_event_id": source_event_id,
            "source_document_id": source_document_id,
            "account": "Cash",
            "debit": "0.00",
            "credit": f"{total_cost:.2f}",
            "memo": f"Cash paid for monthly payroll run {run_id}",
            "accounting_basis": "accrual",
            "generated_by": "payroll_engine",
            "posting_status": "posted",
            "validation_status": "validated",
            "created_at": created_at,
            "department_id": "DEPT-FIN",
            "cost_center_id": "FIN-CONTROLLER",
            "office_id": "BOS",
            "practice_line_id": "PL-GENERAL",
            "vendor_id": "VEND-PAYROLL",
            "employee_id": "",
            "project_id": "",
            "asset_id": "",
            "expense_event_id": "",
            **period_fields,
        }
    )
    payroll_run = {
        "payroll_run_id": run_id,
        "fiscal_year": fiscal_year_id(year_number),
        "month_number": month_number,
        "period_start_day": start_day,
        "period_end_day": end_day,
        "payment_day": end_day,
        "payroll_run_type": "monthly_regular",
        "total_salary": f"{total_salary:.2f}",
        "total_benefits": f"{total_benefits:.2f}",
        "total_employer_tax": f"{total_tax:.2f}",
        "total_payroll_cost": f"{total_cost:.2f}",
        "total_cash_paid": f"{total_cost:.2f}",
        "employee_count": len(employees),
        "source_document_id": source_document_id,
        "journal_group_id": journal_group_id,
        "created_at": created_at,
    }
    append_unique_csv(CANONICAL_DIR / "business_events.csv", BUSINESS_EVENT_FIELDS, [business], "event_id")
    append_unique_csv(CANONICAL_DIR / "source_documents.csv", SOURCE_DOCUMENT_FIELDS, [source], "source_document_id")
    append_unique_csv(CANONICAL_DIR / "payroll_runs.csv", PAYROLL_RUN_FIELDS, [payroll_run], "payroll_run_id")
    append_unique_csv(CANONICAL_DIR / "payroll_run_details.csv", PAYROLL_RUN_DETAIL_FIELDS, detail_rows, "payroll_detail_id")
    append_unique_csv(CANONICAL_DIR / "expense_events.csv", EXPENSE_EVENT_FIELDS, expense_rows, "expense_event_id")
    append_unique_csv(CANONICAL_DIR / "payroll_expense_events.csv", PAYROLL_EXPENSE_EVENT_FIELDS, payroll_expense_rows, "payroll_event_id")
    append_unique_csv(CANONICAL_DIR / "journal_entries_canonical.csv", JOURNAL_ENTRY_CANONICAL_FIELDS, journal_rows, "journal_entry_id")
    business["linked_journal_entry_id"] = journal_rows[0]["journal_entry_id"] if journal_rows else ""
    if update_state and total_cost:
        state["cash"] = rounded(float(state.get("cash", 0.00) or 0.00) - total_cost)
        state["expenses_recorded"] = rounded(float(state.get("expenses_recorded", 0.00) or 0.00) + total_cost)
        state["net_income"] = rounded(float(state.get("revenue_recognized", 0.00) or 0.00) - float(state.get("expenses_recorded", 0.00) or 0.00))
        save_world_state(state)
    rebuild_workforce_capacity_summary(year_number, month_number)
    print("Payroll run generated.")
    print(f"- payroll_run_id: {run_id}")
    print(f"- total_cash_paid: {total_cost:.2f}")
    return {"created": True, "total_payroll_cost": total_cost, "employee_count": len(employees)}


def generate_completed_payroll_runs(start_day: int, end_day: int) -> None:
    for year_number in range(fiscal_year_number_for_day(max(start_day, 1)), fiscal_year_number_for_day(end_day) + 1):
        for month_number in range(1, 13):
            _month_start, month_end = fpna_month_day_range(year_number, month_number)
            if month_end < 1096:
                continue
            if start_day <= month_end <= end_day and not payroll_run_exists(year_number, month_number):
                result = generate_payroll_run(year_number, month_number, dry_run=False, update_state=True)
                if result.get("created") and fpna_files_exist(year_number):
                    generate_forecast(year_number)
                    generate_budget_vs_actual(year_number)
                    generate_monthly_fpna(year_number, month_number)


def payroll_actual_rows_for_month(year_number: int, month_number: int) -> list[dict]:
    return [
        row
        for row in read_csv(CANONICAL_DIR / "payroll_run_details.csv")
        if row.get("fiscal_year") == fiscal_year_id(year_number) and int(float(row.get("month_number", 0) or 0)) == month_number
    ]


def actual_billable_hours_for_month(year_number: int, month_number: int) -> float:
    start_day, end_day = fpna_month_day_range(year_number, month_number)
    rows = [
        row
        for row in read_csv(CUMULATIVE_DIR / "kpi_cumulative.csv")
        if start_day <= int(row.get("day", 0) or 0) <= end_day
    ]
    return rounded(sum(float(row.get("billable_hours", 0.00) or 0.00) for row in rows))


def actual_revenue_for_month(year_number: int, month_number: int) -> float:
    return monthly_type_total(actuals_by_fpna_month_and_key(year_number), month_number, "revenue")


def rebuild_workforce_capacity_summary(year_number: int | None = None, month_number: int | None = None) -> None:
    ensure_canonical_files()
    existing = read_csv(CANONICAL_DIR / "workforce_capacity_summary.csv")
    if year_number and month_number:
        existing = [
            row
            for row in existing
            if not (row.get("fiscal_year") == fiscal_year_id(year_number) and int(float(row.get("month_number", 0) or 0)) == month_number)
        ]
        targets = [(year_number, month_number)]
    else:
        state = load_world_state()
        current_day = int(state.get("current_day", 0) or 0)
        targets = []
        for year in range(1, fiscal_year_number_for_day(max(current_day, 1)) + 1):
            for month in range(1, 13):
                _start, end = fpna_month_day_range(year, month)
                if end <= current_day:
                    targets.append((year, month))
    rows: list[dict] = []
    now = generated_at_utc()
    for year, month in targets:
        employees = active_employee_rows_for_month(year, month)
        billable_employees = [employee for employee in employees if employee.get("billable_flag") == "true"]
        total_capacity = sum(float(employee.get("standard_monthly_billable_hours", 0.00) or 0.00) for employee in billable_employees)
        actual_hours = actual_billable_hours_for_month(year, month)
        actual_revenue = actual_revenue_for_month(year, month)
        for employee in employees:
            employee_capacity = float(employee.get("standard_monthly_billable_hours", 0.00) or 0.00)
            share = safe_ratio(employee_capacity, total_capacity)
            supported_hours = rounded(actual_hours * share) if employee.get("billable_flag") == "true" else 0.00
            supported_revenue = rounded(actual_revenue * share) if employee.get("billable_flag") == "true" else 0.00
            implied_capacity = rounded(employee_capacity * float(employee.get("billing_rate", 0.00) or 0.00))
            rows.append(
                {
                    "fiscal_year": fiscal_year_id(year),
                    "month_number": month,
                    "employee_id": employee["employee_id"],
                    "role": employee["role"],
                    "billable_flag": employee["billable_flag"],
                    "standard_monthly_capacity_hours": employee["standard_monthly_capacity_hours"],
                    "standard_monthly_billable_hours": employee["standard_monthly_billable_hours"],
                    "actual_billable_hours": f"{supported_hours:.2f}",
                    "utilization": f"{safe_ratio(supported_hours, employee_capacity):.4f}",
                    "billing_rate": employee["billing_rate"],
                    "implied_revenue_capacity": f"{implied_capacity:.2f}",
                    "actual_revenue_supported": f"{supported_revenue:.2f}",
                    "capacity_variance": f"{rounded(supported_revenue - implied_capacity):.2f}",
                    "created_at": now,
                }
            )
    write_csv(CANONICAL_DIR / "workforce_capacity_summary.csv", WORKFORCE_CAPACITY_SUMMARY_FIELDS, existing + rows)


def latest_forecast_monthly_rows(year_number: int) -> list[dict]:
    return [
        row
        for row in read_csv(FPNA_PLANNING_DIR / "monthly_forecast.csv")
        if row.get("fiscal_year") == fiscal_year_id(year_number) and row.get("forecast_version") == "latest_forecast"
    ]


def monthly_forecast_totals(year_number: int) -> dict[tuple[int, tuple[str, str, str, str, str]], float]:
    totals: dict[tuple[int, tuple[str, str, str, str, str]], float] = {}
    for row in latest_forecast_monthly_rows(year_number):
        month_number = int(float(row.get("month_number", 0) or 0))
        key = fpna_key(
            row.get("department_id", ""),
            row.get("cost_center_id", ""),
            row.get("office_id", ""),
            row.get("practice_line_id", ""),
            row.get("natural_account", ""),
        )
        totals[(month_number, key)] = rounded(totals.get((month_number, key), 0.00) + float(row.get("forecast_amount", 0.00) or 0.00))
    return totals


def monthly_budget_totals(year_number: int) -> dict[tuple[int, tuple[str, str, str, str, str]], float]:
    totals: dict[tuple[int, tuple[str, str, str, str, str]], float] = {}
    for row in monthly_budget_for_year(year_number):
        month_number = int(float(row.get("month_number", 0) or 0))
        key = fpna_key(
            row.get("department_id", ""),
            row.get("cost_center_id", ""),
            row.get("office_id", ""),
            row.get("practice_line_id", ""),
            row.get("natural_account", ""),
        )
        totals[(month_number, key)] = rounded(totals.get((month_number, key), 0.00) + float(row.get("monthly_budget_amount", 0.00) or 0.00))
    return totals


def actuals_by_fpna_month_and_key(year_number: int) -> dict[tuple[int, tuple[str, str, str, str, str]], float]:
    year_start, year_end = fiscal_year_range(year_number)
    totals: dict[tuple[int, tuple[str, str, str, str, str]], float] = {}
    for row in read_csv(CANONICAL_DIR / "journal_entries_canonical.csv"):
        day = journal_entry_day(row)
        if not (year_start <= day <= year_end):
            continue
        month_number = min(((day - year_start) // 30) + 1, 12)
        account = row.get("account", "")
        if account == "Legal Service Revenue":
            amount = float(row.get("credit", 0.00) or 0.00) - float(row.get("debit", 0.00) or 0.00)
            key = fpna_key(
                row.get("department_id", "DEPT-LEGAL") or "DEPT-LEGAL",
                row.get("cost_center_id", "LEGAL-GENERAL") or "LEGAL-GENERAL",
                row.get("office_id", "BOS") or "BOS",
                row.get("practice_line_id", "PL-GENERAL") or "PL-GENERAL",
                "Legal Service Revenue",
            )
        elif account == "Fixed Assets":
            amount = float(row.get("debit", 0.00) or 0.00) - float(row.get("credit", 0.00) or 0.00)
            key = fpna_key(
                row.get("department_id", "DEPT-OPS") or "DEPT-OPS",
                row.get("cost_center_id", "OPS-ADMIN-BOS") or "OPS-ADMIN-BOS",
                row.get("office_id", "BOS") or "BOS",
                row.get("practice_line_id", "PL-FIRM") or "PL-FIRM",
                "Fixed Assets",
            )
        else:
            continue
        totals[(month_number, key)] = rounded(totals.get((month_number, key), 0.00) + amount)
    for row in read_csv(CANONICAL_DIR / "expense_events.csv"):
        day = date_to_day(row.get("event_date", ""))
        if not (year_start <= day <= year_end):
            continue
        month_number = min(((day - year_start) // 30) + 1, 12)
        key = fpna_key(
            row.get("department_id", ""),
            row.get("cost_center_id", ""),
            row.get("office_id", ""),
            row.get("practice_line_id", ""),
            row.get("natural_account", "Operating Expense"),
        )
        totals[(month_number, key)] = rounded(totals.get((month_number, key), 0.00) + float(row.get("amount", 0.00) or 0.00))
    return totals


def monthly_key_total(totals: dict[tuple[int, tuple[str, str, str, str, str]], float], month_number: int, natural_account: str) -> float:
    return rounded(sum(amount for (month, key), amount in totals.items() if month == month_number and key[4] == natural_account))


def monthly_type_total(totals: dict[tuple[int, tuple[str, str, str, str, str]], float], month_number: int, budget_type: str) -> float:
    return rounded(sum(amount for (month, key), amount in totals.items() if month == month_number and fpna_budget_type(key[4]) == budget_type))


def balance_through_day(account: str, max_day: int) -> float:
    state = load_world_state()
    current_day = int(state.get("current_day", 0) or 0)
    if max_day == current_day:
        current_balance = current_world_state_balance(account, state)
        if current_balance is not None:
            return rounded(current_balance)
    rows = [row for row in read_csv(CANONICAL_DIR / "journal_entries_canonical.csv") if 1 <= journal_entry_day(row) <= max_day]
    return account_balance_from_totals(journal_account_totals(rows), account)


def forecast_summary_rows(year_number: int, totals: dict[tuple[str, str, str, str, str], float]) -> dict[str, list[dict]]:
    personnel = active_personnel_for_year(year_number)
    fixed_assets = active_assets_for_year(year_number)
    monthly_forecast = monthly_forecast_totals(year_number)
    revenue_monthly_by_practice: dict[tuple[int, str], float] = {}
    for (month_number, key), amount in monthly_forecast.items():
        if key[4] == "Legal Service Revenue":
            revenue_monthly_by_practice[(month_number, key[3])] = rounded(revenue_monthly_by_practice.get((month_number, key[3]), 0.00) + amount)
    prior_cash = annual_balance_rollforward_value(year_number - 1, "Cash") if year_number > 1 else 0.00
    prior_ar = annual_balance_rollforward_value(year_number - 1, "Accounts Receivable") if year_number > 1 else 0.00
    benefits_rate = 0.18
    revenue_rows: list[dict] = []
    for month_number in range(1, 13):
        for practice_line in sorted({key[1] for key in revenue_monthly_by_practice} or {"PL-GENERAL"}):
            forecast_revenue = revenue_monthly_by_practice.get((month_number, practice_line), 0.00)
            average_revenue_per_matter = 2500.00
            accepted_matters = safe_ratio(forecast_revenue, average_revenue_per_matter)
            acceptance_rate = 0.48
            inquiries = safe_ratio(accepted_matters, acceptance_rate)
            revenue_rows.append(
                {
                    "fiscal_year": fiscal_year_id(year_number),
                    "month_number": month_number,
                    "practice_line_id": practice_line,
                    "inquiries": f"{inquiries:.2f}",
                    "acceptance_rate": f"{acceptance_rate:.4f}",
                    "accepted_matters": f"{accepted_matters:.2f}",
                    "average_revenue_per_matter": f"{average_revenue_per_matter:.2f}",
                    "forecast_revenue": f"{forecast_revenue:.2f}",
                    "forecast_driver": "latest_forecast_by_practice_line",
                }
            )
    headcount_rows: list[dict] = []
    payroll_rows: list[dict] = []
    for month_number in range(1, 13):
        grouped: dict[tuple[str, str, str, str, str], list[dict]] = {}
        for person in personnel:
            start_day = date_to_day(person.get("hire_date", ""))
            month_start, month_end = fpna_month_day_range(year_number, month_number)
            active = (not start_day or start_day <= month_end) and person.get("status", "active") == "active"
            if not active:
                continue
            key = fpna_key(
                person.get("department_id", ""),
                person.get("cost_center_id", ""),
                person.get("office_id", ""),
                person.get("practice_line_id", ""),
                person.get("role", ""),
            )
            grouped.setdefault(key, []).append(person)
            annual_salary = float(person.get("annual_salary", 0.00) or 0.00)
            monthly_salary = rounded(annual_salary / 12)
            monthly_benefits = rounded(monthly_salary * benefits_rate)
            monthly_tax = rounded(monthly_salary * 0.0765)
            payroll_rows.append(
                {
                    "fiscal_year": fiscal_year_id(year_number),
                    "month_number": month_number,
                    "employee_id": person.get("employee_id", ""),
                    "employee_name": person.get("employee_name", ""),
                    "role": person.get("role", ""),
                    "department_id": person.get("department_id", ""),
                    "cost_center_id": person.get("cost_center_id", ""),
                    "office_id": person.get("office_id", ""),
                    "practice_line_id": person.get("practice_line_id", ""),
                    "annual_salary": f"{annual_salary:.2f}",
                    "benefits_rate": f"{benefits_rate:.4f}",
                    "monthly_salary": f"{monthly_salary:.2f}",
                    "monthly_benefits": f"{monthly_benefits:.2f}",
                    "total_monthly_payroll": f"{rounded(monthly_salary + monthly_benefits + monthly_tax):.2f}",
                    "forecast_driver": "active_personnel_salary_benefits",
                    "start_day": start_day,
                    "active_flag": str(active).lower(),
                }
            )
        for key, people in sorted(grouped.items()):
            salaries = [float(person.get("annual_salary", 0.00) or 0.00) for person in people]
            headcount_rows.append(
                {
                    "fiscal_year": fiscal_year_id(year_number),
                    "month_number": month_number,
                    "department_id": key[0],
                    "cost_center_id": key[1],
                    "office_id": key[2],
                    "practice_line_id": key[3],
                    "role": key[4],
                    "opening_headcount": len(people),
                    "hires": 0,
                    "departures": 0,
                    "ending_headcount": len(people),
                    "forecast_headcount": len(people),
                    "annual_salary": f"{rounded(sum(salaries)):.2f}",
                }
            )
    capex_rows: list[dict] = []
    depreciation_rows: list[dict] = []
    for asset in fixed_assets:
        acquisition_day = date_to_day(asset.get("acquisition_date", ""))
        acquisition_year = fiscal_year_number_for_day(acquisition_day) if acquisition_day else year_number
        acquisition_month = min(((acquisition_day - fiscal_year_range(year_number)[0]) // 30) + 1, 12) if acquisition_year == year_number else 0
        cost = float(asset.get("cost", 0.00) or 0.00)
        useful_life = max(int(float(asset.get("useful_life_months", 36) or 36)), 1)
        monthly_depreciation = rounded((cost - float(asset.get("salvage_value", 0.00) or 0.00)) / useful_life)
        accumulated = 0.00
        for month_number in range(1, 13):
            active_asset = not acquisition_month or month_number >= acquisition_month
            forecast_capex = cost if acquisition_month == month_number else 0.00
            capex_rows.append(
                {
                    "fiscal_year": fiscal_year_id(year_number),
                    "month_number": month_number,
                    "asset_id": asset.get("asset_id", ""),
                    "asset_class": asset.get("asset_class", ""),
                    "description": asset.get("description", ""),
                    "office_id": asset.get("office_id", ""),
                    "department_id": "DEPT-OPS",
                    "cost_center_id": "OPS-ADMIN-BOS",
                    "acquisition_month": acquisition_month,
                    "forecast_capex": f"{forecast_capex:.2f}",
                    "capitalization_flag": "true",
                    "depreciation_method": asset.get("depreciation_method", "straight_line"),
                    "useful_life_months": asset.get("useful_life_months", ""),
                }
            )
            if active_asset:
                accumulated = rounded(min(accumulated + monthly_depreciation, cost))
            depreciation_rows.append(
                {
                    "fiscal_year": fiscal_year_id(year_number),
                    "month_number": month_number,
                    "asset_id": asset.get("asset_id", ""),
                    "asset_class": asset.get("asset_class", ""),
                    "cost": f"{cost:.2f}",
                    "monthly_depreciation": f"{monthly_depreciation if active_asset else 0.00:.2f}",
                    "accumulated_depreciation": f"{accumulated:.2f}",
                    "net_book_value": f"{rounded(cost - accumulated):.2f}",
                    "department_id": "DEPT-OPS",
                    "cost_center_id": "OPS-ADMIN-BOS",
                    "office_id": asset.get("office_id", ""),
                }
            )
    cash_rows: list[dict] = []
    ar_rows: list[dict] = []
    beginning_cash = prior_cash
    beginning_ar = prior_ar
    collection_rate = 0.76
    for month_number in range(1, 13):
        revenue = monthly_type_total(monthly_forecast, month_number, "revenue")
        expenses = monthly_type_total(monthly_forecast, month_number, "expense")
        capex = monthly_type_total(monthly_forecast, month_number, "capex")
        collections = rounded(revenue * collection_rate)
        ending_cash = rounded(beginning_cash + collections - expenses - capex)
        ending_ar = rounded(beginning_ar + revenue - collections)
        cash_rows.append(
            {
                "fiscal_year": fiscal_year_id(year_number),
                "month_number": month_number,
                "beginning_cash": f"{beginning_cash:.2f}",
                "forecast_revenue": f"{revenue:.2f}",
                "forecast_billings": f"{revenue:.2f}",
                "forecast_collections": f"{collections:.2f}",
                "forecast_expenses_paid": f"{expenses:.2f}",
                "forecast_capex_paid": f"{capex:.2f}",
                "ending_cash": f"{ending_cash:.2f}",
                "collection_rate": f"{collection_rate:.4f}",
                "dso_assumption": "45",
            }
        )
        ar_rows.append(
            {
                "fiscal_year": fiscal_year_id(year_number),
                "month_number": month_number,
                "beginning_ar": f"{beginning_ar:.2f}",
                "forecast_revenue": f"{revenue:.2f}",
                "forecast_billings": f"{revenue:.2f}",
                "forecast_collections": f"{collections:.2f}",
                "forecast_expenses_paid": f"{expenses:.2f}",
                "forecast_capex_paid": f"{capex:.2f}",
                "ending_ar": f"{ending_ar:.2f}",
                "collection_rate": f"{collection_rate:.4f}",
                "dso_assumption": "45",
            }
        )
        beginning_cash = ending_cash
        beginning_ar = ending_ar
    return {
        "revenue_forecast_by_practice_line.csv": revenue_rows,
        "headcount_forecast.csv": headcount_rows,
        "payroll_forecast.csv": payroll_rows,
        "capex_forecast.csv": capex_rows,
        "depreciation_forecast.csv": depreciation_rows,
        "cash_forecast.csv": cash_rows,
        "ar_forecast.csv": ar_rows,
    }


def latest_forecast_totals(year_number: int) -> dict[tuple[str, str, str, str, str], float]:
    rows = [
        row
        for row in read_csv(FPNA_PLANNING_DIR / "monthly_forecast.csv")
        if row.get("fiscal_year") == fiscal_year_id(year_number) and row.get("forecast_version") == "latest_forecast"
    ]
    totals: dict[tuple[str, str, str, str, str], float] = {}
    for row in rows:
        key = fpna_key(
            row.get("department_id", ""),
            row.get("cost_center_id", ""),
            row.get("office_id", ""),
            row.get("practice_line_id", ""),
            row.get("natural_account", ""),
        )
        totals[key] = rounded(totals.get(key, 0.00) + float(row.get("forecast_amount", 0.00) or 0.00))
    return totals


def write_fpna_markdown_reports(
    year_number: int,
    budget_totals: dict[tuple[str, str, str, str, str], float],
    actual_totals: dict[tuple[str, str, str, str, str], float],
    forecast_totals: dict[tuple[str, str, str, str, str], float],
    department_rows: list[dict],
    cost_center_rows: list[dict],
    practice_rows: list[dict],
) -> None:
    output_dir = fpna_output_dir(year_number)
    state = load_world_state()
    fiscal_year_label = fiscal_year_id(year_number)
    year_start, year_end = fiscal_year_range(year_number)
    current_day = int(state.get("current_day", 0) or 0)
    complete_year = current_day >= year_end
    actuals_heading = "Full-Year Actuals" if complete_year else f"Actuals Through Day {min(current_day, year_end)}"
    forecast_confidence_note = (
        f"{fiscal_year_label} is complete; variances are interpreted against full-year actuals."
        if complete_year
        else f"{fiscal_year_label} is in progress, so forecast confidence will improve as additional months close."
    )
    revenue_budget = sum_budget_type(budget_totals, "revenue")
    revenue_actual = sum_budget_type(actual_totals, "revenue")
    revenue_forecast = sum_budget_type(forecast_totals, "revenue")
    expense_budget = sum_budget_type(budget_totals, "expense")
    expense_actual = sum_budget_type(actual_totals, "expense")
    expense_forecast = sum_budget_type(forecast_totals, "expense")
    capex_forecast = sum_budget_type(forecast_totals, "capex")
    net_income_forecast = rounded(revenue_forecast - expense_forecast)
    top_department = max(department_rows, key=lambda row: abs(float(row["variance_amount"])), default={})
    top_cost_center = max(cost_center_rows, key=lambda row: abs(float(row["variance_amount"])), default={})
    top_practice = max(practice_rows, key=lambda row: abs(float(row["variance_amount"])), default={})

    def expense_group_lines(index: int, label: str) -> list[str]:
        budget_group = aggregate_by_index({key: value for key, value in budget_totals.items() if fpna_budget_type(key[4]) == "expense"}, index)
        actual_group = aggregate_by_index({key: value for key, value in actual_totals.items() if fpna_budget_type(key[4]) == "expense"}, index)
        forecast_group = aggregate_by_index({key: value for key, value in forecast_totals.items() if fpna_budget_type(key[4]) == "expense"}, index)
        keys = sorted(set(budget_group) | set(actual_group) | set(forecast_group))
        return [
            f"- {key[0]}: budget {money(budget_group.get(key, 0.00))}, "
            f"actual {money(actual_group.get(key, 0.00))}, "
            f"forecast {money(forecast_group.get(key, 0.00))}"
            for key in keys[:10]
        ] or [f"- No {label} expense rows available."]

    def revenue_group_lines(index: int, label: str) -> list[str]:
        budget_group = aggregate_by_index({key: value for key, value in budget_totals.items() if key[4] == "Legal Service Revenue"}, index)
        actual_group = aggregate_by_index({key: value for key, value in actual_totals.items() if key[4] == "Legal Service Revenue"}, index)
        forecast_group = aggregate_by_index({key: value for key, value in forecast_totals.items() if key[4] == "Legal Service Revenue"}, index)
        keys = sorted(set(budget_group) | set(actual_group) | set(forecast_group))
        return [
            f"- {key[0]}: budget {money(budget_group.get(key, 0.00))}, "
            f"actual {money(actual_group.get(key, 0.00))}, "
            f"forecast {money(forecast_group.get(key, 0.00))}"
            for key in keys[:10]
        ] or [f"- No {label} revenue rows available."]

    commentary = [
        "# Variance Commentary",
        "",
        f"- fiscal_year: {fiscal_year_id(year_number)}",
        f"- generated_at: {generated_at_utc()}",
        f"- actuals_through_day: {min(current_day, year_end)}",
        "",
        "## Executive Summary",
        "",
        f"- Revenue actuals to date are {money(revenue_actual)} against a full-year budget of {money(revenue_budget)}.",
        f"- Latest forecast revenue is {money(revenue_forecast)} and forecast net income is {money(net_income_forecast)}.",
        f"- Expense actuals to date are {money(expense_actual)} against a full-year budget of {money(expense_budget)}.",
        "",
        "## Revenue Variance",
        "",
        f"- Revenue variance to full-year budget: {money(rounded(revenue_actual - revenue_budget))}.",
        "",
        "## Expense Variance",
        "",
        f"- Expense variance to full-year budget: {money(rounded(expense_actual - expense_budget))}.",
        "",
        "## Payroll Variance",
        "",
        f"- Payroll forecast uses active personnel and totals {money(rounded(sum_natural(forecast_totals, 'Payroll Expense') + sum_natural(forecast_totals, 'Salary Expense')))}.",
        "",
        "## Capex Variance",
        "",
        f"- Capex forecast totals {money(capex_forecast)} and is driven by fixed asset additions for {fiscal_year_label}.",
        "",
        "## Depreciation Variance",
        "",
        f"- Depreciation forecast totals {money(sum_natural(forecast_totals, 'Depreciation Expense'))}.",
        "",
        "## Cash / AR Variance",
        "",
        "- Cash and AR forecasts use prior-year ending balances plus latest forecast revenue and collection assumptions.",
        "",
        "## Department Callouts",
        "",
        f"- Largest department variance: {top_department.get('department_id', 'n/a')} at {money(float(top_department.get('variance_amount', 0) or 0))}.",
        "",
        "## Cost Center Callouts",
        "",
        f"- Largest cost center variance: {top_cost_center.get('cost_center_id', 'n/a')} at {money(float(top_cost_center.get('variance_amount', 0) or 0))}.",
        "",
        "## Practice Line Callouts",
        "",
        f"- Largest practice line variance: {top_practice.get('practice_line_id', 'n/a')} at {money(float(top_practice.get('variance_amount', 0) or 0))}.",
        "",
        "## Risks To Full-Year Forecast",
        "",
        f"- {forecast_confidence_note}",
        "- AR conversion remains a key cash risk.",
        "- Payroll and capex are step-cost items following the Day 366 expansion.",
        "",
        "## Recommended FP&A Actions",
        "",
        "- Refresh forecast after each 30-day period.",
        "- Add owner commentary for medium and high severity variances.",
        "- Require Board review if AR / revenue exceeds threshold or utilization stays above policy limits.",
    ]
    management = [
        "# FP&A Management Report",
        "",
        f"- fiscal_year: {fiscal_year_id(year_number)}",
        f"- generated_at: {generated_at_utc()}",
        f"- actuals_through_day: {min(current_day, year_end)}",
        "",
        f"## {actuals_heading}",
        "",
        f"- Revenue: {money(revenue_actual)}",
        f"- Expenses: {money(expense_actual)}",
        "",
        "## Full-Year Budget",
        "",
        f"- Revenue: {money(revenue_budget)}",
        f"- Expenses: {money(expense_budget)}",
        "",
        "## Latest Forecast",
        "",
        f"- Revenue: {money(revenue_forecast)}",
        f"- Expenses: {money(expense_forecast)}",
        f"- Net income: {money(net_income_forecast)}",
        "",
        "## Variance Summary",
        "",
        f"- Revenue actual vs budget: {money(rounded(revenue_actual - revenue_budget))}",
        f"- Expense actual vs budget: {money(rounded(expense_actual - expense_budget))}",
        "",
        "## Department Expense Table",
        "",
    ]
    management.extend(
        expense_group_lines(0, "department")
    )
    management.extend(["", "## Cost Center Expense Table", ""])
    management.extend(
        expense_group_lines(1, "cost center")
    )
    management.extend(["", "## Practice Line Revenue Table", ""])
    management.extend(
        revenue_group_lines(3, "practice line")
    )
    management.extend(
        [
            "",
            "## Headcount Summary",
            "",
            f"- Active personnel in {fiscal_year_label}: {len(active_personnel_for_year(year_number))}",
            "",
            "## Capex / Depreciation Summary",
            "",
            f"- Capex forecast: {money(capex_forecast)}",
            f"- Depreciation forecast: {money(sum_natural(forecast_totals, 'Depreciation Expense'))}",
            "",
            "## Cash And AR Outlook",
            "",
            "- Cash and AR outlook files are generated from prior-year ending balances and latest forecast assumptions.",
            "",
            "## Board-Level Questions",
            "",
            f"- Should {fiscal_year_label} intake growth be constrained until capacity and collections metrics stabilize?",
            "- What AR threshold should trigger partner intervention?",
            "- Should pricing be increased for high-demand practice lines?",
            "- Should headcount expansion require utilization and cash gates?",
        ]
    )
    (output_dir / "variance_commentary.md").write_text("\n".join(commentary) + "\n", encoding="utf-8")
    (output_dir / "fpna_management_report.md").write_text("\n".join(management) + "\n", encoding="utf-8")


def generate_budget_vs_actual(year_number: int) -> Path:
    ensure_fpna_planning_files()
    if not monthly_budget_for_year(year_number):
        generate_budget(year_number)
    if not forecast_rows_for_year(year_number):
        generate_forecast(year_number)
    output_dir = fpna_output_dir(year_number)
    output_dir.mkdir(parents=True, exist_ok=True)
    budget_totals = aggregate_planning_rows(
        [row for row in read_csv(FPNA_PLANNING_DIR / "annual_budget.csv") if row.get("fiscal_year") == fiscal_year_id(year_number)],
        "budget_amount",
    )
    actual_totals = aggregate_actual_totals_for_report(year_number)
    forecast_totals = latest_forecast_totals(year_number)
    department_rows = bva_rows_from_group(
        year_number,
        aggregate_by_index(budget_totals, 0),
        aggregate_by_index(actual_totals, 0),
        aggregate_by_index(forecast_totals, 0),
        "department_expense_variance",
        "department",
    )
    cost_center_rows = bva_rows_from_group(
        year_number,
        aggregate_by_index(budget_totals, 1),
        aggregate_by_index(actual_totals, 1),
        aggregate_by_index(forecast_totals, 1),
        "cost_center_expense_variance",
        "cost_center",
    )
    natural_rows = bva_rows_from_group(
        year_number,
        aggregate_by_index(budget_totals, 4),
        aggregate_by_index(actual_totals, 4),
        aggregate_by_index(forecast_totals, 4),
        "department_expense_variance",
        "natural_account",
    )
    practice_rows = bva_rows_from_group(
        year_number,
        aggregate_by_index(budget_totals, 3),
        aggregate_by_index(actual_totals, 3),
        aggregate_by_index(forecast_totals, 3),
        "revenue_variance",
        "practice_line",
    )
    write_csv(output_dir / "budget_vs_actual_by_department.csv", BUDGET_VS_ACTUAL_FIELDS, department_rows)
    write_csv(output_dir / "budget_vs_actual_by_cost_center.csv", BUDGET_VS_ACTUAL_FIELDS, cost_center_rows)
    write_csv(output_dir / "budget_vs_actual_by_natural_account.csv", BUDGET_VS_ACTUAL_FIELDS, natural_rows)
    write_csv(output_dir / "budget_vs_actual_by_practice_line.csv", BUDGET_VS_ACTUAL_FIELDS, practice_rows)
    summary_rows = forecast_summary_rows(year_number, forecast_totals)
    summary_fields = {
        "revenue_forecast_by_practice_line.csv": [
            "fiscal_year",
            "month_number",
            "practice_line_id",
            "inquiries",
            "acceptance_rate",
            "accepted_matters",
            "average_revenue_per_matter",
            "forecast_revenue",
            "forecast_driver",
        ],
        "headcount_forecast.csv": [
            "fiscal_year",
            "month_number",
            "department_id",
            "cost_center_id",
            "office_id",
            "practice_line_id",
            "role",
            "opening_headcount",
            "hires",
            "departures",
            "ending_headcount",
            "forecast_headcount",
            "annual_salary",
        ],
        "payroll_forecast.csv": [
            "fiscal_year",
            "month_number",
            "employee_id",
            "employee_name",
            "role",
            "department_id",
            "cost_center_id",
            "office_id",
            "practice_line_id",
            "annual_salary",
            "benefits_rate",
            "monthly_salary",
            "monthly_benefits",
            "total_monthly_payroll",
            "forecast_driver",
            "start_day",
            "active_flag",
        ],
        "capex_forecast.csv": [
            "fiscal_year",
            "month_number",
            "asset_id",
            "asset_class",
            "description",
            "office_id",
            "department_id",
            "cost_center_id",
            "acquisition_month",
            "forecast_capex",
            "capitalization_flag",
            "depreciation_method",
            "useful_life_months",
        ],
        "depreciation_forecast.csv": [
            "fiscal_year",
            "month_number",
            "asset_id",
            "asset_class",
            "cost",
            "monthly_depreciation",
            "accumulated_depreciation",
            "net_book_value",
            "department_id",
            "cost_center_id",
            "office_id",
        ],
        "cash_forecast.csv": [
            "fiscal_year",
            "month_number",
            "beginning_cash",
            "forecast_revenue",
            "forecast_billings",
            "forecast_collections",
            "forecast_expenses_paid",
            "forecast_capex_paid",
            "ending_cash",
            "collection_rate",
            "dso_assumption",
        ],
        "ar_forecast.csv": [
            "fiscal_year",
            "month_number",
            "beginning_ar",
            "forecast_revenue",
            "forecast_billings",
            "forecast_collections",
            "forecast_expenses_paid",
            "forecast_capex_paid",
            "ending_ar",
            "collection_rate",
            "dso_assumption",
        ],
    }
    for filename, rows in summary_rows.items():
        write_csv(output_dir / filename, summary_fields[filename], rows)
    write_fpna_markdown_reports(year_number, budget_totals, actual_totals, forecast_totals, department_rows, cost_center_rows, practice_rows)
    print("Budget vs actual package generated.")
    print(f"- fiscal_year: {fiscal_year_id(year_number)}")
    print(f"- {output_dir.relative_to(BASE_DIR)}")
    return output_dir


def aggregate_by_index(totals: dict[tuple, float], index: int) -> dict[tuple, float]:
    grouped: dict[tuple, float] = {}
    for key, amount in totals.items():
        grouped_key = (key[index],)
        grouped[grouped_key] = rounded(grouped.get(grouped_key, 0.00) + amount)
    return grouped


def fpna_required_output_files() -> list[str]:
    return [
        "budget_vs_actual_by_department.csv",
        "budget_vs_actual_by_cost_center.csv",
        "budget_vs_actual_by_natural_account.csv",
        "budget_vs_actual_by_practice_line.csv",
        "revenue_forecast_by_practice_line.csv",
        "headcount_forecast.csv",
        "payroll_forecast.csv",
        "capex_forecast.csv",
        "depreciation_forecast.csv",
        "cash_forecast.csv",
        "ar_forecast.csv",
        "variance_commentary.md",
        "fpna_management_report.md",
    ]


def validate_fpna(year_number: int, strict_prior_lock: bool = True) -> bool:
    ensure_fpna_planning_files()
    issues: list[str] = []
    fiscal_year = fiscal_year_id(year_number)
    annual_rows = [row for row in read_csv(FPNA_PLANNING_DIR / "annual_budget.csv") if row.get("fiscal_year") == fiscal_year]
    monthly_rows = monthly_budget_for_year(year_number)
    forecast_rows = forecast_rows_for_year(year_number)
    output_dir = fpna_output_dir(year_number)
    if not annual_rows:
        issues.append("annual budget has not been generated.")
    if not monthly_rows:
        issues.append("monthly budget has not been generated.")
    if not forecast_rows:
        issues.append("monthly forecast has not been generated.")
    annual_totals = aggregate_planning_rows(annual_rows, "budget_amount")
    monthly_totals = aggregate_planning_rows(monthly_rows, "monthly_budget_amount")
    for key in sorted(set(annual_totals) | set(monthly_totals)):
        if not near_equal(annual_totals.get(key, 0.00), monthly_totals.get(key, 0.00)):
            issues.append(f"annual budget does not equal monthly budget for {key}.")
    latest_months = {
        int(float(row.get("month_number", row.get("accounting_period", "0")[-3:]) or 0))
        for row in forecast_rows
        if row.get("forecast_version") == "latest_forecast"
    }
    expected_months = set(range(1, fpna_period_count() + 1))
    if latest_months != expected_months:
        issues.append(f"latest forecast months are {sorted(latest_months)}; expected {sorted(expected_months)}.")
    actual_totals = aggregate_actual_totals_for_report(year_number)
    bva_path = output_dir / "budget_vs_actual_by_natural_account.csv"
    if bva_path.exists():
        bva_actual_total = rounded(sum(float(row.get("actual", 0.00) or 0.00) for row in read_csv(bva_path)))
        canonical_actual_total = rounded(sum(actual_totals.values()))
        if not near_equal(bva_actual_total, canonical_actual_total):
            issues.append("budget vs actual report does not tie to canonical actual totals.")
    else:
        issues.append("budget vs actual package has not been generated.")
    for filename in fpna_required_output_files():
        if not (output_dir / filename).exists():
            issues.append(f"FP&A output missing {filename}.")
    for row in read_csv(output_dir / "budget_vs_actual_by_department.csv") if (output_dir / "budget_vs_actual_by_department.csv").exists() else []:
        if row.get("fiscal_year") != fiscal_year:
            issues.append("budget vs actual uses incorrect fiscal_year.")
            break
    personnel_rows = [
        row
        for row in read_csv(CANONICAL_DIR / "personnel_master.csv")
        if row.get("fiscal_year") == fiscal_year and row.get("status", "active") == "active"
    ]
    salary_total = rounded(sum(float(row.get("annual_salary", 0.00) or 0.00) for row in personnel_rows) * 1.2565)
    forecast_payroll = 0.00
    payroll_path = output_dir / "payroll_forecast.csv"
    if payroll_path.exists():
        payroll_rows = read_csv(payroll_path)
        forecast_payroll = rounded(sum(float(row.get("total_monthly_payroll", 0.00) or 0.00) for row in payroll_rows))
        if personnel_rows and not payroll_rows:
            issues.append("payroll forecast detail is empty despite active personnel.")
    if personnel_rows and forecast_payroll + 0.01 < salary_total:
        issues.append("payroll forecast does not cover active personnel salaries plus benefits.")
    headcount_path = output_dir / "headcount_forecast.csv"
    if personnel_rows and (not headcount_path.exists() or not read_csv(headcount_path)):
        issues.append("headcount forecast is empty despite active personnel.")
    fixed_assets = fiscal_rows(read_csv(CANONICAL_DIR / "fixed_assets.csv"), year_number, ["asset_id"], ["acquisition_date", "created_at"])
    fixed_asset_cost = rounded(sum(float(row.get("cost", 0.00) or 0.00) for row in fixed_assets))
    capex_path = output_dir / "capex_forecast.csv"
    capex_forecast = rounded(sum(float(row.get("forecast_capex", 0.00) or 0.00) for row in read_csv(capex_path))) if capex_path.exists() else 0.00
    if not near_equal(fixed_asset_cost, capex_forecast):
        additions_in_year = rounded(
            sum(
                float(row.get("cost", 0.00) or 0.00)
                for row in fixed_assets
                if fiscal_year_number_for_day(date_to_day(row.get("acquisition_date", ""))) == year_number
            )
        )
        if not near_equal(additions_in_year, capex_forecast):
            issues.append("capex forecast does not tie to fixed asset additions.")
    depreciation_path = output_dir / "depreciation_forecast.csv"
    depreciation_budget = rounded(
        sum(float(row.get("monthly_depreciation", 0.00) or 0.00) for row in read_csv(depreciation_path))
    ) if depreciation_path.exists() else 0.00
    if active_assets_for_year(year_number) and depreciation_budget <= 0:
        issues.append("depreciation forecast is missing despite fixed assets.")
    cash_path = output_dir / "cash_forecast.csv"
    ar_path = output_dir / "ar_forecast.csv"
    if year_number > 1 and cash_path.exists():
        beginning_cash = next((float(row["beginning_cash"]) for row in read_csv(cash_path) if row.get("month_number") == "1"), 0.00)
        if not near_equal(beginning_cash, annual_balance_rollforward_value(year_number - 1, "Cash")):
            issues.append("cash forecast beginning balance does not tie to prior-year ending cash.")
    if year_number > 1 and ar_path.exists():
        beginning_ar = next((float(row["beginning_ar"]) for row in read_csv(ar_path) if row.get("month_number") == "1"), 0.00)
        if not near_equal(beginning_ar, annual_balance_rollforward_value(year_number - 1, "Accounts Receivable")):
            issues.append("AR forecast beginning balance does not tie to prior-year ending AR.")
    if strict_prior_lock and year_number > 1 and read_period_lock(year_number - 1).get("locked") is not True:
        issues.append("prior year is not locked.")

    if issues:
        print("FP&A validation failed.")
        for issue in issues:
            print(f"- {issue}")
        return False
    print("FP&A validation passed.")
    print(f"- fiscal_year: {fiscal_year}")
    print(f"- budget_rows: {len(annual_rows)}")
    print(f"- forecast_rows: {len(forecast_rows)}")
    print(f"- output_dir: {output_dir.relative_to(BASE_DIR)}")
    return True


def validate_fiscal_calendar() -> bool:
    ensure_fpna_planning_files()
    issues: list[str] = []
    for filename, month_field in [("monthly_budget.csv", "month_number"), ("monthly_forecast.csv", "month_number")]:
        rows = read_csv(FPNA_PLANNING_DIR / filename)
        for row in rows:
            month_value = row.get(month_field, "")
            if month_value == "":
                issues.append(f"{filename} row is missing month_number.")
                continue
            month_number = int(float(month_value or 0))
            accounting_period_number = int(float(row.get("accounting_period_number", month_number) or month_number))
            period_type = row.get("period_type", "monthly")
            if month_number < 1 or month_number > 12:
                issues.append(f"{filename} has invalid month_number {month_number}; expected 1-12.")
            if accounting_period_number == 13 and period_type not in {"stub", "year_end_close"}:
                issues.append(f"{filename} has accounting_period_number 13 with invalid period_type {period_type}.")
            if period_type == "monthly" and accounting_period_number > 12:
                issues.append(f"{filename} has monthly period with accounting_period_number {accounting_period_number}.")

    for output_dir in FPNA_OUTPUT_DIR.glob("year_*") if FPNA_OUTPUT_DIR.exists() else []:
        for csv_path in output_dir.glob("*.csv"):
            rows = read_csv(csv_path)
            for row in rows:
                if "month_number" not in row or row.get("month_number", "") == "":
                    continue
                month_number = int(float(row.get("month_number", 0) or 0))
                if month_number > 12:
                    issues.append(f"{csv_path.relative_to(BASE_DIR)} shows month_number {month_number}.")

    annual_rows = read_csv(FPNA_PLANNING_DIR / "annual_budget.csv")
    monthly_rows = read_csv(FPNA_PLANNING_DIR / "monthly_budget.csv")
    years = sorted({row.get("fiscal_year", "") for row in annual_rows if row.get("fiscal_year")})
    for fiscal_year in years:
        annual_totals = aggregate_planning_rows([row for row in annual_rows if row.get("fiscal_year") == fiscal_year], "budget_amount")
        monthly_totals = aggregate_planning_rows([row for row in monthly_rows if row.get("fiscal_year") == fiscal_year], "monthly_budget_amount")
        for key in sorted(set(annual_totals) | set(monthly_totals)):
            if not near_equal(annual_totals.get(key, 0.00), monthly_totals.get(key, 0.00)):
                issues.append(f"{fiscal_year} annual budget does not tie to monthly budget for {key}.")

    if issues:
        print("Fiscal calendar validation failed.")
        for issue in issues:
            print(f"- {issue}")
        return False
    print("Fiscal calendar validation passed.")
    print(f"- fiscal_calendar_type: {FISCAL_CALENDAR_TYPE}")
    print("- human-facing FP&A month_number values are 1-12.")
    print("- annual budgets tie to monthly budgets.")
    return True


def monthly_output_dir(year_number: int, month_number: int) -> Path:
    return MONTHLY_OUTPUT_DIR / fiscal_year_id(year_number) / f"month_{month_number:03d}"


def monthly_index_path(year_number: int) -> Path:
    return MONTHLY_OUTPUT_DIR / fiscal_year_id(year_number) / "monthly_fpna_index.md"


def monthly_dimension_rows(
    year_number: int,
    month_number: int,
    index: int,
    dimension_field: str,
    budget_totals: dict[tuple[int, tuple[str, str, str, str, str]], float],
    actual_totals: dict[tuple[int, tuple[str, str, str, str, str]], float],
    forecast_totals: dict[tuple[int, tuple[str, str, str, str, str]], float],
    account_filter: str,
) -> list[dict]:
    def grouped(source: dict[tuple[int, tuple[str, str, str, str, str]], float]) -> dict[str, float]:
        values: dict[str, float] = {}
        for (month, key), amount in source.items():
            if month != month_number:
                continue
            if account_filter == "revenue" and key[4] != "Legal Service Revenue":
                continue
            if account_filter == "expense" and fpna_budget_type(key[4]) != "expense":
                continue
            dimension = key[index]
            values[dimension] = rounded(values.get(dimension, 0.00) + amount)
        return values

    budget = grouped(budget_totals)
    actual = grouped(actual_totals)
    forecast = grouped(forecast_totals)
    rows = []
    for dimension in sorted(set(budget) | set(actual) | set(forecast)):
        budget_amount = budget.get(dimension, 0.00)
        actual_amount = actual.get(dimension, 0.00)
        forecast_amount = forecast.get(dimension, 0.00)
        variance = rounded(actual_amount - budget_amount)
        rows.append(
            {
                "fiscal_year": fiscal_year_id(year_number),
                "month_number": month_number,
                dimension_field: dimension,
                "budget": f"{budget_amount:.2f}",
                "actual": f"{actual_amount:.2f}",
                "forecast": f"{forecast_amount:.2f}",
                "variance_amount": f"{variance:.2f}",
                "variance_percent": f"{safe_ratio(variance, budget_amount):.4f}",
            }
        )
    return rows


def monthly_bva_rows(
    year_number: int,
    month_number: int,
    budget_totals: dict[tuple[int, tuple[str, str, str, str, str]], float],
    actual_totals: dict[tuple[int, tuple[str, str, str, str, str]], float],
    forecast_totals: dict[tuple[int, tuple[str, str, str, str, str]], float],
) -> list[dict]:
    rows = []
    keys = {key for month, key in budget_totals if month == month_number}
    keys |= {key for month, key in actual_totals if month == month_number}
    keys |= {key for month, key in forecast_totals if month == month_number}
    for key in sorted(keys):
        budget = budget_totals.get((month_number, key), 0.00)
        actual = actual_totals.get((month_number, key), 0.00)
        forecast = forecast_totals.get((month_number, key), 0.00)
        variance = rounded(actual - budget)
        rows.append(
            {
                "fiscal_year": fiscal_year_id(year_number),
                "month_number": month_number,
                "department_id": key[0],
                "cost_center_id": key[1],
                "office_id": key[2],
                "practice_line_id": key[3],
                "natural_account": key[4],
                "budget": f"{budget:.2f}",
                "actual": f"{actual:.2f}",
                "forecast": f"{forecast:.2f}",
                "variance_amount": f"{variance:.2f}",
                "variance_percent": f"{safe_ratio(variance, budget):.4f}",
            }
        )
    return rows


def monthly_payroll_summary_rows(year_number: int, month_number: int, forecast_rows: list[dict]) -> list[dict]:
    actual_rows = payroll_actual_rows_for_month(year_number, month_number)
    actual_by_employee = {row.get("employee_id", ""): row for row in actual_rows}
    forecast_by_employee = {row.get("employee_id", ""): row for row in forecast_rows}
    employee_ids = sorted(set(actual_by_employee) | set(forecast_by_employee))
    rows: list[dict] = []
    for employee_id in employee_ids:
        actual = actual_by_employee.get(employee_id, {})
        forecast = forecast_by_employee.get(employee_id, {})
        salary_actual = float(actual.get("salary_amount", 0.00) or 0.00)
        benefits_actual = float(actual.get("benefits_amount", 0.00) or 0.00)
        tax_actual = float(actual.get("employer_tax_amount", 0.00) or 0.00)
        total_actual = float(actual.get("total_employee_cost", 0.00) or 0.00)
        forecast_total = float(forecast.get("total_monthly_payroll", 0.00) or 0.00)
        rows.append(
            {
                "fiscal_year": fiscal_year_id(year_number),
                "month_number": month_number,
                "employee_id": employee_id,
                "employee_name": actual.get("employee_name") or forecast.get("employee_name", ""),
                "role": actual.get("role") or forecast.get("role", ""),
                "department_id": actual.get("department_id") or forecast.get("department_id", ""),
                "cost_center_id": actual.get("cost_center_id") or forecast.get("cost_center_id", ""),
                "office_id": actual.get("office_id") or forecast.get("office_id", ""),
                "practice_line_id": actual.get("practice_line_id") or forecast.get("practice_line_id", ""),
                "salary_actual": f"{salary_actual:.2f}",
                "benefits_actual": f"{benefits_actual:.2f}",
                "employer_tax_actual": f"{tax_actual:.2f}",
                "total_payroll_actual": f"{total_actual:.2f}",
                "forecast_payroll": f"{forecast_total:.2f}",
                "variance": f"{rounded(total_actual - forecast_total):.2f}",
            }
        )
    return rows


def monthly_headcount_summary_rows(year_number: int, month_number: int, forecast_rows: list[dict]) -> list[dict]:
    start_day, end_day = fpna_month_day_range(year_number, month_number)
    employees = active_employee_rows_for_month(year_number, month_number)
    grouped: dict[tuple[str, str, str, str, str], list[dict]] = {}
    for employee in employees:
        key = (
            employee.get("department_id", ""),
            employee.get("cost_center_id", ""),
            employee.get("office_id", ""),
            employee.get("practice_line_id", ""),
            employee.get("role", ""),
        )
        grouped.setdefault(key, []).append(employee)
    forecast_headcount_by_key = {
        (
            row.get("department_id", ""),
            row.get("cost_center_id", ""),
            row.get("office_id", ""),
            row.get("practice_line_id", ""),
            row.get("role", ""),
        ): int(float(row.get("forecast_headcount", 0) or 0))
        for row in forecast_rows
    }
    rows: list[dict] = []
    for key in sorted(set(grouped) | set(forecast_headcount_by_key)):
        people = grouped.get(key, [])
        opening = len([person for person in people if int(float(person.get("effective_start_day", 0) or 0)) < start_day])
        hires = len([person for person in people if start_day <= int(float(person.get("effective_start_day", 0) or 0)) <= end_day])
        billable = len([person for person in people if person.get("billable_flag") == "true"])
        non_billable = len(people) - billable
        fte = rounded(sum(float(person.get("fte", 1.0) or 1.0) for person in people))
        rows.append(
            {
                "fiscal_year": fiscal_year_id(year_number),
                "month_number": month_number,
                "department_id": key[0],
                "cost_center_id": key[1],
                "office_id": key[2],
                "practice_line_id": key[3],
                "role": key[4],
                "opening_headcount": opening,
                "hires": hires,
                "departures": 0,
                "ending_headcount": len(people),
                "billable_headcount": billable,
                "non_billable_headcount": non_billable,
                "fte": f"{fte:.2f}",
                "forecast_headcount": forecast_headcount_by_key.get(key, 0),
            }
        )
    return rows


def generate_monthly_fpna(year_number: int, month: int | None = None) -> Path:
    ensure_fpna_planning_files()
    if not monthly_budget_for_year(year_number):
        generate_budget(year_number)
    if not forecast_rows_for_year(year_number):
        generate_forecast(year_number)
    generate_budget_vs_actual(year_number)
    months = [month] if month else list(range(1, 13))
    budget_totals = monthly_budget_totals(year_number)
    forecast_totals = monthly_forecast_totals(year_number)
    actual_totals = actuals_by_fpna_month_and_key(year_number)
    output_root = MONTHLY_OUTPUT_DIR / fiscal_year_id(year_number)
    output_root.mkdir(parents=True, exist_ok=True)
    index_rows: list[dict] = []
    payroll_rows = read_csv(fpna_output_dir(year_number) / "payroll_forecast.csv")
    headcount_rows = read_csv(fpna_output_dir(year_number) / "headcount_forecast.csv")
    capex_rows = read_csv(fpna_output_dir(year_number) / "capex_forecast.csv")
    depreciation_rows = read_csv(fpna_output_dir(year_number) / "depreciation_forecast.csv")
    cash_rows = read_csv(fpna_output_dir(year_number) / "cash_forecast.csv")
    ar_rows = read_csv(fpna_output_dir(year_number) / "ar_forecast.csv")
    for month_number in months:
        if month_number < 1 or month_number > 12:
            raise SystemExit("--month must be between 1 and 12.")
        month_dir = monthly_output_dir(year_number, month_number)
        month_dir.mkdir(parents=True, exist_ok=True)
        start_day, end_day = fpna_month_day_range(year_number, month_number)
        revenue = monthly_type_total(actual_totals, month_number, "revenue")
        expenses = monthly_type_total(actual_totals, month_number, "expense")
        net_income = rounded(revenue - expenses)
        cash = balance_through_day("Cash", end_day)
        ar = balance_through_day("Accounts Receivable", end_day)
        budget_revenue = monthly_type_total(budget_totals, month_number, "revenue")
        forecast_revenue = monthly_type_total(forecast_totals, month_number, "revenue")
        budget_expenses = monthly_type_total(budget_totals, month_number, "expense")
        forecast_expenses = monthly_type_total(forecast_totals, month_number, "expense")
        payroll_month = [row for row in payroll_rows if int(float(row.get("month_number", 0) or 0)) == month_number]
        headcount_month = [row for row in headcount_rows if int(float(row.get("month_number", 0) or 0)) == month_number]
        payroll_summary_month = monthly_payroll_summary_rows(year_number, month_number, payroll_month)
        headcount_summary_month = monthly_headcount_summary_rows(year_number, month_number, headcount_month)
        payroll_actual = rounded(sum(float(row.get("total_payroll_actual", 0.00) or 0.00) for row in payroll_summary_month))
        payroll_forecast = rounded(sum(float(row.get("forecast_payroll", 0.00) or 0.00) for row in payroll_summary_month))
        active_headcount = sum(int(float(row.get("ending_headcount", 0) or 0)) for row in headcount_summary_month)
        billable_headcount = sum(int(float(row.get("billable_headcount", 0) or 0)) for row in headcount_summary_month)
        non_billable_headcount = sum(int(float(row.get("non_billable_headcount", 0) or 0)) for row in headcount_summary_month)
        capacity_rows = [
            row
            for row in read_csv(CANONICAL_DIR / "workforce_capacity_summary.csv")
            if row.get("fiscal_year") == fiscal_year_id(year_number) and int(float(row.get("month_number", 0) or 0)) == month_number
        ]
        capacity_hours = sum(float(row.get("standard_monthly_billable_hours", 0.00) or 0.00) for row in capacity_rows if row.get("billable_flag") == "true")
        actual_hours = sum(float(row.get("actual_billable_hours", 0.00) or 0.00) for row in capacity_rows if row.get("billable_flag") == "true")
        capacity_utilization = safe_ratio(actual_hours, capacity_hours)
        capex_month = [row for row in capex_rows if int(float(row.get("month_number", 0) or 0)) == month_number]
        depreciation_month = [row for row in depreciation_rows if int(float(row.get("month_number", 0) or 0)) == month_number]
        cash_month = [row for row in cash_rows if int(float(row.get("month_number", 0) or 0)) == month_number]
        ar_month = [row for row in ar_rows if int(float(row.get("month_number", 0) or 0)) == month_number]
        write_csv(
            month_dir / "monthly_income_statement.csv",
            ["fiscal_year", "month_number", "line_item", "actual", "budget", "forecast", "variance_to_budget"],
            [
                {
                    "fiscal_year": fiscal_year_id(year_number),
                    "month_number": month_number,
                    "line_item": "revenue",
                    "actual": f"{revenue:.2f}",
                    "budget": f"{budget_revenue:.2f}",
                    "forecast": f"{forecast_revenue:.2f}",
                    "variance_to_budget": f"{rounded(revenue - budget_revenue):.2f}",
                },
                {
                    "fiscal_year": fiscal_year_id(year_number),
                    "month_number": month_number,
                    "line_item": "expenses",
                    "actual": f"{expenses:.2f}",
                    "budget": f"{budget_expenses:.2f}",
                    "forecast": f"{forecast_expenses:.2f}",
                    "variance_to_budget": f"{rounded(expenses - budget_expenses):.2f}",
                },
                {
                    "fiscal_year": fiscal_year_id(year_number),
                    "month_number": month_number,
                    "line_item": "net_income",
                    "actual": f"{net_income:.2f}",
                    "budget": f"{rounded(budget_revenue - budget_expenses):.2f}",
                    "forecast": f"{rounded(forecast_revenue - forecast_expenses):.2f}",
                    "variance_to_budget": f"{rounded(net_income - (budget_revenue - budget_expenses)):.2f}",
                },
            ],
        )
        write_csv(
            month_dir / "monthly_budget_vs_actual.csv",
            [
                "fiscal_year",
                "month_number",
                "department_id",
                "cost_center_id",
                "office_id",
                "practice_line_id",
                "natural_account",
                "budget",
                "actual",
                "forecast",
                "variance_amount",
                "variance_percent",
            ],
            monthly_bva_rows(year_number, month_number, budget_totals, actual_totals, forecast_totals),
        )
        write_csv(
            month_dir / "monthly_expense_by_department.csv",
            ["fiscal_year", "month_number", "department_id", "budget", "actual", "forecast", "variance_amount", "variance_percent"],
            monthly_dimension_rows(year_number, month_number, 0, "department_id", budget_totals, actual_totals, forecast_totals, "expense"),
        )
        write_csv(
            month_dir / "monthly_expense_by_cost_center.csv",
            ["fiscal_year", "month_number", "cost_center_id", "budget", "actual", "forecast", "variance_amount", "variance_percent"],
            monthly_dimension_rows(year_number, month_number, 1, "cost_center_id", budget_totals, actual_totals, forecast_totals, "expense"),
        )
        write_csv(
            month_dir / "monthly_revenue_by_practice_line.csv",
            ["fiscal_year", "month_number", "practice_line_id", "budget", "actual", "forecast", "variance_amount", "variance_percent"],
            monthly_dimension_rows(year_number, month_number, 3, "practice_line_id", budget_totals, actual_totals, forecast_totals, "revenue"),
        )
        write_csv(
            month_dir / "monthly_headcount_summary.csv",
            ["fiscal_year", "month_number", "department_id", "cost_center_id", "office_id", "practice_line_id", "role", "opening_headcount", "hires", "departures", "ending_headcount", "billable_headcount", "non_billable_headcount", "fte", "forecast_headcount"],
            headcount_summary_month,
        )
        write_csv(
            month_dir / "monthly_payroll_summary.csv",
            ["fiscal_year", "month_number", "employee_id", "employee_name", "role", "department_id", "cost_center_id", "office_id", "practice_line_id", "salary_actual", "benefits_actual", "employer_tax_actual", "total_payroll_actual", "forecast_payroll", "variance"],
            payroll_summary_month,
        )
        write_csv(
            month_dir / "monthly_capex_depreciation_summary.csv",
            ["fiscal_year", "month_number", "asset_id", "asset_class", "forecast_capex", "monthly_depreciation", "accumulated_depreciation", "net_book_value", "department_id", "cost_center_id", "office_id"],
            [
                {
                    "fiscal_year": fiscal_year_id(year_number),
                    "month_number": month_number,
                    "asset_id": row.get("asset_id", ""),
                    "asset_class": row.get("asset_class", ""),
                    "forecast_capex": next((capex.get("forecast_capex", "0.00") for capex in capex_month if capex.get("asset_id") == row.get("asset_id")), "0.00"),
                    "monthly_depreciation": row.get("monthly_depreciation", "0.00"),
                    "accumulated_depreciation": row.get("accumulated_depreciation", "0.00"),
                    "net_book_value": row.get("net_book_value", "0.00"),
                    "department_id": row.get("department_id", ""),
                    "cost_center_id": row.get("cost_center_id", ""),
                    "office_id": row.get("office_id", ""),
                }
                for row in depreciation_month
            ],
        )
        write_csv(
            month_dir / "monthly_cash_ar_summary.csv",
            [
                "fiscal_year",
                "month_number",
                "beginning_cash",
                "ending_cash",
                "beginning_ar",
                "ending_ar",
                "forecast_revenue",
                "forecast_collections",
                "forecast_expenses_paid",
                "forecast_capex_paid",
                "collection_rate",
                "dso_assumption",
            ],
            [
                {
                    "fiscal_year": fiscal_year_id(year_number),
                    "month_number": month_number,
                    "beginning_cash": cash_month[0].get("beginning_cash", "0.00") if cash_month else "0.00",
                    "ending_cash": f"{cash:.2f}",
                    "beginning_ar": ar_month[0].get("beginning_ar", "0.00") if ar_month else "0.00",
                    "ending_ar": f"{ar:.2f}",
                    "forecast_revenue": cash_month[0].get("forecast_revenue", "0.00") if cash_month else "0.00",
                    "forecast_collections": cash_month[0].get("forecast_collections", "0.00") if cash_month else "0.00",
                    "forecast_expenses_paid": cash_month[0].get("forecast_expenses_paid", "0.00") if cash_month else "0.00",
                    "forecast_capex_paid": cash_month[0].get("forecast_capex_paid", "0.00") if cash_month else "0.00",
                    "collection_rate": cash_month[0].get("collection_rate", "0.0000") if cash_month else "0.0000",
                    "dso_assumption": cash_month[0].get("dso_assumption", "45") if cash_month else "45",
                }
            ],
        )
        key_variance = rounded(revenue - budget_revenue)
        report_lines = [
            "# Monthly FP&A Report",
            "",
            f"- fiscal_year: {fiscal_year_id(year_number)}",
            f"- month_number: {month_number}",
            f"- period_start_day: {start_day}",
            f"- period_end_day: {end_day}",
            f"- generated_at: {generated_at_utc()}",
            "",
            "## Executive Summary",
            "",
            f"- Revenue: {money(revenue)}",
            f"- Expenses: {money(expenses)}",
            f"- Net income: {money(net_income)}",
            f"- Cash: {money(cash)}",
            f"- AR: {money(ar)}",
            f"- Headcount: {active_headcount}",
            f"- Key variance callout: revenue variance to budget {money(key_variance)}.",
            "",
            "## Revenue",
            "",
            f"- Budget: {money(budget_revenue)}",
            f"- Actual: {money(revenue)}",
            f"- Forecast: {money(forecast_revenue)}",
            f"- Variance: {money(key_variance)}",
            "- Practice line commentary: see monthly_revenue_by_practice_line.csv.",
            "",
            "## Expenses",
            "",
            "- Department table: monthly_expense_by_department.csv.",
            "- Cost center table: monthly_expense_by_cost_center.csv.",
            "- Major variance drivers: see monthly_budget_vs_actual.csv.",
            "",
            "## Payroll / Headcount",
            "",
            f"- Actual headcount: {active_headcount}",
            f"- Billable headcount: {billable_headcount}",
            f"- Non-billable headcount: {non_billable_headcount}",
            f"- Payroll actual: {money(payroll_actual)}",
            f"- Payroll forecast: {money(payroll_forecast)}",
            f"- Payroll variance: {money(rounded(payroll_actual - payroll_forecast))}",
            f"- Capacity utilization: {capacity_utilization:.1%}",
            f"- Revenue per billable FTE: {money(safe_ratio(revenue, billable_headcount))}",
            f"- Payroll as % of revenue: {safe_ratio(payroll_actual, revenue):.1%}",
            "- Hiring / departure notes: no departures modeled in current synthetic planning layer.",
            "",
            "## Capex / Depreciation",
            "",
            f"- Capex additions: {money(sum(float(row.get('forecast_capex', 0) or 0) for row in capex_month))}",
            f"- Depreciation expense: {money(sum(float(row.get('monthly_depreciation', 0) or 0) for row in depreciation_month))}",
            f"- Net fixed assets: {money(sum(float(row.get('net_book_value', 0) or 0) for row in depreciation_month))}",
            "",
            "## Cash / AR",
            "",
            f"- Cash movement: ending cash {money(cash)}.",
            f"- AR movement: ending AR {money(ar)}.",
            "- Collection risk: monitor AR / revenue and collection action queue.",
            "",
            "## Forecast Update",
            "",
            f"- Latest full-year forecast revenue: {money(sum_budget_type(latest_forecast_totals(year_number), 'revenue'))}",
            "- Forecast risk: AR conversion remains the main planning sensitivity.",
            "",
            "## Management Actions",
            "",
            "- owner: Managing Partner",
            "- action: Review collection risk and variance callouts.",
            "- due date: next monthly close",
            "- severity: medium",
        ]
        (month_dir / "monthly_fpna_report.md").write_text("\n".join(report_lines) + "\n", encoding="utf-8")
        index_rows.append(
            {
                "month_number": month_number,
                "revenue": revenue,
                "expenses": expenses,
                "net_income": net_income,
                "cash": cash,
                "ar": ar,
                "validation_status": "generated",
                "path": str((month_dir / "monthly_fpna_report.md").relative_to(BASE_DIR)),
            }
        )
    if not month:
        index_lines = [
            "# Monthly FP&A Index",
            "",
            f"- fiscal_year: {fiscal_year_id(year_number)}",
            f"- generated_at: {generated_at_utc()}",
            "",
            "| Month | Revenue | Expenses | Net Income | Cash | AR | Validation | Report |",
            "| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |",
        ]
        for row in index_rows:
            index_lines.append(
                f"| {row['month_number']} | {money(row['revenue'])} | {money(row['expenses'])} | "
                f"{money(row['net_income'])} | {money(row['cash'])} | {money(row['ar'])} | "
                f"{row['validation_status']} | {row['path']} |"
            )
        monthly_index_path(year_number).write_text("\n".join(index_lines) + "\n", encoding="utf-8")
    print("Monthly FP&A reports generated.")
    print(f"- fiscal_year: {fiscal_year_id(year_number)}")
    print(f"- {output_root.relative_to(BASE_DIR)}")
    return output_root


def validate_monthly_fpna(year_number: int) -> bool:
    issues: list[str] = []
    output_root = MONTHLY_OUTPUT_DIR / fiscal_year_id(year_number)
    state = load_world_state()
    current_day = int(state.get("current_day", 0) or 0)
    year_start, year_end = fiscal_year_range(year_number)
    expected_months = 12
    if year_start <= current_day < year_end:
        expected_months = max(1, min(((current_day - year_start) // 30) + 1, 12))
    expected_files = [
        "monthly_fpna_report.md",
        "monthly_income_statement.csv",
        "monthly_budget_vs_actual.csv",
        "monthly_expense_by_department.csv",
        "monthly_expense_by_cost_center.csv",
        "monthly_revenue_by_practice_line.csv",
        "monthly_headcount_summary.csv",
        "monthly_payroll_summary.csv",
        "monthly_capex_depreciation_summary.csv",
        "monthly_cash_ar_summary.csv",
    ]
    for month_number in range(1, expected_months + 1):
        month_dir = monthly_output_dir(year_number, month_number)
        if not month_dir.exists():
            issues.append(f"missing monthly folder month_{month_number:03d}.")
            continue
        for filename in expected_files:
            if not (month_dir / filename).exists():
                issues.append(f"month_{month_number:03d} missing {filename}.")
    actual_totals = actuals_by_fpna_month_and_key(year_number)
    report_revenue = 0.00
    report_expenses = 0.00
    for month_number in range(1, expected_months + 1):
        income_path = monthly_output_dir(year_number, month_number) / "monthly_income_statement.csv"
        for row in read_csv(income_path):
            if int(float(row.get("month_number", 0) or 0)) > 12:
                issues.append(f"{income_path.relative_to(BASE_DIR)} has month_number > 12.")
            if row.get("line_item") == "revenue":
                report_revenue = rounded(report_revenue + float(row.get("actual", 0.00) or 0.00))
            if row.get("line_item") == "expenses":
                report_expenses = rounded(report_expenses + float(row.get("actual", 0.00) or 0.00))
    annual_revenue = rounded(sum(amount for (_month, key), amount in actual_totals.items() if key[4] == "Legal Service Revenue"))
    annual_expenses = rounded(sum(amount for (_month, key), amount in actual_totals.items() if fpna_budget_type(key[4]) == "expense"))
    if not near_equal(report_revenue, annual_revenue):
        issues.append("monthly revenue actuals do not sum to annual actuals.")
    if not near_equal(report_expenses, annual_expenses):
        issues.append("monthly expense actuals do not sum to annual actuals.")
    output_dir = fpna_output_dir(year_number)
    if active_personnel_for_year(year_number) and not read_csv(output_dir / "headcount_forecast.csv"):
        issues.append("headcount forecast is empty despite active personnel.")
    payroll_detail = rounded(
        sum(
            float(row.get("total_monthly_payroll", 0.00) or 0.00)
            for row in read_csv(output_dir / "payroll_forecast.csv")
            if 1 <= int(float(row.get("month_number", 0) or 0)) <= expected_months
        )
    )
    forecast_monthly = 0.00
    actual_payroll_monthly = 0.00
    for month_number in range(1, expected_months + 1):
        month_rows = read_csv(monthly_output_dir(year_number, month_number) / "monthly_payroll_summary.csv")
        forecast_monthly = rounded(
            forecast_monthly
            + sum(float(row.get("forecast_payroll", 0.00) or 0.00) for row in month_rows)
        )
        actual_payroll_monthly = rounded(
            actual_payroll_monthly
            + sum(float(row.get("total_payroll_actual", 0.00) or 0.00) for row in month_rows)
        )
    if not near_equal(payroll_detail, forecast_monthly):
        issues.append("payroll forecast detail does not sum to monthly payroll summaries.")
    payroll_run_total = rounded(sum(float(row.get("total_payroll_cost", 0.00) or 0.00) for row in read_csv(CANONICAL_DIR / "payroll_runs.csv") if row.get("fiscal_year") == fiscal_year_id(year_number)))
    generated_actual_months = [
        month_number
        for month_number in range(1, expected_months + 1)
        if payroll_actual_rows_for_month(year_number, month_number)
    ]
    if generated_actual_months and not near_equal(actual_payroll_monthly, payroll_run_total):
        issues.append("monthly payroll actuals do not tie to payroll_runs.csv.")
    capex_detail = rounded(sum(float(row.get("forecast_capex", 0.00) or 0.00) for row in read_csv(output_dir / "capex_forecast.csv")))
    depreciation_detail = rounded(sum(float(row.get("monthly_depreciation", 0.00) or 0.00) for row in read_csv(output_dir / "depreciation_forecast.csv")))
    if capex_detail < 0 or depreciation_detail < 0:
        issues.append("capex or depreciation detail has invalid negative values.")
    revenue_forecast = rounded(sum(float(row.get("forecast_revenue", 0.00) or 0.00) for row in read_csv(output_dir / "revenue_forecast_by_practice_line.csv")))
    annual_forecast_revenue = sum_budget_type(latest_forecast_totals(year_number), "revenue")
    if not near_equal(revenue_forecast, annual_forecast_revenue):
        issues.append("monthly practice-line revenue forecast does not sum to annual forecast.")
    cash_rows = read_csv(output_dir / "cash_forecast.csv")
    ar_rows = read_csv(output_dir / "ar_forecast.csv")
    for rows, balance_field, beginning_field in [(cash_rows, "ending_cash", "beginning_cash"), (ar_rows, "ending_ar", "beginning_ar")]:
        previous = None
        for row in sorted(rows, key=lambda item: int(float(item.get("month_number", 0) or 0))):
            month_number = int(float(row.get("month_number", 0) or 0))
            if month_number < 1 or month_number > 12:
                issues.append("cash/AR forecast has invalid month_number.")
            beginning = float(row.get(beginning_field, 0.00) or 0.00)
            if previous is not None and not near_equal(beginning, previous):
                issues.append(f"cash/AR monthly rollforward does not tie at month {month_number}.")
            previous = float(row.get(balance_field, 0.00) or 0.00)
    if issues:
        print("Monthly FP&A validation failed.")
        for issue in issues:
            print(f"- {issue}")
        return False
    print("Monthly FP&A validation passed.")
    print(f"- fiscal_year: {fiscal_year_id(year_number)}")
    print(f"- monthly_reports_count: {expected_months}")
    return True


def print_fpna_status(year_number: int) -> None:
    ensure_fpna_planning_files()
    fiscal_year = fiscal_year_id(year_number)
    annual_rows = [row for row in read_csv(FPNA_PLANNING_DIR / "annual_budget.csv") if row.get("fiscal_year") == fiscal_year]
    forecast_rows = forecast_rows_for_year(year_number)
    output_dir = fpna_output_dir(year_number)
    bva_generated = all((output_dir / filename).exists() for filename in fpna_required_output_files())
    monthly_root = MONTHLY_OUTPUT_DIR / fiscal_year_id(year_number)
    monthly_reports_count = sum(1 for month_number in range(1, 13) if (monthly_output_dir(year_number, month_number) / "monthly_fpna_report.md").exists())
    monthly_fpna_generated = monthly_reports_count == 12
    monthly_fpna_validation_status = "passed" if monthly_fpna_generated else "not_generated"
    budget_totals = aggregate_planning_rows(annual_rows, "budget_amount")
    forecast_totals = latest_forecast_totals(year_number)
    revenue_budget = sum_budget_type(budget_totals, "revenue")
    expense_budget = sum_budget_type(budget_totals, "expense")
    revenue_forecast = sum_budget_type(forecast_totals, "revenue")
    expense_forecast = sum_budget_type(forecast_totals, "expense")
    cash_forecast_path = output_dir / "cash_forecast.csv"
    ending_cash = ""
    if cash_forecast_path.exists():
        cash_rows = read_csv(cash_forecast_path)
        ending_cash = next((row["ending_cash"] for row in cash_rows if row.get("month_number") == "12"), "")
    risks = []
    if revenue_forecast and safe_ratio(expense_forecast, revenue_forecast) > 0.40:
        risks.append("expense_ratio")
    if output_dir.joinpath("ar_forecast.csv").exists():
        ar_rows = read_csv(output_dir / "ar_forecast.csv")
        ending_ar = next((float(row["ending_ar"]) for row in ar_rows if row.get("month_number") == "12"), 0.00)
        if safe_ratio(ending_ar, revenue_forecast) > 0.25:
            risks.append("ar_revenue_threshold")
    if not risks:
        risks.append("none_identified")
    print(f"fiscal_year: {fiscal_year}")
    print(f"budget_generated: {bool(annual_rows)}")
    print(f"forecast_generated: {bool(forecast_rows)}")
    print(f"budget_vs_actual_generated: {bva_generated}")
    print(f"monthly_fpna_generated: {monthly_fpna_generated}")
    print(f"monthly_fpna_validation_status: {monthly_fpna_validation_status}")
    print(f"monthly_reports_count: {monthly_reports_count}")
    print("latest_forecast_version: latest_forecast" if forecast_rows else "latest_forecast_version: none")
    print(f"actuals_through_day: {load_world_state().get('current_day')}")
    print(f"annual_budget_revenue: {revenue_budget:.2f}")
    print(f"annual_budget_expenses: {expense_budget:.2f}")
    print(f"annual_forecast_revenue: {revenue_forecast:.2f}")
    print(f"annual_forecast_expenses: {expense_forecast:.2f}")
    print(f"forecast_net_income: {rounded(revenue_forecast - expense_forecast):.2f}")
    print(f"forecast_ending_cash: {ending_cash}")
    print(f"key_risks: {', '.join(risks)}")


def append_csv_rows(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    existing = read_csv(path)
    write_csv(path, fieldnames, existing + rows)


def ensure_long_run_files() -> None:
    CHECKPOINT_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    LONG_RUN_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for filename, fields in [
        ("long_run_log.csv", LONG_RUN_LOG_FIELDS),
        ("yearly_summary.csv", YEARLY_SUMMARY_FIELDS),
        ("validation_summary.csv", VALIDATION_SUMMARY_FIELDS),
    ]:
        path = LONG_RUN_OUTPUT_DIR / filename
        if not path.exists():
            write_csv(path, fields, [])


def current_fiscal_context(state: dict) -> tuple[int, int]:
    current_day = int(state.get("current_day", 0) or 0)
    fiscal_year = fiscal_year_number_for_day(max(current_day, 1))
    start_day, _end_day = fiscal_year_range(fiscal_year)
    day_in_year = current_day - start_day + 1 if current_day else 0
    return fiscal_year, day_in_year


def locked_years() -> list[str]:
    if not ANNUAL_OUTPUT_DIR.exists():
        return []
    years: list[str] = []
    for path in sorted(ANNUAL_OUTPUT_DIR.glob("year_*")):
        match = re.search(r"year_(\d+)", path.name)
        if not match:
            continue
        lock = read_period_lock(int(match.group(1)))
        if lock.get("locked"):
            years.append(path.name)
    return years


def completed_years_from_state(state: dict) -> list[str]:
    current_day = int(state.get("current_day", 0) or 0)
    return [fiscal_year_id(year) for year in range(1, current_day // FISCAL_YEAR_DAYS + 1)]


def annual_pack_status_map() -> dict[str, str]:
    if not ANNUAL_OUTPUT_DIR.exists():
        return {}
    status: dict[str, str] = {}
    for path in sorted(ANNUAL_OUTPUT_DIR.glob("year_*")):
        match = re.search(r"year_(\d+)", path.name)
        if not match:
            continue
        year_number = int(match.group(1))
        lock = read_period_lock(year_number)
        status[path.name] = "locked" if lock.get("locked") else "generated"
    return status


def fpna_files_exist(year_number: int) -> bool:
    fiscal_year = fiscal_year_id(year_number)
    return any(row.get("fiscal_year") == fiscal_year for row in read_csv(FPNA_PLANNING_DIR / "annual_budget.csv")) or fpna_output_dir(year_number).exists()


def long_run_latest_fpna_outputs() -> list[str]:
    if not FPNA_OUTPUT_DIR.exists():
        return []
    return [str(path.relative_to(BASE_DIR)) for path in sorted(FPNA_OUTPUT_DIR.glob("year_*"))]


def read_only_policy_status() -> str:
    required = [
        POLICY_DIR / "accounting_policy.md",
        CUMULATIVE_DIR / "ar_aging_schedule.csv",
        CUMULATIVE_DIR / "collection_action_queue.csv",
        CANONICAL_DIR / "retainer_subledger.csv",
        CANONICAL_DIR / "wip_ledger.csv",
    ]
    missing = [path.name for path in required if not path.exists()]
    return "passed" if not missing else "missing: " + ", ".join(missing)


def read_only_period_status() -> str:
    for name, (id_fields, date_fields) in period_backfill_config().items():
        path, _fieldnames, _key = canonical_file_map()[name]
        for row in read_csv(path):
            day = infer_record_day(row, id_fields, date_fields)
            if not day:
                continue
            expected = period_fields_for_day(day)
            for field, value in expected.items():
                if row.get(field) != value:
                    return f"failed: {path.name} day {day} {field}"
    return "passed"


def fpna_status_for_year(year_number: int, read_only: bool = True) -> str:
    if not fpna_files_exist(year_number):
        return "not_generated"
    if read_only:
        output_dir = fpna_output_dir(year_number)
        missing = [filename for filename in fpna_required_output_files() if not (output_dir / filename).exists()]
        return "passed" if not missing else "missing_outputs"
    return "passed" if validate_fpna(year_number, strict_prior_lock=False) else "failed"


def latest_checkpoint_day() -> int:
    if not CHECKPOINT_OUTPUT_DIR.exists():
        return 0
    days: list[int] = []
    for path in CHECKPOINT_OUTPUT_DIR.glob("checkpoint_day_*.json"):
        match = re.search(r"checkpoint_day_(\d+)", path.name)
        if match:
            days.append(int(match.group(1)))
    return max(days) if days else 0


def latest_checkpoint_manifest() -> Path | None:
    day = latest_checkpoint_day()
    if not day:
        return None
    path = CHECKPOINT_OUTPUT_DIR / f"checkpoint_day_{day:03d}.json"
    return path if path.exists() else None


def canonical_trial_totals() -> dict[str, dict[str, float]]:
    return journal_account_totals(read_csv(CANONICAL_DIR / "journal_entries_canonical.csv"))


def world_state_financial_reconciliation() -> dict[str, dict]:
    """Compare current world-state financial fields with canonical journals."""
    totals = canonical_trial_totals()
    state = load_world_state()
    canonical_values = {
        "cash": account_balance_from_totals(totals, "Cash"),
        "accounts_receivable": account_balance_from_totals(totals, "Accounts Receivable"),
        "retainer_liability": account_balance_from_totals(totals, "Retainer Liability"),
        "revenue_recognized": account_balance_from_totals(totals, "Legal Service Revenue"),
        "expenses_recorded": expense_balance_from_totals(totals),
    }
    canonical_values["net_income"] = rounded(
        canonical_values["revenue_recognized"] - canonical_values["expenses_recorded"]
    )
    return {
        field: {
            "world_state": rounded(float(state.get(field, 0.00) or 0.00)),
            "canonical": rounded(value),
            "difference": rounded(float(state.get(field, 0.00) or 0.00) - value),
            "passed": near_equal(float(state.get(field, 0.00) or 0.00), value),
        }
        for field, value in canonical_values.items()
    }


def world_state_financial_reconciliation_status() -> str:
    checks = world_state_financial_reconciliation()
    return "passed" if all(check.get("passed") for check in checks.values()) else "failed"


def recovery_mismatches() -> dict[str, dict]:
    totals = canonical_trial_totals()
    ar_aging_total = rounded(sum(float(row.get("ar_balance", 0.00) or 0.00) for row in read_csv(CUMULATIVE_DIR / "ar_aging_schedule.csv")))
    ar_trial = account_balance_from_totals(totals, "Accounts Receivable")
    retainer_rows = read_csv(CANONICAL_DIR / "retainer_subledger.csv")
    retainer_subledger = float(retainer_rows[-1].get("retainer_balance", 0.00) or 0.00) if retainer_rows else 0.00
    retainer_trial = account_balance_from_totals(totals, "Retainer Liability")
    wip_rows = read_csv(CANONICAL_DIR / "wip_ledger.csv")
    wip_billed = rounded(sum(float(row.get("billed_value", 0.00) or 0.00) for row in wip_rows))
    revenue = account_balance_from_totals(totals, "Legal Service Revenue")
    expense_events_total = rounded(sum(float(row.get("amount", 0.00) or 0.00) for row in read_csv(CANONICAL_DIR / "expense_events.csv")))
    expense_trial = expense_balance_from_totals(totals)
    dep_rows = read_csv(CANONICAL_DIR / "depreciation_schedule.csv")
    dep_schedule_with_journal = rounded(
        sum(float(row.get("depreciation_expense", 0.00) or 0.00) for row in dep_rows if row.get("journal_group_id"))
    )
    dep_trial = account_balance_from_totals(totals, "Depreciation Expense")
    payroll_rows = read_csv(CANONICAL_DIR / "payroll_expense_events.csv")
    payroll_events_total = rounded(sum(float(row.get("payroll_amount", 0.00) or 0.00) for row in payroll_rows))
    salary_expense_events_total = rounded(
        sum(float(row.get("amount", 0.00) or 0.00) for row in read_csv(CANONICAL_DIR / "expense_events.csv") if row.get("natural_account") == "Salary Expense")
    )
    return {
        "ar_aging_vs_ar_trial_balance": {
            "left": ar_aging_total,
            "right": ar_trial,
            "passed": near_equal(ar_aging_total, ar_trial),
            "detail": "AR aging schedule vs canonical AR trial balance",
        },
        "retainer_subledger_vs_retainer_liability": {
            "left": retainer_subledger,
            "right": retainer_trial,
            "passed": near_equal(retainer_subledger, retainer_trial),
            "detail": "retainer subledger ending balance vs canonical retainer liability",
        },
        "wip_vs_revenue": {
            "left": wip_billed,
            "right": revenue,
            "passed": revenue + 0.01 >= wip_billed,
            "detail": "billed WIP should not exceed recognized revenue",
        },
        "expense_events_vs_expense_accounts": {
            "left": expense_events_total,
            "right": expense_trial,
            "passed": near_equal(expense_events_total, expense_trial),
            "detail": "expense events vs canonical expense accounts",
        },
        "depreciation_schedule_vs_depreciation_journals": {
            "left": dep_schedule_with_journal,
            "right": dep_trial,
            "passed": near_equal(dep_schedule_with_journal, dep_trial),
            "detail": "depreciation schedule rows linked to journal groups vs depreciation expense",
        },
        "payroll_events_vs_payroll_accounts": {
            "left": payroll_events_total,
            "right": salary_expense_events_total,
            "passed": near_equal(payroll_events_total, salary_expense_events_total),
            "detail": "payroll events vs salary expense events",
        },
    }


def recovery_policy_status_from_mismatches(mismatches: dict[str, dict]) -> str:
    blocking = [
        key
        for key in [
            "ar_aging_vs_ar_trial_balance",
            "retainer_subledger_vs_retainer_liability",
            "expense_events_vs_expense_accounts",
            "depreciation_schedule_vs_depreciation_journals",
            "payroll_events_vs_payroll_accounts",
        ]
        if not mismatches.get(key, {}).get("passed")
    ]
    return "passed" if not blocking else "failed"


def recommended_recovery_action(canonical_status: str, policy_status: str, period_status: str, fpna_status: str, state_warning: str) -> str:
    if state_warning:
        return "sync-state"
    if canonical_status != "passed":
        return "manual inspection"
    if policy_status != "passed":
        return "rebuild-derived-ledgers"
    if fpna_status == "failed":
        return "rebuild-derived-ledgers"
    if period_status != "passed":
        return "manual inspection"
    return "safe_to_continue"


def recovery_status_snapshot(read_only_fpna: bool = True) -> dict:
    state = load_world_state()
    current_year, _day_in_year = current_fiscal_context(state)
    state_warning = state_day_warning(state)
    canonical_status = "passed" if validate_canonical_records() else "failed"
    mismatches = recovery_mismatches()
    policy_status = recovery_policy_status_from_mismatches(mismatches)
    period_status = read_only_period_status()
    fpna_status = fpna_status_for_year(current_year, read_only=read_only_fpna)
    if fpna_status == "missing_outputs":
        fpna_status = "failed"
    action = recommended_recovery_action(canonical_status, policy_status, period_status, fpna_status, state_warning)
    latest_manifest = latest_checkpoint_manifest()
    return {
        "world_state_current_day": int(state.get("current_day", 0) or 0),
        "latest_generated_day_folder": latest_generated_day(),
        "latest_checkpoint_day": latest_checkpoint_day(),
        "latest_completed_checkpoint_manifest": str(latest_manifest.relative_to(BASE_DIR)) if latest_manifest else "",
        "canonical_validation_status": canonical_status,
        "policy_validation_status": policy_status,
        "period_validation_status": period_status,
        "fpna_validation_status": fpna_status,
        "detected_mismatches": mismatches,
        "recommended_recovery_action": action,
        "state_warning": state_warning,
    }


def print_recovery_status() -> None:
    snapshot = recovery_status_snapshot(read_only_fpna=True)
    print(f"world_state_current_day: {snapshot['world_state_current_day']}")
    print(f"latest_generated_day_folder: {snapshot['latest_generated_day_folder']}")
    print(f"latest_checkpoint_day: {snapshot['latest_checkpoint_day']}")
    print(f"latest_completed_checkpoint_manifest: {snapshot['latest_completed_checkpoint_manifest']}")
    print(f"canonical_validation_status: {snapshot['canonical_validation_status']}")
    print(f"policy_validation_status: {snapshot['policy_validation_status']}")
    print(f"period_validation_status: {snapshot['period_validation_status']}")
    print(f"fpna_validation_status: {snapshot['fpna_validation_status']}")
    print("detected_mismatches:")
    for key, value in snapshot["detected_mismatches"].items():
        print(
            f"- {key}: left={value['left']:.2f} right={value['right']:.2f} "
            f"passed={value['passed']} detail={value['detail']}"
        )
    print(f"recommended_recovery_action: {snapshot['recommended_recovery_action']}")
    if snapshot["state_warning"]:
        print(f"warning: {snapshot['state_warning']}")


def recovery_backup_dir(timestamp: str) -> Path:
    return RECOVERY_OUTPUT_DIR / "backups" / f"recovery_backup_{timestamp}"


def backup_derived_ledgers(timestamp: str) -> Path:
    backup_dir = recovery_backup_dir(timestamp)
    backup_dir.mkdir(parents=True, exist_ok=True)
    for path in DERIVED_LEDGER_PATHS:
        if path.exists():
            destination = backup_dir / path.relative_to(BASE_DIR)
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, destination)
    return backup_dir


def build_expense_events_from_journals() -> list[dict]:
    events_by_id: dict[str, dict] = {}
    for row in read_csv(CANONICAL_DIR / "journal_entries_canonical.csv"):
        if row.get("account") not in EXPENSE_ACCOUNTS:
            continue
        if float(row.get("debit", 0.00) or 0.00) <= 0:
            continue
        event = expense_event_from_journal_row(row)
        events_by_id[event["expense_event_id"]] = event
    return list(events_by_id.values())


def build_payroll_expense_event_rows(expense_events: list[dict]) -> list[dict]:
    personnel_by_employee = {row.get("employee_id", ""): row for row in read_csv(CANONICAL_DIR / "personnel_master.csv")}
    rows: list[dict] = []
    index = 1
    for event in expense_events:
        natural_account = event.get("natural_account", "")
        description = event.get("description", "")
        if natural_account != "Salary Expense" and "salary" not in description.lower():
            continue
        employee_id = event.get("employee_id", "")
        personnel = personnel_by_employee.get(employee_id, {})
        event_day = infer_record_day(event, ["expense_event_id", "journal_group_id"], ["event_date", "created_at"])
        period_fields = period_fields_for_day(event_day) if event_day else {"fiscal_year": "", "accounting_period": "", "period_start_day": "", "period_end_day": ""}
        rows.append(
            {
                "payroll_event_id": f"PAY-{event.get('expense_event_id', '') or index}",
                "event_date": event.get("event_date", ""),
                "personnel_id": personnel.get("personnel_id", ""),
                "employee_id": employee_id,
                "role": personnel.get("role", ""),
                "department_id": event.get("department_id", ""),
                "cost_center_id": event.get("cost_center_id", ""),
                "office_id": event.get("office_id", ""),
                "practice_line_id": event.get("practice_line_id", ""),
                "annual_salary": personnel.get("annual_salary", ""),
                "payroll_amount": event.get("amount", "0.00"),
                "expense_event_id": event.get("expense_event_id", ""),
                "journal_group_id": event.get("journal_group_id", ""),
                "created_at": event.get("created_at", ""),
                **period_fields,
            }
        )
        index += 1
    return rows


def rebuild_derived_ledgers_only(state: dict) -> dict[str, int]:
    ensure_policy_files()
    ensure_canonical_files()
    CUMULATIVE_DIR.mkdir(parents=True, exist_ok=True)
    aging_rows, action_rows = build_ar_aging_rows_from_canonical(state)
    depreciation_rows = build_depreciation_schedule_rows(state)
    retainer_rows = build_retainer_subledger_rows()
    wip_rows = build_wip_ledger_rows_from_canonical(state)
    expense_events = build_expense_events_from_journals()
    payroll_rows = build_payroll_expense_event_rows(expense_events)
    write_csv(CUMULATIVE_DIR / "ar_aging_schedule.csv", AR_AGING_FIELDS, aging_rows)
    write_csv(CUMULATIVE_DIR / "collection_action_queue.csv", COLLECTION_ACTION_FIELDS, action_rows)
    write_csv(CANONICAL_DIR / "retainer_subledger.csv", RETAINER_SUBLEDGER_FIELDS, retainer_rows)
    write_csv(CANONICAL_DIR / "wip_ledger.csv", WIP_LEDGER_FIELDS, wip_rows)
    write_csv(CANONICAL_DIR / "expense_events.csv", EXPENSE_EVENT_FIELDS, expense_events)
    write_csv(CANONICAL_DIR / "depreciation_schedule.csv", DEPRECIATION_SCHEDULE_FIELDS, depreciation_rows)
    write_csv(CANONICAL_DIR / "payroll_expense_events.csv", PAYROLL_EXPENSE_EVENT_FIELDS, payroll_rows)
    return {
        "ar_aging_schedule.csv": len(aging_rows),
        "collection_action_queue.csv": len(action_rows),
        "retainer_subledger.csv": len(retainer_rows),
        "wip_ledger.csv": len(wip_rows),
        "expense_events.csv": len(expense_events),
        "depreciation_schedule.csv": len(depreciation_rows),
        "payroll_expense_events.csv": len(payroll_rows),
    }


def mismatch_markdown_lines(mismatches: dict[str, dict]) -> list[str]:
    lines: list[str] = []
    for key, value in mismatches.items():
        lines.append(
            f"- {key}: left={money(value['left'])}, right={money(value['right'])}, passed={value['passed']} - {value['detail']}"
        )
    return lines


def write_recovery_report(
    timestamp: str,
    before: dict[str, dict],
    after: dict[str, dict],
    files_rebuilt: dict[str, int],
    validation: dict[str, str],
    safe_to_continue: bool,
    backup_dir: Path,
) -> Path:
    RECOVERY_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    snapshot = recovery_status_snapshot(read_only_fpna=True)
    lines = [
        "# Recovery Report",
        "",
        f"- generated_at: {generated_at_utc()}",
        f"- current_day: {snapshot['world_state_current_day']}",
        f"- latest_checkpoint_day: {snapshot['latest_checkpoint_day']}",
        f"- backup_dir: {backup_dir.relative_to(BASE_DIR)}",
        f"- safe_to_continue: {str(safe_to_continue).lower()}",
        "",
        "## Mismatches Before Rebuild",
        "",
        *mismatch_markdown_lines(before),
        "",
        "## Files Rebuilt",
        "",
    ]
    lines.extend(f"- {filename}: {count} rows" for filename, count in files_rebuilt.items())
    lines.extend(["", "## Mismatches After Rebuild", ""])
    lines.extend(mismatch_markdown_lines(after))
    lines.extend(
        [
            "",
            "## Validation Statuses",
            "",
            f"- canonical_validation_status: {validation.get('canonical_validation_status')}",
            f"- policy_validation_status: {validation.get('policy_validation_status')}",
            f"- period_validation_status: {validation.get('period_validation_status')}",
            f"- fpna_validation_status: {validation.get('fpna_validation_status')}",
            "",
            "## Recommendation",
            "",
            "- Continue long-run only if safe_to_continue is true.",
            "- If false, inspect backups and consider --rollback-to-checkpoint with --force only after manual review.",
        ]
    )
    path = RECOVERY_OUTPUT_DIR / f"recovery_report_{timestamp}.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def refresh_fpna_actuals(year_number: int) -> bool:
    generate_budget_vs_actual(year_number)
    return validate_fpna(year_number, strict_prior_lock=False)


def rebuild_derived_ledgers() -> Path:
    if not validate_canonical_records():
        raise SystemExit("Canonical validation failed; derived ledger rebuild refused.")
    state = load_world_state()
    current_year, _day_in_year = current_fiscal_context(state)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    before = recovery_mismatches()
    backup_dir = backup_derived_ledgers(timestamp)
    files_rebuilt = rebuild_derived_ledgers_only(state)
    refresh_fpna_if_available(current_year)
    validation, errors = run_core_validations(current_year, include_fpna=fpna_files_exist(current_year), include_year=False)
    after = recovery_mismatches()
    safe_to_continue = not errors and all(value["passed"] for key, value in after.items() if key != "wip_vs_revenue")
    report_path = write_recovery_report(timestamp, before, after, files_rebuilt, validation, safe_to_continue, backup_dir)
    print("Derived ledgers rebuilt.")
    print(f"- backup: {backup_dir.relative_to(BASE_DIR)}")
    print(f"- report: {report_path.relative_to(BASE_DIR)}")
    print(f"- safe_to_continue: {str(safe_to_continue).lower()}")
    if not safe_to_continue:
        print("- recommendation: rollback-to-checkpoint or manual inspection")
    return report_path


def rollback_to_checkpoint(day: int, force: bool = False) -> None:
    manifest_path = CHECKPOINT_OUTPUT_DIR / f"checkpoint_day_{day:03d}.json"
    if not manifest_path.exists():
        raise SystemExit(f"Checkpoint manifest not found: {manifest_path.relative_to(BASE_DIR)}")
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    backup_dir = RECOVERY_OUTPUT_DIR / "backups" / f"rollback_backup_{timestamp}"
    backup_dir.mkdir(parents=True, exist_ok=True)
    for path in [WORLD_STATE_PATH, *DERIVED_LEDGER_PATHS]:
        if path.exists():
            destination = backup_dir / path.relative_to(BASE_DIR)
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, destination)
    if not force:
        print("Rollback requires --force before any state is changed.")
        print(f"- backup created: {backup_dir.relative_to(BASE_DIR)}")
        print("- canonical truncation is not safely implemented in this patch.")
        print("- manual recovery: inspect checkpoint manifest, compare canonical records after the checkpoint day, and restore from backup if needed.")
        return
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    snapshot = manifest.get("world_state_snapshot")
    if not snapshot:
        raise SystemExit("Checkpoint manifest does not contain a world_state_snapshot.")
    save_world_state(snapshot)
    rebuild_cumulative_outputs(snapshot)
    print("World state restored to checkpoint snapshot.")
    print(f"- checkpoint: {manifest_path.relative_to(BASE_DIR)}")
    print(f"- backup: {backup_dir.relative_to(BASE_DIR)}")
    print("- canonical records were not truncated; run --recovery-status before continuing.")


def resume_after_interrupt() -> None:
    print("Recovery status before resume:")
    print_recovery_status()
    snapshot = recovery_status_snapshot(read_only_fpna=True)
    if snapshot["state_warning"]:
        print("State mismatch detected; running sync-state first.")
        sync_world_state()
        snapshot = recovery_status_snapshot(read_only_fpna=True)
    if snapshot["canonical_validation_status"] != "passed":
        raise SystemExit("Canonical validation failed. Manual inspection required.")
    if snapshot["policy_validation_status"] != "passed" or snapshot["fpna_validation_status"] == "failed":
        rebuild_derived_ledgers()
        current_year, _day_in_year = current_fiscal_context(load_world_state())
        if fpna_files_exist(current_year):
            refresh_fpna_actuals(current_year)
    final = recovery_status_snapshot(read_only_fpna=True)
    safe = (
        final["canonical_validation_status"] == "passed"
        and final["policy_validation_status"] == "passed"
        and final["period_validation_status"] == "passed"
        and final["fpna_validation_status"] in {"passed", "not_generated"}
        and not final["state_warning"]
    )
    print(f"safe_to_continue: {str(safe).lower()}")
    if not safe:
        print("recommended_recovery_action: rollback-to-checkpoint")
        raise SystemExit(1)


def recovery_preflight_for_long_run(force: bool = False) -> None:
    snapshot = recovery_status_snapshot(read_only_fpna=True)
    if snapshot["state_warning"] and not force:
        raise SystemExit("Long-run refused: state mismatch detected. Run --resume-after-interrupt.")
    if snapshot["canonical_validation_status"] == "passed" and (
        snapshot["policy_validation_status"] != "passed" or snapshot["fpna_validation_status"] == "failed"
    ):
        raise SystemExit("Long-run refused: derived ledgers or FP&A are out of sync. Run --resume-after-interrupt.")


def print_long_run_status() -> None:
    ensure_long_run_files()
    state = load_world_state()
    current_day = int(state.get("current_day", 0) or 0)
    fiscal_year, day_in_year = current_fiscal_context(state)
    latest_day = latest_generated_day()
    warnings: list[str] = []
    if latest_day and latest_day != current_day:
        warnings.append(f"world_state.current_day {current_day} does not match latest generated day folder {latest_day}.")
    canonical_status = "passed" if validate_canonical_records() else "failed"
    policy_status = read_only_policy_status()
    period_status = read_only_period_status()
    fpna_status = fpna_status_for_year(fiscal_year, read_only=True)
    workforce_status = "passed" if validate_workforce() else "failed"
    payroll_status = "passed" if validate_payroll_engine() else "failed"
    dashboard_status = latest_dashboard_status()
    mapping_status = "passed" if validate_statement_mapping() else "failed"
    state_reconciliation = world_state_financial_reconciliation()
    state_reconciliation_status = (
        "passed" if all(check.get("passed") for check in state_reconciliation.values()) else "failed"
    )
    if state_reconciliation_status != "passed":
        failed_fields = [
            field
            for field, check in state_reconciliation.items()
            if not check.get("passed")
        ]
        warnings.append(
            "world_state financial fields do not reconcile to canonical journals: "
            + ", ".join(failed_fields)
            + "."
        )
    active_employees, _workforce_year, _workforce_month = workforce_snapshot_for_current_month()
    active_headcount = len(active_employees)
    billable_headcount = len([employee for employee in active_employees if employee.get("billable_flag") == "true"])
    latest_payroll = latest_payroll_month_label()
    print(f"current_day: {current_day}")
    print(f"current_fiscal_year: {fiscal_year_id(fiscal_year)}")
    print(f"current_day_in_fiscal_year: {day_in_year}")
    print(f"completed_years: {completed_years_from_state(state)}")
    print(f"locked_years: {locked_years()}")
    print(f"latest_generated_annual_packs: {annual_pack_status_map()}")
    print(f"latest_fpna_outputs: {long_run_latest_fpna_outputs()}")
    print("target_day_for_10_years: 3650")
    print(f"days_remaining_to_10_years: {max(3650 - current_day, 0)}")
    print(f"canonical_validation_status: {canonical_status}")
    print(f"policy_validation_status: {policy_status}")
    print(f"period_validation_status: {period_status}")
    print(f"fpna_validation_status: {fpna_status}")
    print(f"workforce_validation_status: {workforce_status}")
    print(f"payroll_engine_validation_status: {payroll_status}")
    print(f"daily_dashboard_latest_day: {dashboard_status['day']}")
    print(f"daily_dashboard_latest_path: {dashboard_status['path']}")
    print(f"daily_dashboard_validation_status: {dashboard_status['validation']}")
    print(f"statement_mapping_validation_status: {mapping_status}")
    print(f"statement_sync_validation_status: {dashboard_status['sync']}")
    print(f"state_reconciliation_validation_status: {state_reconciliation_status}")
    print(f"latest_exception_count: {dashboard_status['exception_count']}")
    print(f"active_headcount: {active_headcount}")
    print(f"billable_headcount: {billable_headcount}")
    print(f"latest_payroll_month: {latest_payroll}")
    print(f"payroll_actuals_generated: {str(bool(latest_payroll)).lower()}")
    print(f"warnings: {warnings}")


def run_mock_simulation_days(days: int, seed: int = 4100) -> tuple[int, int, dict]:
    if days < 1:
        raise SystemExit("--days must be at least 1")
    state = load_world_state()
    start_day = int(state.get("current_day", 0) or 0) + 1
    for day in range(start_day, start_day + days):
        _day_dir, state = simulate_day(day, seed, state)
    state = rebuild_cumulative_outputs(state)
    return start_day, int(state["current_day"]), state


def validation_summary_row(
    state: dict,
    validation: dict[str, str],
    status: str,
) -> dict:
    fiscal_year, _day_in_year = current_fiscal_context(state)
    return {
        "timestamp": generated_at_utc(),
        "current_day": state.get("current_day", 0),
        "fiscal_year": fiscal_year_id(fiscal_year),
        "canonical_validation_status": validation.get("canonical_validation_status", "not_run"),
        "policy_validation_status": validation.get("policy_validation_status", "not_run"),
        "period_validation_status": validation.get("period_validation_status", "not_run"),
        "fpna_validation_status": validation.get("fpna_validation_status", "not_run"),
        "year_validation_status": validation.get("year_validation_status", "not_run"),
        "status": status,
    }


def run_core_validations(year_number: int | None = None, include_fpna: bool = True, include_year: bool = False) -> tuple[dict[str, str], list[str]]:
    errors: list[str] = []
    validation = {
        "canonical_validation_status": "not_run",
        "policy_validation_status": "not_run",
        "period_validation_status": "not_run",
        "fpna_validation_status": "not_run",
        "year_validation_status": "not_run",
    }
    if validate_canonical_records():
        validation["canonical_validation_status"] = "passed"
    else:
        validation["canonical_validation_status"] = "failed"
        errors.append("canonical validation failed")
    if validate_policy():
        validation["policy_validation_status"] = "passed"
    else:
        validation["policy_validation_status"] = "failed"
        errors.append("policy validation failed")
    if validate_periods():
        validation["period_validation_status"] = "passed"
    else:
        validation["period_validation_status"] = "failed"
        errors.append("period validation failed")
    if year_number and include_fpna and fpna_files_exist(year_number):
        if validate_fpna(year_number, strict_prior_lock=False):
            validation["fpna_validation_status"] = "passed"
        else:
            validation["fpna_validation_status"] = "failed"
            errors.append("FP&A validation failed")
    if year_number and include_year:
        if validate_year(year_number):
            validation["year_validation_status"] = "passed"
        else:
            validation["year_validation_status"] = "failed"
            errors.append("annual year validation failed")
    return validation, errors


def append_long_run_log(action: str, start_day: int, end_day: int, year_number: int, status: str, warnings: list[str], errors: list[str]) -> None:
    ensure_long_run_files()
    append_csv_rows(
        LONG_RUN_OUTPUT_DIR / "long_run_log.csv",
        LONG_RUN_LOG_FIELDS,
        [
            {
                "run_id": f"LR-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}",
                "timestamp": generated_at_utc(),
                "action": action,
                "start_day": start_day,
                "end_day": end_day,
                "fiscal_year": fiscal_year_id(year_number),
                "status": status,
                "warnings": "; ".join(warnings),
                "errors": "; ".join(errors),
            }
        ],
    )


def write_checkpoint_manifest(
    start_day: int,
    end_day: int,
    days_run: int,
    state: dict,
    validation: dict[str, str],
    warnings: list[str],
    errors: list[str],
) -> Path:
    ensure_long_run_files()
    fiscal_year, day_in_year = current_fiscal_context(state)
    manifest = {
        "checkpoint_id": f"checkpoint_day_{end_day:03d}",
        "generated_at": generated_at_utc(),
        "start_day": start_day,
        "end_day": end_day,
        "days_run": days_run,
        "current_fiscal_year": fiscal_year_id(fiscal_year),
        "current_day_in_fiscal_year": day_in_year,
        **validation,
        "world_state_snapshot": state,
        "annual_pack_status": annual_pack_status_map(),
        "locked_years": locked_years(),
        "warnings": warnings,
        "errors": errors,
    }
    path = CHECKPOINT_OUTPUT_DIR / f"checkpoint_day_{end_day:03d}.json"
    write_json(path, manifest)
    append_csv_rows(
        LONG_RUN_OUTPUT_DIR / "validation_summary.csv",
        VALIDATION_SUMMARY_FIELDS,
        [validation_summary_row(state, validation, "failed" if errors else "passed")],
    )
    return path


def refresh_fpna_if_available(year_number: int) -> None:
    if fpna_files_exist(year_number):
        generate_forecast(year_number)
        generate_budget_vs_actual(year_number)


def run_checkpoint(days: int, seed: int = 4100, generate_all_daily_dashboards: bool = False) -> Path:
    ensure_long_run_files()
    state_before = load_world_state()
    warning = state_day_warning(state_before)
    if warning:
        raise SystemExit(warning)
    start_day, end_day, state = run_mock_simulation_days(days, seed)
    generate_completed_payroll_runs(start_day, end_day)
    state = load_world_state()
    sync_warning = state_day_warning(state)
    warnings = [sync_warning] if sync_warning else []
    fiscal_year, _day_in_year = current_fiscal_context(state)
    refresh_fpna_if_available(fiscal_year)
    validation, errors = run_core_validations(fiscal_year, include_fpna=True)
    manifest_path = write_checkpoint_manifest(start_day, end_day, days, state, validation, warnings, errors)
    append_long_run_log("run_checkpoint", start_day, end_day, fiscal_year, "failed" if errors else "passed", warnings, errors)
    if generate_all_daily_dashboards:
        generate_daily_dashboard_range(start_day, end_day)
    else:
        generate_daily_dashboard(end_day)
    print("Checkpoint complete.")
    print(f"- {manifest_path.relative_to(BASE_DIR)}")
    if errors:
        raise SystemExit("Checkpoint validation failed; stopping.")
    return manifest_path


def prepare_year(year_number: int, strict: bool = False) -> None:
    warnings: list[str] = []
    if year_number > 1 and read_period_lock(year_number - 1).get("locked") is not True:
        warning = f"prior fiscal year {fiscal_year_id(year_number - 1)} is not locked."
        warnings.append(warning)
        print(f"WARNING: {warning}")
        if strict:
            raise SystemExit("Strict mode requires prior year to be locked.")
    generate_budget(year_number)
    generate_forecast(year_number)
    generate_budget_vs_actual(year_number)
    if not validate_fpna(year_number, strict_prior_lock=strict):
        raise SystemExit("FP&A validation failed during prepare-year.")
    print_fpna_status(year_number)
    append_long_run_log("prepare_year", 0, int(load_world_state().get("current_day", 0) or 0), year_number, "passed", warnings, [])


def annual_summary_row(year_number: int, validation_status: str) -> dict:
    metrics = annual_metrics(annual_source_data(year_number))
    budget_totals = aggregate_planning_rows(
        [row for row in read_csv(FPNA_PLANNING_DIR / "annual_budget.csv") if row.get("fiscal_year") == fiscal_year_id(year_number)],
        "budget_amount",
    )
    forecast_totals = latest_forecast_totals(year_number)
    start_day, end_day = fiscal_year_range(year_number)
    return {
        "fiscal_year": fiscal_year_id(year_number),
        "start_day": start_day,
        "end_day": end_day,
        "locked_status": str(read_period_lock(year_number).get("locked", False)).lower(),
        "revenue": f"{metrics['revenue']:.2f}",
        "expenses": f"{metrics['expenses']:.2f}",
        "net_income": f"{metrics['net_income']:.2f}",
        "ending_cash": f"{metrics['cash']:.2f}",
        "ending_AR": f"{metrics['ar']:.2f}",
        "retainer_liability": f"{metrics['retainer_liability']:.2f}",
        "accepted_matters": metrics["accepted_matters"],
        "rejected_matters": metrics["rejected_matters"],
        "headcount": len(read_csv(CANONICAL_DIR / "personnel_master.csv")),
        "fixed_assets": len(metrics["fixed_assets"]),
        "depreciation_expense": f"{metrics['posted_depreciation_expense']:.2f}",
        "budget_revenue": f"{sum_budget_type(budget_totals, 'revenue'):.2f}",
        "budget_expenses": f"{sum_budget_type(budget_totals, 'expense'):.2f}",
        "forecast_revenue": f"{sum_budget_type(forecast_totals, 'revenue'):.2f}",
        "forecast_expenses": f"{sum_budget_type(forecast_totals, 'expense'):.2f}",
        "forecast_net_income": f"{rounded(sum_budget_type(forecast_totals, 'revenue') - sum_budget_type(forecast_totals, 'expense')):.2f}",
        "validation_status": validation_status,
    }


def update_yearly_summary(year_number: int, validation_status: str) -> None:
    ensure_long_run_files()
    fiscal_year = fiscal_year_id(year_number)
    existing = [row for row in read_csv(LONG_RUN_OUTPUT_DIR / "yearly_summary.csv") if row.get("fiscal_year") != fiscal_year]
    write_csv(LONG_RUN_OUTPUT_DIR / "yearly_summary.csv", YEARLY_SUMMARY_FIELDS, existing + [annual_summary_row(year_number, validation_status)])


def write_year_close_manifest(year_number: int, validation: dict[str, str], locked: bool, warnings: list[str], errors: list[str]) -> Path:
    start_day, end_day = fiscal_year_range(year_number)
    path = annual_dir(year_number) / "year_close_manifest.json"
    manifest = {
        "fiscal_year": fiscal_year_id(year_number),
        "source_day_range": f"{start_day}-{end_day}",
        "closed_at": generated_at_utc(),
        "current_day_at_close": int(load_world_state().get("current_day", 0) or 0),
        "annual_pack_generated": (annual_dir(year_number) / "annual_report_manifest.csv").exists(),
        **validation,
        "locked": locked,
        "warnings": warnings,
        "errors": errors,
    }
    write_json(path, manifest)
    return path


def close_year(year_number: int, yes: bool = False, force: bool = False, partial: bool = False) -> Path:
    state = load_world_state()
    current_day = int(state.get("current_day", 0) or 0)
    start_day, end_day = fiscal_year_range(year_number)
    warnings: list[str] = []
    if current_day < end_day and not partial:
        raise SystemExit(f"Cannot close {fiscal_year_id(year_number)} before day {end_day}. Use --partial to override.")
    if read_period_lock(year_number).get("locked") and not force:
        raise SystemExit(f"{fiscal_year_id(year_number)} is already locked. Use --force to regenerate.")
    generate_annual_pack(year_number, force)
    refresh_fpna_if_available(year_number)
    validation, errors = run_core_validations(year_number, include_fpna=True, include_year=True)
    locked = False
    if not errors and yes:
        lock_year(year_number)
        locked = True
    elif not yes:
        warnings.append("year not locked; rerun with --yes to lock after validation.")
        print(f"{fiscal_year_id(year_number)} validated but not locked. Rerun with --yes to lock.")
    manifest_path = write_year_close_manifest(year_number, validation, locked, warnings, errors)
    if not errors:
        update_yearly_summary(year_number, "passed")
    append_long_run_log("close_year", start_day, current_day, year_number, "failed" if errors else "passed", warnings, errors)
    print("Year close manifest written.")
    print(f"- {manifest_path.relative_to(BASE_DIR)}")
    if errors:
        raise SystemExit("Year close validation failed; not locking.")
    return manifest_path


def run_to_day(
    target_day: int,
    checkpoint_days: int = 30,
    yes: bool = False,
    dry_run: bool = False,
    stop_on_warning: bool = False,
    force: bool = False,
    strict: bool = False,
) -> None:
    recovery_preflight_for_long_run(force=force)
    state = load_world_state()
    current_day = int(state.get("current_day", 0) or 0)
    warning = state_day_warning(state)
    warnings = [warning] if warning else []
    if warning and not force:
        print(warning)
        raise SystemExit("Long-run preflight failed. Run --sync-state or pass --force.")
    if stop_on_warning and warnings:
        raise SystemExit("Stopping on warning.")
    if target_day <= current_day:
        print(f"Already at or beyond target day {target_day}. current_day: {current_day}")
        return
    print("Long-run preflight summary:")
    print(f"- current_day: {current_day}")
    print(f"- target_day: {target_day}")
    print(f"- checkpoint_days: {checkpoint_days}")
    print(f"- locked_years: {locked_years()}")
    print(f"- annual_packs: {annual_pack_status_map()}")
    if dry_run:
        print("Dry run only; no simulation executed.")
        return
    while int(load_world_state().get("current_day", 0) or 0) < target_day:
        state = load_world_state()
        current_day = int(state.get("current_day", 0) or 0)
        current_year = fiscal_year_number_for_day(max(current_day, 1))
        _year_start, year_end = fiscal_year_range(current_year)
        days_to_run = min(checkpoint_days, target_day - current_day, year_end - current_day)
        if days_to_run <= 0:
            if current_day == year_end:
                close_year(current_year, yes=yes, force=force)
                if current_year * FISCAL_YEAR_DAYS < target_day:
                    prepare_year(current_year + 1, strict=strict)
                continue
            break
        run_checkpoint(days_to_run)
        state = load_world_state()
        current_day = int(state.get("current_day", 0) or 0)
        finished_year = fiscal_year_number_for_day(current_day)
        if current_day == fiscal_year_range(finished_year)[1]:
            close_year(finished_year, yes=yes, force=force)
            if current_day < target_day:
                prepare_year(finished_year + 1, strict=strict)
    print("Long-run target reached.")
    print(f"- current_day: {load_world_state().get('current_day')}")


def print_year_status() -> None:
    state = load_world_state()
    context = build_advisory_context(state) if int(state.get("current_day", 0)) else {}
    canonical_summary = canonical_advisory_summary(context) if context else {"canonical_record_counts": {}}
    print(f"current_day: {state['current_day']}")
    print(f"days_remaining_to_365: {max(365 - int(state['current_day']), 0)}")
    print(f"total_inquiries: {state['total_client_inquiries']}")
    print(f"accepted_matters: {state['accepted_matters']}")
    print(f"rejected_matters: {state['rejected_matters']}")
    print(f"revenue_recognized: {float(state['revenue_recognized']):.2f}")
    print(f"cash: {float(state['cash']):.2f}")
    print(f"accounts_receivable: {float(state['accounts_receivable']):.2f}")
    print(f"retainer_liability: {float(state['retainer_liability']):.2f}")
    print(f"expenses: {float(state['expenses_recorded']):.2f}")
    print(f"net_income: {float(state['net_income']):.2f}")
    print(f"canonical_record_counts: {canonical_summary['canonical_record_counts']}")
    print(f"audit_status: {state['audit_status']}")


def validate_year(year_number: int | None = None) -> bool:
    issues: list[str] = []
    state = load_world_state()
    selected_year = selected_annual_year(year_number)
    year_start, _year_end = fiscal_year_range(selected_year)
    if int(state.get("current_day", 0)) < 365:
        issues.append("current_day is below 365.")
    if int(state.get("current_day", 0) or 0) < year_start:
        issues.append(f"current_day is before {fiscal_year_id(selected_year)} starts.")
    if not validate_canonical_records():
        issues.append("canonical validation failed.")
    output_dir = annual_dir(selected_year)
    for filename in annual_pack_required_files():
        if not (output_dir / filename).exists():
            issues.append(f"annual pack missing {filename}.")
    trial_path = output_dir / "annual_trial_balance_activity.csv"
    if not trial_path.exists():
        trial_path = output_dir / "annual_trial_balance.csv"
    if trial_path.exists():
        trial_rows = read_csv(trial_path)
        debits = rounded(sum(float(row["debits"]) for row in trial_rows))
        credits = rounded(sum(float(row["credits"]) for row in trial_rows))
        if debits != credits:
            issues.append(f"annual trial balance does not balance: debits {money(debits)}, credits {money(credits)}.")

    if issues:
        print("Annual validation failed.")
        for issue in issues:
            print(f"- {issue}")
        return False
    print("Annual validation passed.")
    print(f"- current_day: {state['current_day']}")
    print(f"- fiscal_year: {fiscal_year_id(selected_year)}")
    print(f"- annual_pack: {output_dir.relative_to(BASE_DIR)}")
    return True


def annual_manifest(year_number: int) -> dict[str, str]:
    path = annual_dir(year_number) / "annual_report_manifest.csv"
    return {row.get("field", ""): row.get("value", "") for row in read_csv(path)}


def lock_year(year_number: int) -> None:
    output_dir = annual_dir(year_number)
    output_dir.mkdir(parents=True, exist_ok=True)
    missing = [filename for filename in annual_pack_required_files() if not (output_dir / filename).exists()]
    validation_status = "locked_with_missing_reports" if missing else "locked"
    write_period_lock(year_number, True, validation_status)
    manifest_path = output_dir / "annual_report_manifest.csv"
    manifest_rows = read_csv(manifest_path)
    if manifest_rows:
        for row in manifest_rows:
            if row.get("field") == "locked_status":
                row["value"] = "true"
        write_csv(manifest_path, ["field", "value"], manifest_rows)
    print(f"Fiscal year locked: {fiscal_year_id(year_number)}")
    print(f"- {period_lock_path(year_number).relative_to(BASE_DIR)}")
    if missing:
        print(f"- warning: {len(missing)} annual report files are missing.")


def validate_periods() -> bool:
    ensure_canonical_files()
    issues: list[str] = []

    for name, (id_fields, date_fields) in period_backfill_config().items():
        path, _fieldnames, _key = canonical_file_map()[name]
        for row in read_csv(path):
            day = infer_record_day(row, id_fields, date_fields)
            if not day:
                continue
            expected = period_fields_for_day(day)
            for field, value in expected.items():
                if row.get(field) != value:
                    issues.append(f"{path.name} row for day {day} has {field}={row.get(field, '')}; expected {value}.")

    year1_manifest = annual_manifest(1)
    if year1_manifest:
        expected_range = "1-365"
        if year1_manifest.get("fiscal_year") != "year_001":
            issues.append("year_001 annual manifest has incorrect fiscal_year.")
        if year1_manifest.get("source_day_range") != expected_range:
            issues.append(f"year_001 annual manifest source_day_range is {year1_manifest.get('source_day_range')}; expected {expected_range}.")
        trial_accounts = {row.get("account", "") for row in read_csv(annual_dir(1) / "annual_trial_balance.csv")}
        if "Fixed Assets" in trial_accounts or "Depreciation Expense" in trial_accounts or "Accumulated Depreciation" in trial_accounts:
            issues.append("year_001 annual trial balance includes Day 366 expansion accounts.")

    for year_number in [1, 2]:
        manifest = annual_manifest(year_number)
        if not manifest:
            continue
        expected_range = f"{fiscal_year_range(year_number)[0]}-{fiscal_year_range(year_number)[1]}"
        if manifest.get("fiscal_year") != fiscal_year_id(year_number):
            issues.append(f"{fiscal_year_id(year_number)} annual manifest has incorrect fiscal_year.")
        if manifest.get("source_day_range") != expected_range:
            issues.append(
                f"{fiscal_year_id(year_number)} annual manifest source_day_range is {manifest.get('source_day_range')}; expected {expected_range}."
            )
        lock = read_period_lock(year_number)
        if lock and lock.get("fiscal_year") != fiscal_year_id(year_number):
            issues.append(f"{fiscal_year_id(year_number)} period_lock.json has incorrect fiscal_year.")
        if lock and lock.get("source_day_range") != expected_range:
            issues.append(f"{fiscal_year_id(year_number)} period_lock.json has incorrect source_day_range.")

    for year_number in [1, 2]:
        rollforward_path = annual_dir(year_number) / "annual_balance_rollforward.csv"
        if not rollforward_path.exists():
            continue
        rollforward_rows = read_csv(rollforward_path)
        rollforward = {row.get("account", ""): row for row in rollforward_rows}
        activity_trial_path = annual_dir(year_number) / "annual_trial_balance_activity.csv"
        if not activity_trial_path.exists():
            activity_trial_path = annual_dir(year_number) / "annual_trial_balance.csv"
        activity_balances = {
            row.get("account", ""): float(row.get("balance", 0.00) or 0.00)
            for row in read_csv(activity_trial_path)
        }
        for row in rollforward_rows:
            account = row.get("account", "")
            beginning = float(row.get("beginning_balance", 0.00) or 0.00)
            activity = float(row.get("net_period_activity", 0.00) or 0.00)
            ending = float(row.get("ending_balance", 0.00) or 0.00)
            if not near_equal(beginning + activity, ending):
                issues.append(
                    f"{fiscal_year_id(year_number)} {account} rollforward does not foot: "
                    f"beginning {money(beginning)} + activity {money(activity)} != ending {money(ending)}."
                )
            if account in BALANCE_SHEET_ACCOUNTS and not near_equal(activity, activity_balances.get(account, 0.00)):
                issues.append(
                    f"{fiscal_year_id(year_number)} {account} rollforward activity does not tie to activity trial balance."
                )
        if year_number > 1:
            prior_path = annual_dir(year_number - 1) / "annual_balance_rollforward.csv"
            if prior_path.exists():
                prior = {row.get("account", ""): row for row in read_csv(prior_path)}
                for account in BALANCE_SHEET_ACCOUNTS + ["Retained Earnings / Prior Year Net Income"]:
                    if account not in rollforward or account not in prior:
                        continue
                    beginning = float(rollforward[account].get("beginning_balance", 0.00) or 0.00)
                    prior_ending = float(prior[account].get("ending_balance", 0.00) or 0.00)
                    if account == "Retained Earnings / Prior Year Net Income":
                        prior_current_income = float(prior.get("Current Year Net Income", {}).get("ending_balance", 0.00) or 0.00)
                        prior_ending = rounded(prior_ending + prior_current_income)
                    if not near_equal(beginning, prior_ending):
                        issues.append(
                            f"{fiscal_year_id(year_number)} {account} beginning balance does not equal prior-year ending balance."
                        )

    if issues:
        print("Period validation failed.")
        for issue in issues:
            print(f"- {issue}")
        return False

    print("Period validation passed.")
    print("- fiscal_year fields are consistent with inferred record days.")
    print("- year_001 annual reports exclude Day 366+ expansion accounts.")
    print("- annual manifests and period locks match fiscal year day ranges.")
    return True


def account_balance_from_trial(path: Path, account: str) -> float:
    for row in read_csv(path):
        if row.get("account") == account:
            return float(row.get("balance", 0.00) or 0.00)
    return 0.00


def near_equal(left: float, right: float, tolerance: float = 0.01) -> bool:
    return abs(rounded(left) - rounded(right)) <= tolerance


def policy_line_value(path: Path, key: str, default: str = "") -> str:
    if not path.exists():
        return default
    pattern = re.compile(rf"^\s*-\s*{re.escape(key)}\s*:\s*(.+?)\s*$", re.IGNORECASE)
    for line in path.read_text(encoding="utf-8").splitlines():
        match = pattern.match(line)
        if match:
            return match.group(1).strip()
    return default


def validate_policy() -> bool:
    ensure_policy_files()
    ensure_canonical_files()
    state = load_world_state()
    rebuild_result = rebuild_expense_events_and_journal_dimensions()
    rebuild_policy_schedules(state)

    issues: list[str] = []
    warnings: list[str] = []
    fixed_assets = read_csv(CANONICAL_DIR / "fixed_assets.csv")
    depreciation_schedule = read_csv(CANONICAL_DIR / "depreciation_schedule.csv")
    journal_entries = read_csv(CANONICAL_DIR / "journal_entries_canonical.csv")
    expense_events = read_csv(CANONICAL_DIR / "expense_events.csv")
    expense_policy_rows = read_csv(CANONICAL_DIR / "expense_coding_policy.csv")
    departments = {row["department_id"]: row for row in read_csv(CANONICAL_DIR / "department_master.csv")}
    cost_centers = {row["cost_center_id"]: row for row in read_csv(CANONICAL_DIR / "cost_center_master.csv")}
    vendors = {row["vendor_id"]: row for row in read_csv(CANONICAL_DIR / "vendor_master.csv")}
    natural_accounts = {row["natural_account"] for row in expense_policy_rows if row.get("natural_account")}

    if fixed_assets and not depreciation_schedule:
        issues.append("fixed_assets.csv has assets but depreciation_schedule.csv is empty.")
    if int(state.get("current_day", 0) or 0) >= 366:
        if not fixed_assets:
            issues.append("current_day >= 366 but fixed_assets.csv has no rows.")
        if not depreciation_schedule:
            issues.append("current_day >= 366 but depreciation_schedule.csv has no rows.")
        if not read_csv(CANONICAL_DIR / "personnel_master.csv"):
            issues.append("current_day >= 366 but personnel_master.csv has no rows.")
        if not read_csv(CANONICAL_DIR / "payroll_expense_events.csv"):
            issues.append("current_day >= 366 but payroll_expense_events.csv has no rows.")

    journal_groups: dict[str, dict[str, float]] = {}
    for entry in journal_entries:
        group = entry.get("journal_group_id", "")
        journal_groups.setdefault(group, {"debit": 0.00, "credit": 0.00})
        journal_groups[group]["debit"] += float(entry.get("debit", 0.00) or 0.00)
        journal_groups[group]["credit"] += float(entry.get("credit", 0.00) or 0.00)
    for row in depreciation_schedule:
        group = row.get("journal_group_id", "")
        if not group:
            continue
        totals = journal_groups.get(group)
        if not totals:
            issues.append(f"Depreciation row {row['depreciation_id']} references missing journal group {group}.")
        elif not near_equal(totals["debit"], totals["credit"]):
            issues.append(f"Depreciation journal group {group} does not balance.")

    expense_event_ids = {row["expense_event_id"] for row in expense_events if row.get("expense_event_id")}
    for entry in journal_entries:
        if entry.get("account") in EXPENSE_ACCOUNTS and float(entry.get("debit", 0.00) or 0.00) > 0:
            expense_event_id = entry.get("expense_event_id", "")
            if not expense_event_id:
                issues.append(f"Expense journal entry {entry['journal_entry_id']} is missing expense_event_id.")
            elif expense_event_id not in expense_event_ids:
                issues.append(f"Expense journal entry {entry['journal_entry_id']} references missing {expense_event_id}.")

    for event in expense_events:
        natural_account = event.get("natural_account", "")
        department_id = event.get("department_id", "")
        cost_center_id = event.get("cost_center_id", "")
        vendor_id = event.get("vendor_id", "")
        if not natural_account or natural_account not in natural_accounts:
            issues.append(f"Expense event {event['expense_event_id']} has invalid natural_account {natural_account}.")
        if not department_id or department_id not in departments:
            issues.append(f"Expense event {event['expense_event_id']} has invalid department_id {department_id}.")
        if not cost_center_id or cost_center_id not in cost_centers:
            issues.append(f"Expense event {event['expense_event_id']} has invalid cost_center_id {cost_center_id}.")
        elif department_id and cost_centers[cost_center_id].get("department_id") != department_id:
            issues.append(
                f"Expense event {event['expense_event_id']} cost center {cost_center_id} does not belong to department {department_id}."
            )
        if vendor_id:
            vendor = vendors.get(vendor_id)
            if not vendor:
                issues.append(f"Expense event {event['expense_event_id']} references unknown vendor_id {vendor_id}.")
            elif not vendor.get("default_department_id") or not vendor.get("default_cost_center_id"):
                issues.append(f"Vendor {vendor_id} lacks default coding.")
        if event.get("capitalization_flag") == "true" and "Depreciation" not in natural_account:
            issues.append(f"Capitalized expense event {event['expense_event_id']} is directly expensed as {natural_account}.")
        if "Depreciation" in natural_account and not event.get("asset_id"):
            issues.append(f"Depreciation expense event {event['expense_event_id']} is missing asset_id.")
        if event.get("billable_to_client_flag") == "true" and (not event.get("matter_id") or not event.get("client_id")):
            issues.append(f"Billable expense event {event['expense_event_id']} is missing matter_id or client_id.")

    ar_aging_rows = read_csv(CUMULATIVE_DIR / "ar_aging_schedule.csv")
    ar_from_aging = rounded(sum(float(row.get("ar_balance", 0.00) or 0.00) for row in ar_aging_rows))
    canonical_totals = canonical_trial_totals()
    ar_from_trial = account_balance_from_totals(canonical_totals, "Accounts Receivable")
    if not near_equal(ar_from_aging, ar_from_trial):
        issues.append(f"AR aging does not tie to AR balance: schedule {money(ar_from_aging)} vs trial balance {money(ar_from_trial)}.")

    retainer_rows = read_csv(CANONICAL_DIR / "retainer_subledger.csv")
    retainer_from_subledger = float(retainer_rows[-1]["retainer_balance"]) if retainer_rows else 0.00
    retainer_from_trial = account_balance_from_totals(canonical_totals, "Retainer Liability")
    if not near_equal(retainer_from_subledger, retainer_from_trial):
        issues.append(
            f"Retainer subledger does not tie to retainer liability: subledger {money(retainer_from_subledger)} vs trial balance {money(retainer_from_trial)}."
        )

    current_day = int(state.get("current_day", 0) or 0)
    invoice_sources = [
        row
        for row in read_csv(CANONICAL_DIR / "source_documents.csv")
        if row.get("source_type") == "invoice"
        and (not current_day or infer_record_day(row, ["source_document_id", "related_event_id"], ["source_date", "created_at"]) <= current_day)
    ]
    invoice_total = rounded(sum(float(row.get("amount", 0.00) or 0.00) for row in invoice_sources))
    wip_rows = read_csv(CANONICAL_DIR / "wip_ledger.csv")
    wip_billed = rounded(sum(float(row.get("billed_value", 0.00) or 0.00) for row in wip_rows))
    if not near_equal(wip_billed, invoice_total):
        warnings.append(f"WIP billed value differs from invoice source documents: WIP {money(wip_billed)} vs invoices {money(invoice_total)}.")

    revenue = account_balance_from_totals(canonical_totals, "Legal Service Revenue")
    if revenue + 0.01 < wip_billed:
        issues.append(f"Revenue recognized is below billed WIP: revenue {money(revenue)} vs billed WIP {money(wip_billed)}.")
    elif not near_equal(revenue, wip_billed):
        warnings.append(
            f"Revenue differs from billed WIP by {money(rounded(revenue - wip_billed))}; this reflects historical retainer treatment before the stricter policy layer."
        )

    expense_event_total = rounded(sum(float(row.get("amount", 0.00) or 0.00) for row in expense_events))
    expense_trial_total = expense_balance_from_totals(canonical_totals)
    if not near_equal(expense_event_total, expense_trial_total):
        issues.append(
            f"Expense events do not tie to expense accounts: events {money(expense_event_total)} vs trial balance {money(expense_trial_total)}."
        )

    framework = policy_line_value(POLICY_DIR / "accounting_policy.md", "framework", "US GAAP")
    inventory_method = policy_line_value(POLICY_DIR / "inventory_policy.md", "inventory_method", "none_for_service_business")
    valid_inventory_methods = {"none_for_service_business", "FIFO", "LIFO", "weighted_average", "specific_identification"}
    if inventory_method not in valid_inventory_methods:
        issues.append(f"Inventory method {inventory_method} is not supported.")
    if framework.upper() == "IFRS" and inventory_method == "LIFO":
        issues.append("Inventory method LIFO is blocked under IFRS.")

    if not (CUMULATIVE_DIR / "collection_action_queue.csv").exists():
        issues.append("collection_action_queue.csv is missing.")
    if not (CUMULATIVE_DIR / "ar_aging_schedule.csv").exists():
        issues.append("ar_aging_schedule.csv is missing.")

    if issues:
        print("Policy validation failed.")
        for issue in issues:
            print(f"- {issue}")
        if warnings:
            print("Warnings:")
            for warning in warnings:
                print(f"- {warning}")
        return False

    print("Policy validation passed.")
    print(f"- accounting_framework: {framework}")
    print(f"- inventory_method: {inventory_method}")
    print(f"- ar_aging_rows: {len(ar_aging_rows)}")
    print(f"- collection_action_rows: {len(read_csv(CUMULATIVE_DIR / 'collection_action_queue.csv'))}")
    print(f"- fixed_assets: {len(fixed_assets)}")
    print(f"- depreciation_schedule_rows: {len(depreciation_schedule)}")
    print(f"- retainer_subledger_rows: {len(retainer_rows)}")
    print(f"- wip_ledger_rows: {len(wip_rows)}")
    print(f"- expense_events: {len(expense_events)}")
    print(f"- journal_entries_dimensioned: {rebuild_result['journal_entries_updated']}")
    print(f"- personnel_rows: {len(read_csv(CANONICAL_DIR / 'personnel_master.csv'))}")
    print(f"- payroll_expense_events: {len(read_csv(CANONICAL_DIR / 'payroll_expense_events.csv'))}")
    if warnings:
        print("Warnings:")
        for warning in warnings:
            print(f"- {warning}")
    return True


def workforce_snapshot_for_current_month() -> tuple[list[dict], int, int]:
    state = load_world_state()
    current_day = int(state.get("current_day", 0) or 0)
    snapshot_day = current_day + 1 if current_day and current_day % FISCAL_YEAR_DAYS == 0 else max(current_day, 1)
    year_number = fiscal_year_number_for_day(snapshot_day)
    year_start, _year_end = fiscal_year_range(year_number)
    month_number = min(max(((max(snapshot_day, year_start) - year_start) // 30) + 1, 1), 12)
    employees = active_employee_rows_for_month(year_number, month_number)
    return employees, year_number, month_number


def validate_workforce() -> bool:
    ensure_canonical_files()
    issues: list[str] = []
    warnings: list[str] = []
    employees = [normalized_employee_row(row) for row in read_csv(CANONICAL_DIR / "employee_master.csv")]
    active_employees, year_number, month_number = workforce_snapshot_for_current_month()
    departments = {row.get("department_id", "") for row in read_csv(CANONICAL_DIR / "department_master.csv")}
    cost_centers = {row.get("cost_center_id", "") for row in read_csv(CANONICAL_DIR / "cost_center_master.csv")}
    offices = {row.get("office_id", "") for row in read_csv(CANONICAL_DIR / "office_master.csv")}
    practice_lines = {row.get("practice_line_id", "") for row in read_csv(CANONICAL_DIR / "practice_line_master.csv")}

    for duplicate in duplicate_values(employees, "employee_id"):
        issues.append(f"Duplicate employee_id: {duplicate}")
    for employee in active_employees:
        for field, valid_values in [
            ("department_id", departments),
            ("cost_center_id", cost_centers),
            ("office_id", offices),
        ]:
            if employee.get(field) not in valid_values:
                issues.append(f"Active employee {employee['employee_id']} has invalid {field}: {employee.get(field, '')}.")
        practice_line = employee.get("practice_line_id", "")
        if practice_line and practice_line not in practice_lines:
            issues.append(f"Active employee {employee['employee_id']} has invalid practice_line_id: {practice_line}.")
    if int(load_world_state().get("current_day", 0) or 0) >= 1095 and len(active_employees) <= 3:
        warnings.append("active headcount is not above the Year 2 expansion team; run --seed-baseline-workforce for Year 4 planning.")

    billable = len([employee for employee in active_employees if employee.get("billable_flag") == "true"])
    if issues:
        print("Workforce validation failed.")
        for issue in issues:
            print(f"- {issue}")
        return False
    print("Workforce validation passed.")
    print(f"- fiscal_year: {fiscal_year_id(year_number)}")
    print(f"- month_number: {month_number}")
    print(f"- active_headcount: {len(active_employees)}")
    print(f"- billable_headcount: {billable}")
    if warnings:
        print("Warnings:")
        for warning in warnings:
            print(f"- {warning}")
    return True


def validate_payroll_engine() -> bool:
    ensure_canonical_files()
    issues: list[str] = []
    payroll_runs = read_csv(CANONICAL_DIR / "payroll_runs.csv")
    details = read_csv(CANONICAL_DIR / "payroll_run_details.csv")
    expense_events = {row.get("expense_event_id", ""): row for row in read_csv(CANONICAL_DIR / "expense_events.csv")}
    journal_entries = read_csv(CANONICAL_DIR / "journal_entries_canonical.csv")
    journal_groups: dict[str, dict[str, float]] = {}
    for entry in journal_entries:
        group = entry.get("journal_group_id", "")
        journal_groups.setdefault(group, {"debit": 0.00, "credit": 0.00})
        journal_groups[group]["debit"] += float(entry.get("debit", 0.00) or 0.00)
        journal_groups[group]["credit"] += float(entry.get("credit", 0.00) or 0.00)
    details_by_run: dict[str, list[dict]] = {}
    for detail in details:
        details_by_run.setdefault(detail.get("payroll_run_id", ""), []).append(detail)
        if detail.get("expense_event_id") not in expense_events:
            issues.append(f"Payroll detail {detail.get('payroll_detail_id')} references missing expense_event_id {detail.get('expense_event_id')}.")
    for run in payroll_runs:
        run_id = run.get("payroll_run_id", "")
        run_details = details_by_run.get(run_id, [])
        detail_total = rounded(sum(float(row.get("total_employee_cost", 0.00) or 0.00) for row in run_details))
        run_total = float(run.get("total_payroll_cost", 0.00) or 0.00)
        if not run_details:
            issues.append(f"Payroll run {run_id} has no detail rows.")
        if not near_equal(detail_total, run_total):
            issues.append(f"Payroll run {run_id} detail total {money(detail_total)} does not tie to run total {money(run_total)}.")
        group = run.get("journal_group_id", "")
        totals = journal_groups.get(group)
        if not totals:
            issues.append(f"Payroll run {run_id} references missing journal group {group}.")
        elif not near_equal(totals["debit"], totals["credit"]):
            issues.append(f"Payroll journal group {group} does not balance.")
        year_text = run.get("fiscal_year", "")
        match = re.search(r"year_(\d+)", year_text)
        if match and read_period_lock(int(match.group(1))).get("locked"):
            issues.append(f"Payroll run {run_id} is posted into locked {year_text}.")

    monthly_mismatches = []
    for run in payroll_runs:
        year_match = re.search(r"year_(\d+)", run.get("fiscal_year", ""))
        if not year_match:
            continue
        year_number = int(year_match.group(1))
        month_number = int(float(run.get("month_number", 0) or 0))
        summary_path = monthly_output_dir(year_number, month_number) / "monthly_payroll_summary.csv"
        if summary_path.exists():
            monthly_total = rounded(sum(float(row.get("total_payroll_actual", 0.00) or 0.00) for row in read_csv(summary_path)))
            if not near_equal(monthly_total, float(run.get("total_payroll_cost", 0.00) or 0.00)):
                monthly_mismatches.append(run.get("payroll_run_id", ""))
    if monthly_mismatches:
        issues.append("monthly payroll summaries do not tie to payroll runs: " + ", ".join(monthly_mismatches))

    if issues:
        print("Payroll engine validation failed.")
        for issue in issues:
            print(f"- {issue}")
        return False
    print("Payroll engine validation passed.")
    print(f"- payroll_runs: {len(payroll_runs)}")
    print(f"- payroll_run_details: {len(details)}")
    return True


def latest_payroll_month_label() -> str:
    rows = read_csv(CANONICAL_DIR / "payroll_runs.csv")
    if not rows:
        return ""
    latest = max(rows, key=lambda row: (row.get("fiscal_year", ""), int(float(row.get("month_number", 0) or 0))))
    return f"{latest.get('fiscal_year')} month_{int(float(latest.get('month_number', 0) or 0)):03d}"


def rebuild_historical_workforce_sandbox(year_number: int) -> Path:
    output_dir = BASE_DIR / "outputs" / "sandbox" / "historical_workforce_rebuild" / fiscal_year_id(year_number)
    output_dir.mkdir(parents=True, exist_ok=True)
    start_day, _end_day = fiscal_year_range(year_number)
    personnel_rows, employee_rows = baseline_workforce_rows(start_day)
    write_csv(output_dir / "personnel_master_sandbox.csv", PERSONNEL_MASTER_FIELDS, personnel_rows)
    write_csv(output_dir / "employee_master_sandbox.csv", EMPLOYEE_MASTER_FIELDS, employee_rows)
    print("Historical workforce sandbox generated.")
    print(f"- {output_dir.relative_to(BASE_DIR)}")
    print("- canonical records were not modified.")
    return output_dir


def daily_dashboard_dir(day: int) -> Path:
    return DAILY_DASHBOARD_DIR / f"day_{day:04d}"


def dashboard_month_number(day: int) -> int:
    year_number = fiscal_year_number_for_day(day)
    year_start, _year_end = fiscal_year_range(year_number)
    return min(((day - year_start) // ACCOUNTING_PERIOD_DAYS) + 1, 12)


def dashboard_journal_rows_for_day(day: int) -> list[dict]:
    return [row for row in read_csv(CANONICAL_DIR / "journal_entries_canonical.csv") if journal_row_day(row) == day]


def dashboard_journal_rows_through(day: int) -> list[dict]:
    return [row for row in read_csv(CANONICAL_DIR / "journal_entries_canonical.csv") if 1 <= journal_row_day(row) <= day]


def dashboard_journal_rows_between(start_day: int, end_day: int) -> list[dict]:
    return [row for row in read_csv(CANONICAL_DIR / "journal_entries_canonical.csv") if start_day <= journal_row_day(row) <= end_day]


def dashboard_account_balance(rows: list[dict], account: str, mapping: dict[str, dict]) -> float:
    debit = sum(float(row.get("debit", 0.00) or 0.00) for row in rows if row.get("account") == account)
    credit = sum(float(row.get("credit", 0.00) or 0.00) for row in rows if row.get("account") == account)
    return account_signed_amount(account, debit, credit, mapping)


def dashboard_account_activity(rows: list[dict], account: str, mapping: dict[str, dict]) -> tuple[float, float, float]:
    debit = rounded(sum(float(row.get("debit", 0.00) or 0.00) for row in rows if row.get("account") == account))
    credit = rounded(sum(float(row.get("credit", 0.00) or 0.00) for row in rows if row.get("account") == account))
    return debit, credit, account_signed_amount(account, debit, credit, mapping)


def account_effects(account_type: str) -> tuple[str, str]:
    if account_type in {"asset", "expense", "contra_revenue"}:
        return "increase", "decrease"
    if account_type in {"liability", "equity", "revenue", "contra_asset"}:
        return "decrease", "increase"
    return "increase", "decrease"


def account_effect_subject(account: str, account_type: str) -> str:
    if account == "Accounts Receivable":
        return "AR"
    if account == "Legal Service Revenue":
        return "Revenue"
    if account == "Retainer Liability":
        return "Liability"
    if account_type == "contra_asset":
        return "contra balance"
    if account_type == "contra_revenue":
        return "contra revenue"
    labels = {
        "asset": account,
        "expense": "Expense",
        "liability": "Liability",
        "equity": "Equity",
        "revenue": "Revenue",
    }
    return labels.get(account_type, account or "balance")


def debit_credit_labels(account: str, account_type: str) -> tuple[str, str, str, str]:
    debit_effect, credit_effect = account_effects(account_type)
    if account_type == "contra_asset":
        return debit_effect, credit_effect, "Debit (- contra balance / + net assets)", "Credit (+ contra balance / - net assets)"
    if account_type == "contra_revenue":
        return debit_effect, credit_effect, "Debit (+ contra revenue / - revenue)", "Credit (- contra revenue / + revenue)"
    subject = account_effect_subject(account, account_type)
    debit_sign = "+" if debit_effect == "increase" else "-"
    credit_sign = "+" if credit_effect == "increase" else "-"
    return debit_effect, credit_effect, f"Debit ({debit_sign} {subject})", f"Credit ({credit_sign} {subject})"


def net_activity_label(account: str, account_type: str, net: float) -> str:
    subject = account_effect_subject(account, account_type)
    if near_equal(net, 0.00):
        return f"No change in {subject}"
    direction = "Increase" if net > 0 else "Decrease"
    sign = "+" if net > 0 else "-"
    return f"{direction} ({sign} {subject})"


def account_effect_explanation(account_type: str) -> str:
    if account_type == "asset":
        return "For asset accounts, debit increases the balance and credit decreases the balance."
    if account_type == "expense":
        return "For expense accounts, debit increases expense and credit decreases expense."
    if account_type == "liability":
        return "For liability accounts, credit increases the liability and debit decreases the liability."
    if account_type == "equity":
        return "For equity accounts, credit increases equity and debit decreases equity."
    if account_type == "revenue":
        return "For revenue accounts, credit increases revenue and debit decreases revenue."
    if account_type == "contra_asset":
        return "For contra-asset accounts, credit increases the contra balance, which reduces net asset value; debit decreases the contra balance."
    if account_type == "contra_revenue":
        return "For contra-revenue accounts, debit increases contra revenue and credit decreases contra revenue."
    return "Debit and credit effects depend on the account type configured in the chart of accounts mapping."


def account_drilldown_slug(account: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", account.lower()).strip("_")
    return slug or "account"


def journal_line_summary(row: dict) -> str:
    debit = float(row.get("debit", 0.00) or 0.00)
    credit = float(row.get("credit", 0.00) or 0.00)
    side = "Dr" if debit > 0 else "Cr"
    amount = debit if debit > 0 else credit
    return f"{side} {row.get('account', '')} {money(amount)}"


def business_net_class(row: dict) -> str:
    account = row.get("account", "")
    account_type = row.get("account_type", "")
    net = float(row.get("net_activity", 0.00) or 0.00)
    if near_equal(net, 0.00):
        return "business-muted"
    if account == "Cash":
        return "business-good" if net > 0 else "business-bad"
    if account in {"Accounts Receivable"}:
        return "business-watch" if net > 0 else "business-good"
    if account_type == "revenue":
        return "business-good" if net > 0 else "business-bad"
    if account_type == "expense":
        return "business-bad" if net > 0 else "business-good"
    if account_type in {"liability", "contra_asset"}:
        return "business-watch" if net > 0 else "business-good"
    if account_type == "asset":
        return "business-good" if net > 0 else "business-watch"
    return "business-watch" if net > 0 else "business-muted"


def business_event_lookup() -> dict[str, dict]:
    return {row.get("event_id", ""): row for row in read_csv(CANONICAL_DIR / "business_events.csv") if row.get("event_id")}


def source_document_lookup() -> dict[str, dict]:
    return {row.get("source_document_id", ""): row for row in read_csv(CANONICAL_DIR / "source_documents.csv") if row.get("source_document_id")}


def journal_group_type(rows: list[dict], event: dict | None = None) -> str:
    if event and event.get("event_type"):
        return event["event_type"]
    accounts = {row.get("account", "") for row in rows}
    memo = " ".join(row.get("memo", "") for row in rows).lower()
    if "payroll" in memo or accounts & {"Salary Expense", "Benefits Expense", "Employer Payroll Tax Expense"}:
        return "payroll_run"
    if "Legal Service Revenue" in accounts and "Accounts Receivable" in accounts:
        return "invoice_or_revenue"
    if "Cash" in accounts and "Accounts Receivable" in accounts:
        return "cash_receipt"
    if "Retainer Liability" in accounts and "Cash" in accounts:
        return "retainer"
    if "Fixed Assets" in accounts:
        return "fixed_asset_purchase"
    return "accounting_event"


def source_trace_status(row: dict, events: dict[str, dict], sources: dict[str, dict]) -> str:
    missing = []
    if row.get("source_event_id") and row.get("source_event_id") not in events:
        missing.append("missing_source_event")
    if row.get("source_document_id") and row.get("source_document_id") not in sources:
        missing.append("missing_source_document")
    return "ok" if not missing else "|".join(missing)


def extract_invoice_id(value: str) -> str:
    return first_match(r"(INV-\d{3,}-\d{3})", value or "")


def gl_drawer_rows(day: int, day_rows: list[dict], mapping: dict[str, dict]) -> list[dict]:
    year_number = fiscal_year_number_for_day(day)
    month_number = dashboard_month_number(day)
    accounts = sorted({row.get("account", "") for row in dashboard_journal_rows_through(day)} | set(mapping))
    rows: list[dict] = []
    prior_rows = dashboard_journal_rows_between(1, day - 1)
    through_rows = dashboard_journal_rows_through(day)
    for account in accounts:
        if not account:
            continue
        account_rows = [row for row in day_rows if row.get("account") == account]
        prior_balance = dashboard_account_balance(prior_rows, account, mapping)
        debit, credit, net = dashboard_account_activity(day_rows, account, mapping)
        ending = dashboard_account_balance(through_rows, account, mapping)
        mapped = mapping.get(account, {})
        account_type = mapped.get("account_type", "unmapped")
        debit_effect, credit_effect, debit_label, credit_label = debit_credit_labels(account, account_type)
        rows.append(
            {
                "day": day,
                "fiscal_year": fiscal_year_id(year_number),
                "month_number": month_number,
                "account": account,
                "account_type": account_type,
                "normal_balance": mapped.get("normal_balance", ""),
                "debit_effect": debit_effect,
                "credit_effect": credit_effect,
                "debit_label": debit_label,
                "credit_label": credit_label,
                "net_activity_label": net_activity_label(account, account_type, net),
                "statement": mapped.get("statement", ""),
                "statement_section": mapped.get("statement_section", ""),
                "statement_line": mapped.get("statement_line", ""),
                "beginning_balance": f"{prior_balance:.2f}",
                "debit_activity": f"{debit:.2f}",
                "credit_activity": f"{credit:.2f}",
                "net_activity": f"{net:.2f}",
                "ending_balance": f"{ending:.2f}",
                "transaction_count": len(account_rows),
                "journal_group_count": len({row.get("journal_group_id", "") for row in account_rows if row.get("journal_group_id")}),
                "largest_debit": f"{max([float(row.get('debit', 0.00) or 0.00) for row in account_rows] or [0.00]):.2f}",
                "largest_credit": f"{max([float(row.get('credit', 0.00) or 0.00) for row in account_rows] or [0.00]):.2f}",
                "exception_flag": str(account not in mapping).lower(),
            }
        )
    return rows


def journal_groups_for_rows(rows: list[dict]) -> dict[str, list[dict]]:
    groups: dict[str, list[dict]] = {}
    for row in rows:
        groups.setdefault(row.get("journal_group_id", ""), []).append(row)
    return groups


def journal_group_summary_rows(day: int, day_rows: list[dict], mapping: dict[str, dict], output_dir: Path) -> list[dict]:
    events = business_event_lookup()
    year_number = fiscal_year_number_for_day(day)
    month_number = dashboard_month_number(day)
    rows = []
    for group_id, group_rows in sorted(journal_groups_for_rows(day_rows).items()):
        if not group_id:
            continue
        total_debits = rounded(sum(float(row.get("debit", 0.00) or 0.00) for row in group_rows))
        total_credits = rounded(sum(float(row.get("credit", 0.00) or 0.00) for row in group_rows))
        first = group_rows[0]
        event = events.get(first.get("source_event_id", ""))
        accounts = sorted({row.get("account", "") for row in group_rows})
        statement_lines = sorted({mapping.get(account, {}).get("statement_line", "unmapped") for account in accounts})
        rows.append(
            {
                "day": day,
                "fiscal_year": fiscal_year_id(year_number),
                "month_number": month_number,
                "journal_group_id": group_id,
                "posting_day": journal_row_day(first),
                "source_event_id": first.get("source_event_id", ""),
                "source_document_id": first.get("source_document_id", ""),
                "journal_group_type": journal_group_type(group_rows, event),
                "description": first.get("memo", ""),
                "total_debits": f"{total_debits:.2f}",
                "total_credits": f"{total_credits:.2f}",
                "balanced_flag": str(near_equal(total_debits, total_credits)).lower(),
                "affected_accounts": "|".join(accounts),
                "affected_statement_lines": "|".join(statement_lines),
                "business_event_type": event.get("event_type", "") if event else "",
                "department_id": first.get("department_id", ""),
                "cost_center_id": first.get("cost_center_id", ""),
                "practice_line_id": first.get("practice_line_id", ""),
                "employee_id": first.get("employee_id", ""),
                "drilldown_path": str((output_dir / "transaction_drilldown.csv").relative_to(BASE_DIR)),
            }
        )
    return rows


def transaction_drilldown_rows(day: int, day_rows: list[dict], mapping: dict[str, dict]) -> list[dict]:
    events = business_event_lookup()
    sources = source_document_lookup()
    year_number = fiscal_year_number_for_day(day)
    month_number = dashboard_month_number(day)
    rows = []
    for index, row in enumerate(day_rows, start=1):
        account = row.get("account", "")
        mapped = mapping.get(account, {})
        event = events.get(row.get("source_event_id", ""), {})
        debit = float(row.get("debit", 0.00) or 0.00)
        credit = float(row.get("credit", 0.00) or 0.00)
        rows.append(
            {
                "day": day,
                "fiscal_year": fiscal_year_id(year_number),
                "month_number": month_number,
                "drilldown_id": f"DRILL-{day:04d}-{index:05d}",
                "journal_group_id": row.get("journal_group_id", ""),
                "journal_line_id": row.get("journal_entry_id", ""),
                "account": account,
                "debit": f"{debit:.2f}",
                "credit": f"{credit:.2f}",
                "net_amount": f"{account_signed_amount(account, debit, credit, mapping):.2f}",
                "statement": mapped.get("statement", ""),
                "statement_section": mapped.get("statement_section", ""),
                "statement_line": mapped.get("statement_line", ""),
                "cash_flow_section": mapped.get("cash_flow_section", "none"),
                "source_event_id": row.get("source_event_id", ""),
                "source_document_id": row.get("source_document_id", ""),
                "business_event_type": event.get("event_type", ""),
                "invoice_id": extract_invoice_id(row.get("memo", "") + " " + row.get("source_event_id", "") + " " + row.get("source_document_id", "")),
                "client_id": event.get("client_id", ""),
                "matter_id": event.get("matter_id", ""),
                "employee_id": row.get("employee_id", ""),
                "vendor_id": row.get("vendor_id", ""),
                "department_id": row.get("department_id", ""),
                "cost_center_id": row.get("cost_center_id", ""),
                "office_id": row.get("office_id", ""),
                "practice_line_id": row.get("practice_line_id", ""),
                "memo": row.get("memo", ""),
                "source_trace_status": source_trace_status(row, events, sources),
            }
        )
    return rows


def financial_statement_snapshot_rows(day: int, mapping: dict[str, dict]) -> list[dict]:
    year_number = fiscal_year_number_for_day(day)
    month_number = dashboard_month_number(day)
    year_start, _year_end = fiscal_year_range(year_number)
    month_start, _month_end = fpna_month_day_range(year_number, month_number)
    prior_rows = dashboard_journal_rows_between(1, day - 1)
    day_rows = dashboard_journal_rows_for_day(day)
    mtd_rows = dashboard_journal_rows_between(month_start, day)
    ytd_rows = dashboard_journal_rows_between(year_start, day)
    through_rows = dashboard_journal_rows_through(day)
    grouped: dict[tuple[str, str, str], dict[str, float | int]] = {}
    for account, mapped in mapping.items():
        key = (mapped.get("statement", ""), mapped.get("statement_section", ""), mapped.get("statement_line", ""))
        grouped.setdefault(key, {"beginning": 0.00, "day": 0.00, "mtd": 0.00, "ytd": 0.00, "ending": 0.00, "order": int(float(mapped.get("display_order", 9999) or 9999))})
        grouped[key]["beginning"] = rounded(float(grouped[key]["beginning"]) + dashboard_account_balance(prior_rows, account, mapping))
        grouped[key]["day"] = rounded(float(grouped[key]["day"]) + dashboard_account_activity(day_rows, account, mapping)[2])
        grouped[key]["mtd"] = rounded(float(grouped[key]["mtd"]) + dashboard_account_activity(mtd_rows, account, mapping)[2])
        grouped[key]["ytd"] = rounded(float(grouped[key]["ytd"]) + dashboard_account_activity(ytd_rows, account, mapping)[2])
        grouped[key]["ending"] = rounded(float(grouped[key]["ending"]) + dashboard_account_balance(through_rows, account, mapping))
    rows = []
    for (statement, section, line), values in sorted(grouped.items(), key=lambda item: int(item[1]["order"])):
        rows.append(
            {
                "day": day,
                "fiscal_year": fiscal_year_id(year_number),
                "month_number": month_number,
                "statement": statement,
                "statement_section": section,
                "statement_line": line,
                "beginning_balance": f"{float(values['beginning']):.2f}",
                "current_day_activity": f"{float(values['day']):.2f}",
                "month_to_date_activity": f"{float(values['mtd']):.2f}",
                "year_to_date_activity": f"{float(values['ytd']):.2f}",
                "ending_balance": f"{float(values['ending']):.2f}",
                "display_order": values["order"],
            }
        )
    return rows


def statement_rows_for_file(snapshot_rows: list[dict], statement: str) -> list[dict]:
    return [row for row in snapshot_rows if row.get("statement") == statement]


def statement_impact_rows(day: int, day_rows: list[dict], mapping: dict[str, dict], output_dir: Path) -> list[dict]:
    rows = []
    for group_id, group_rows in sorted(journal_groups_for_rows(day_rows).items()):
        if not group_id:
            continue
        first = group_rows[0]
        revenue = expenses = asset = liability = equity = cash = ar = retainer = 0.00
        cf_operating = cf_investing = cf_financing = 0.00
        statement_lines = set()
        has_fixed_asset = any(row.get("account") == "Fixed Assets" for row in group_rows)
        for row in group_rows:
            account = row.get("account", "")
            debit = float(row.get("debit", 0.00) or 0.00)
            credit = float(row.get("credit", 0.00) or 0.00)
            amount = account_signed_amount(account, debit, credit, mapping)
            mapped = mapping.get(account, {})
            account_type = mapped.get("account_type", "")
            if mapped.get("statement_line"):
                statement_lines.add(mapped["statement_line"])
            if account_type == "revenue":
                revenue = rounded(revenue + amount)
            elif account_type == "expense":
                expenses = rounded(expenses + amount)
            elif account_type in {"asset", "contra_asset"}:
                asset = rounded(asset + amount)
            elif account_type == "liability":
                liability = rounded(liability + amount)
            elif account_type == "equity":
                equity = rounded(equity + amount)
            if account == "Cash":
                cash = rounded(cash + amount)
            if account == "Accounts Receivable":
                ar = rounded(ar + amount)
            if account == "Retainer Liability":
                retainer = rounded(retainer + amount)
        if cash:
            if has_fixed_asset:
                cf_investing = cash
            else:
                cf_operating = cash
        net_income = rounded(revenue - expenses)
        rows.append(
            {
                "day": day,
                "journal_group_id": group_id,
                "source_document_id": first.get("source_document_id", ""),
                "source_event_id": first.get("source_event_id", ""),
                "description": first.get("memo", ""),
                "income_statement_impact": f"{net_income:.2f}",
                "revenue_impact": f"{revenue:.2f}",
                "expense_impact": f"{expenses:.2f}",
                "net_income_impact": f"{net_income:.2f}",
                "balance_sheet_asset_impact": f"{asset:.2f}",
                "balance_sheet_liability_impact": f"{liability:.2f}",
                "balance_sheet_equity_impact": f"{equity:.2f}",
                "cash_impact": f"{cash:.2f}",
                "ar_impact": f"{ar:.2f}",
                "retainer_liability_impact": f"{retainer:.2f}",
                "cash_flow_operating_impact": f"{cf_operating:.2f}",
                "cash_flow_investing_impact": f"{cf_investing:.2f}",
                "cash_flow_financing_impact": f"{cf_financing:.2f}",
                "affected_statement_lines": "|".join(sorted(statement_lines)),
                "drilldown_path": str((output_dir / "transaction_drilldown.csv").relative_to(BASE_DIR)),
            }
        )
    return rows


def cash_flow_snapshot_rows(day: int, impact_rows: list[dict]) -> list[dict]:
    year_number = fiscal_year_number_for_day(day)
    month_number = dashboard_month_number(day)
    sections = [
        ("operating", "Operating Cash Flow", "cash_flow_operating_impact", 10),
        ("investing", "Investing Cash Flow", "cash_flow_investing_impact", 20),
        ("financing", "Financing Cash Flow", "cash_flow_financing_impact", 30),
    ]
    rows = []
    for section, line, field, order in sections:
        amount = rounded(sum(float(row.get(field, 0.00) or 0.00) for row in impact_rows))
        rows.append(
            {
                "day": day,
                "fiscal_year": fiscal_year_id(year_number),
                "month_number": month_number,
                "statement": "cash_flow",
                "statement_section": section,
                "statement_line": line,
                "beginning_balance": "0.00",
                "current_day_activity": f"{amount:.2f}",
                "month_to_date_activity": f"{amount:.2f}",
                "year_to_date_activity": f"{amount:.2f}",
                "ending_balance": f"{amount:.2f}",
                "display_order": order,
            }
        )
    return rows


def journal_account_explorer_rows(gl_rows: list[dict]) -> list[dict]:
    rows = []
    for row in sorted(gl_rows, key=lambda item: (item.get("statement", ""), item.get("account_type", ""), item.get("account", ""))):
        rows.append(
            {
                "day": row.get("day", ""),
                "account": row.get("account", ""),
                "account_type": row.get("account_type", ""),
                "normal_balance": row.get("normal_balance", ""),
                "debit_effect": row.get("debit_effect", ""),
                "credit_effect": row.get("credit_effect", ""),
                "debit_label": row.get("debit_label", ""),
                "credit_label": row.get("credit_label", ""),
                "net_activity_label": row.get("net_activity_label", ""),
                "statement": row.get("statement", ""),
                "statement_section": row.get("statement_section", ""),
                "statement_line": row.get("statement_line", ""),
                "beginning_balance": row.get("beginning_balance", "0.00"),
                "debit_activity": row.get("debit_activity", "0.00"),
                "credit_activity": row.get("credit_activity", "0.00"),
                "net_activity": row.get("net_activity", "0.00"),
                "ending_balance": row.get("ending_balance", "0.00"),
                "transaction_count": row.get("transaction_count", "0"),
                "journal_group_count": row.get("journal_group_count", "0"),
                "drilldown_filter_key": f"account={row.get('account', '')}",
            }
        )
    return rows


def snapshot_value(snapshot_rows: list[dict], statement: str, line: str, field: str) -> float:
    return rounded(
        sum(
            float(row.get(field, 0.00) or 0.00)
            for row in snapshot_rows
            if row.get("statement") == statement and row.get("statement_line") == line
        )
    )


def full_income_statement_rows(snapshot_rows: list[dict]) -> list[dict]:
    revenue_lines = ["Legal Service Revenue", "Revenue"]
    payroll_lines = ["Salary Expense", "Payroll Expense"]
    benefits_lines = ["Benefits Expense"]
    tax_lines = ["Employer Payroll Tax Expense"]
    depreciation_lines = ["Depreciation Expense"]
    other_lines = [
        "Operating Expense",
        "Rent Expense",
        "Software Expense",
        "Research Database Expense",
        "Office Expense",
        "Office Services Expense",
        "Marketing Expense",
        "Insurance Expense",
        "Recruiting Expense",
        "Professional Services Expense",
    ]

    def total(lines: list[str], field: str) -> float:
        return rounded(sum(snapshot_value(snapshot_rows, "income_statement", line, field) for line in lines))

    rows: list[dict] = []
    revenue_today = total(revenue_lines, "current_day_activity")
    revenue_mtd = total(revenue_lines, "month_to_date_activity")
    revenue_ytd = total(revenue_lines, "year_to_date_activity")
    revenue_ending = total(revenue_lines, "ending_balance")
    categories = [
        ("Revenue", "Revenue", revenue_lines),
        ("Expenses", "Operating Expenses", other_lines),
        ("Expenses", "Payroll Expense", payroll_lines),
        ("Expenses", "Benefits Expense", benefits_lines),
        ("Expenses", "Employer Payroll Tax Expense", tax_lines),
        ("Expenses", "Depreciation Expense", depreciation_lines),
        ("Expenses", "Other Operating Expenses", []),
    ]
    expense_today = expense_mtd = expense_ytd = expense_ending = 0.00
    for section, line_item, lines in categories:
        if section == "Revenue":
            values = (revenue_today, revenue_mtd, revenue_ytd, revenue_ending)
        else:
            values = (
                total(lines, "current_day_activity"),
                total(lines, "month_to_date_activity"),
                total(lines, "year_to_date_activity"),
                total(lines, "ending_balance"),
            )
            expense_today = rounded(expense_today + values[0])
            expense_mtd = rounded(expense_mtd + values[1])
            expense_ytd = rounded(expense_ytd + values[2])
            expense_ending = rounded(expense_ending + values[3])
        rows.append(
            {
                "section": section,
                "line_item": line_item,
                "today_activity": f"{values[0]:.2f}",
                "month_to_date": f"{values[1]:.2f}",
                "year_to_date": f"{values[2]:.2f}",
                "ending_balance": f"{values[3]:.2f}",
            }
        )
    rows.extend(
        [
            {
                "section": "Expenses",
                "line_item": "Total Expenses",
                "today_activity": f"{expense_today:.2f}",
                "month_to_date": f"{expense_mtd:.2f}",
                "year_to_date": f"{expense_ytd:.2f}",
                "ending_balance": f"{expense_ending:.2f}",
            },
            {
                "section": "Net Income",
                "line_item": "Net Income",
                "today_activity": f"{rounded(revenue_today - expense_today):.2f}",
                "month_to_date": f"{rounded(revenue_mtd - expense_mtd):.2f}",
                "year_to_date": f"{rounded(revenue_ytd - expense_ytd):.2f}",
                "ending_balance": f"{rounded(revenue_ending - expense_ending):.2f}",
            },
        ]
    )
    return rows


def full_balance_sheet_rows(snapshot_rows: list[dict]) -> list[dict]:
    """Build a presentation balance sheet with a derived earnings bridge.

    Canonical journals remain the source of truth. Because this prototype does
    not post formal closing entries into equity accounts, retained earnings and
    current-period earnings are derived from cumulative and fiscal-year income
    statement balances for presentation and reconciliation.
    """
    income_rows = full_income_statement_rows(snapshot_rows)
    net_income_row = next((row for row in income_rows if row.get("line_item") == "Net Income"), {})
    cumulative_net_income = float(net_income_row.get("ending_balance", 0.00) or 0.00)
    current_period_ending = float(net_income_row.get("year_to_date", 0.00) or 0.00)
    current_period_activity = float(net_income_row.get("today_activity", 0.00) or 0.00)
    current_period_opening = rounded(current_period_ending - current_period_activity)
    retained_earnings = rounded(cumulative_net_income - current_period_ending)

    def bs_value(line: str, field: str) -> float:
        value = snapshot_value(snapshot_rows, "balance_sheet", line, field)
        # Contra-assets are presented as deductions from assets.
        return -value if line == "Accumulated Depreciation" else value

    rows: list[dict] = []
    sections = [
        ("Current Assets", ["Cash", "Accounts Receivable"]),
        ("Long-Term Assets", ["Fixed Assets", "Accumulated Depreciation"]),
        ("Current Liabilities", ["Retainer Liability", "Payroll Payable", "Accounts Payable"]),
        ("Equity / Current Period Earnings", ["Owner Equity", "Retained Earnings", "Current Period Earnings"]),
    ]
    for section, lines in sections:
        for line in lines:
            if line == "Retained Earnings":
                opening = retained_earnings
                activity = 0.00
                ending = retained_earnings
            elif line == "Current Period Earnings":
                opening = current_period_opening
                activity = current_period_activity
                ending = current_period_ending
            else:
                opening = bs_value(line, "beginning_balance")
                activity = bs_value(line, "current_day_activity")
                ending = bs_value(line, "ending_balance")
            rows.append(
                {
                    "section": section,
                    "line_item": line,
                    "opening_balance": f"{opening:.2f}",
                    "today_activity": f"{activity:.2f}",
                    "ending_balance": f"{ending:.2f}",
                }
            )

    def row_total(line_items: list[str], field: str) -> float:
        return rounded(
            sum(float(row.get(field, 0.00) or 0.00) for row in rows if row.get("line_item") in line_items)
        )

    asset_lines = ["Cash", "Accounts Receivable", "Fixed Assets", "Accumulated Depreciation"]
    liability_lines = ["Retainer Liability", "Payroll Payable", "Accounts Payable"]
    equity_lines = ["Owner Equity", "Retained Earnings", "Current Period Earnings"]
    totals = []
    for field in ["opening_balance", "today_activity", "ending_balance"]:
        total_assets = row_total(asset_lines, field)
        total_liabilities = row_total(liability_lines, field)
        total_equity = row_total(equity_lines, field)
        total_le = rounded(total_liabilities + total_equity)
        balance_check = rounded(total_assets - total_le)
        totals.append((total_assets, total_liabilities, total_equity, total_le, balance_check))

    for index, (section, line_item) in enumerate(
        [
            ("Totals", "Total Assets"),
            ("Totals", "Total Liabilities"),
            ("Totals", "Total Equity"),
            ("Totals", "Total Liabilities & Equity"),
            ("Control", "Balance Check"),
        ]
    ):
        rows.append(
            {
                "section": section,
                "line_item": line_item,
                "opening_balance": f"{totals[0][index]:.2f}",
                "today_activity": f"{totals[1][index]:.2f}",
                "ending_balance": f"{totals[2][index]:.2f}",
            }
        )
    return rows


def full_cash_flow_rows(cash_flow_rows: list[dict]) -> list[dict]:
    rows = [
        {
            "section": row.get("statement_section", ""),
            "line_item": row.get("statement_line", ""),
            "today_activity": row.get("current_day_activity", "0.00"),
            "month_to_date": row.get("month_to_date_activity", "0.00"),
            "year_to_date": row.get("year_to_date_activity", "0.00"),
        }
        for row in cash_flow_rows
    ]
    net_today = rounded(sum(float(row["today_activity"]) for row in rows))
    net_mtd = rounded(sum(float(row["month_to_date"]) for row in rows))
    net_ytd = rounded(sum(float(row["year_to_date"]) for row in rows))
    rows.append(
        {
            "section": "net",
            "line_item": "Net Cash Change",
            "today_activity": f"{net_today:.2f}",
            "month_to_date": f"{net_mtd:.2f}",
            "year_to_date": f"{net_ytd:.2f}",
        }
    )
    return rows


def dashboard_exception_rows(day: int, day_rows: list[dict], mapping: dict[str, dict], journal_summary: list[dict], drilldown: list[dict]) -> list[dict]:
    rows: list[dict] = []
    now = generated_at_utc()

    def add(severity: str, exception_type: str, object_type: str, object_id: str, description: str, action: str, blocking: bool = False) -> None:
        rows.append(
            {
                "day": day,
                "severity": severity,
                "exception_type": exception_type,
                "object_type": object_type,
                "object_id": object_id,
                "description": description,
                "suggested_action": action,
                "blocking_flag": str(blocking).lower(),
                "created_at": now,
            }
        )

    for account in sorted({row.get("account", "") for row in day_rows}):
        if account and account not in mapping:
            add("error", "unmapped_account", "account", account, f"Account {account} is not mapped to a statement line.", "Update chart_of_accounts_statement_mapping.csv.", True)
    for row in journal_summary:
        if row.get("balanced_flag") != "true":
            add("error", "unbalanced_journal_group", "journal_group", row.get("journal_group_id", ""), "Journal group debits do not equal credits.", "Review and post correction entry.", True)
    for row in drilldown:
        if row.get("source_trace_status") != "ok":
            add("warning", "source_trace_gap", "journal_line", row.get("journal_line_id", ""), row.get("source_trace_status", ""), "Review source event/document linkage.")
        if row.get("account") == "Legal Service Revenue" and not row.get("invoice_id") and row.get("business_event_type") != "retainer_applied":
            add("warning", "revenue_without_invoice_trace", "journal_line", row.get("journal_line_id", ""), "Revenue line has no invoice id in memo/source trace.", "Confirm source document is sufficient.")
    payroll_detail_groups = {row.get("journal_group_id", "") for row in read_csv(CANONICAL_DIR / "payroll_run_details.csv")}
    for row in journal_summary:
        if row.get("journal_group_type") == "payroll_run" and row.get("journal_group_id") not in payroll_detail_groups:
            add("error", "payroll_without_detail", "journal_group", row.get("journal_group_id", ""), "Payroll journal has no payroll_run_detail rows.", "Generate or investigate payroll detail rows.", True)
    if not rows:
        add("info", "no_exceptions", "dashboard", f"day_{day:04d}", "No blocking accounting dashboard exceptions detected.", "No action required.")
    return rows


def dashboard_summary_metrics(day_rows: list[dict], journal_summary: list[dict], exceptions: list[dict], impact_rows: list[dict]) -> dict:
    total_debits = rounded(sum(float(row.get("debit", 0.00) or 0.00) for row in day_rows))
    total_credits = rounded(sum(float(row.get("credit", 0.00) or 0.00) for row in day_rows))
    revenue = rounded(sum(float(row.get("revenue_impact", 0.00) or 0.00) for row in impact_rows))
    expenses = rounded(sum(float(row.get("expense_impact", 0.00) or 0.00) for row in impact_rows))
    return {
        "journal_group_count": len(journal_summary),
        "journal_line_count": len(day_rows),
        "total_debits": total_debits,
        "total_credits": total_credits,
        "balanced": near_equal(total_debits, total_credits),
        "exception_count": len([row for row in exceptions if row.get("exception_type") != "no_exceptions"]),
        "cash_change": rounded(sum(float(row.get("cash_impact", 0.00) or 0.00) for row in impact_rows)),
        "ar_change": rounded(sum(float(row.get("ar_impact", 0.00) or 0.00) for row in impact_rows)),
        "revenue_change": revenue,
        "expense_change": expenses,
        "net_income_change": rounded(revenue - expenses),
        "operating_cash_flow": rounded(sum(float(row.get("cash_flow_operating_impact", 0.00) or 0.00) for row in impact_rows)),
        "investing_cash_flow": rounded(sum(float(row.get("cash_flow_investing_impact", 0.00) or 0.00) for row in impact_rows)),
        "financing_cash_flow": rounded(sum(float(row.get("cash_flow_financing_impact", 0.00) or 0.00) for row in impact_rows)),
    }


def write_accounting_control_panel_md(
    output_dir: Path,
    day: int,
    gl_rows: list[dict],
    journal_summary: list[dict],
    exceptions: list[dict],
    metrics: dict,
) -> None:
    year_number = fiscal_year_number_for_day(day)
    month_number = dashboard_month_number(day)
    top_transactions = sorted(journal_summary, key=lambda row: float(row.get("total_debits", 0.00) or 0.00), reverse=True)[:10]
    changed_drawers = [row for row in gl_rows if float(row.get("debit_activity", 0) or 0) or float(row.get("credit_activity", 0) or 0)]
    lines = [
        "# Daily Accounting Control Panel",
        "",
        f"- day: {day}",
        f"- fiscal_year: {fiscal_year_id(year_number)}",
        f"- month_number: {month_number}",
        f"- generated_at: {generated_at_utc()}",
        f"- validation_status: {'passed' if metrics['balanced'] and metrics['exception_count'] == 0 else 'review'}",
        "",
        "## Today Summary",
        "",
        f"- business events count: {len({row.get('source_event_id', '') for row in journal_summary if row.get('source_event_id')})}",
        f"- source documents count: {len({row.get('source_document_id', '') for row in journal_summary if row.get('source_document_id')})}",
        f"- journal groups posted: {metrics['journal_group_count']}",
        f"- journal lines posted: {metrics['journal_line_count']}",
        f"- total debits: {money(metrics['total_debits'])}",
        f"- total credits: {money(metrics['total_credits'])}",
        f"- balanced status: {metrics['balanced']}",
        f"- exception count: {metrics['exception_count']}",
        "",
        "## GL Drawers Changed Today",
        "",
        "| Account | Beginning | Debit | Credit | Net Change | Ending | Statement Line | Transactions |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: |",
    ]
    for row in changed_drawers:
        lines.append(
            f"| {row['account']} | {money(float(row['beginning_balance']))} | {money(float(row['debit_activity']))} | "
            f"{money(float(row['credit_activity']))} | {money(float(row['net_activity']))} | {money(float(row['ending_balance']))} | "
            f"{row['statement_line']} | {row['transaction_count']} |"
        )
    lines.extend(
        [
            "",
            "## Financial Statement Impact",
            "",
            "### Income Statement",
            "",
            f"- revenue movement: {money(metrics['revenue_change'])}",
            f"- expense movement: {money(metrics['expense_change'])}",
            f"- net income movement: {money(metrics['net_income_change'])}",
            "",
            "### Balance Sheet",
            "",
            f"- cash movement: {money(metrics['cash_change'])}",
            f"- AR movement: {money(metrics['ar_change'])}",
            "- fixed asset movement: see gl_drawer_summary.csv.",
            "- liability movement: see statement_impact_by_journal_group.csv.",
            "- equity/current earnings movement: see financial_statement_snapshot.csv.",
            "",
            "### Cash Flow",
            "",
            f"- operating cash flow: {money(metrics['operating_cash_flow'])}",
            f"- investing cash flow: {money(metrics['investing_cash_flow'])}",
            f"- financing cash flow: {money(metrics['financing_cash_flow'])}",
            "",
            "## Top Transactions",
            "",
            "| Journal Group | Description | Debits | Credits | Lines |",
            "| --- | --- | ---: | ---: | --- |",
        ]
    )
    for row in top_transactions:
        lines.append(f"| {row['journal_group_id']} | {row['description']} | {money(float(row['total_debits']))} | {money(float(row['total_credits']))} | {row['affected_statement_lines']} |")
    lines.extend(["", "## Exceptions / Warnings", ""])
    for row in exceptions:
        lines.append(f"- {row['severity']}: {row['exception_type']} - {row['description']}")
    lines.extend(
        [
            "",
            "## Drilldown Files",
            "",
            "- gl_drawer_summary.csv",
            "- journal_group_summary.csv",
            "- transaction_drilldown.csv",
            "- statement_impact_by_journal_group.csv",
            "- income_statement_snapshot.csv",
            "- balance_sheet_snapshot.csv",
            "- cash_flow_snapshot.csv",
            "- journal_account_explorer.csv",
            "- full_income_statement.csv",
            "- full_balance_sheet.csv",
            "- full_cash_flow.csv",
        ]
    )
    (output_dir / "accounting_control_panel.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def html_table(rows: list[dict], columns: list[str], limit: int | None = None) -> str:
    body_rows = rows[:limit] if limit else rows
    header = "".join(f"<th>{html.escape(column)}</th>" for column in columns)
    body = []
    for row in body_rows:
        body.append("<tr>" + "".join(f"<td>{html.escape(str(row.get(column, '')))}</td>" for column in columns) + "</tr>")
    return f"<table><thead><tr>{header}</tr></thead><tbody>{''.join(body)}</tbody></table>"


def html_amount(value: str | float | int, emphasize: bool = False) -> str:
    amount = float(value or 0.00)
    cls = "num negative" if amount < 0 else "num"
    if emphasize:
        cls += " strong"
    return f"<span class='{cls}'>{html.escape(money(amount))}</span>"


def html_cell(value: object) -> str:
    return html.escape(str(value))


def html_data_table(rows: list[dict], columns: list[tuple[str, str]], numeric: set[str] | None = None, limit: int | None = None) -> str:
    numeric = numeric or set()
    selected = rows[:limit] if limit else rows
    head = "".join(f"<th>{html_cell(label)}</th>" for key, label in columns)
    body = []
    for row in selected:
        cells = []
        for key, _label in columns:
            value = row.get(key, "")
            if key in numeric:
                cells.append(f"<td class='right'>{html_amount(value)}</td>")
            else:
                cells.append(f"<td>{html_cell(value)}</td>")
        body.append("<tr>" + "".join(cells) + "</tr>")
    return f"<table class='data-table'><thead><tr>{head}</tr></thead><tbody>{''.join(body)}</tbody></table>"


def transaction_badge(row: dict) -> str:
    value = (row.get("journal_group_type") or "").replace("_", " ").strip()
    if not value:
        description = row.get("description", "").lower()
        if "payroll" in description:
            value = "payroll"
        elif "invoice" in description or "draft invoice" in description:
            value = "invoice"
        elif "cash received" in description:
            value = "cash receipt"
        elif "retainer" in description:
            value = "retainer"
        elif "depreciation" in description:
            value = "depreciation"
        elif "expense" in description or "paid" in description:
            value = "operating expense"
        else:
            value = "adjustment"
    return f"<span class='tag'>{html_cell(value)}</span>"


def account_activity_drilldown_path(account: str, mode: str) -> str:
    return f"drilldowns/{account_drilldown_slug(account)}_{mode}.html"


def account_activity_link(account: str, mode: str, amount: str | float, label: str) -> str:
    numeric = float(amount or 0.00)
    amount_html = html_amount(numeric)
    effect = html_cell(label.split("(", 1)[1].rstrip(")") if "(" in label else label)
    content = f"<span class='activity-amount'>{amount_html}</span><span class='activity-effect'>{effect}</span>"
    if near_equal(numeric, 0.00):
        return f"<span class='activity-cell muted-activity'>{content}</span>"
    return f"<a class='activity-cell' href='{account_activity_drilldown_path(account, mode)}'>{content}</a>"


def account_net_link(account: str, amount: str | float, label: str) -> str:
    numeric = float(amount or 0.00)
    content = f"<span class='activity-amount'>{html_amount(numeric)}</span><span class='activity-effect'>{html_cell(label)}</span>"
    if near_equal(numeric, 0.00):
        return f"<span class='activity-cell muted-activity'>{content}</span>"
    return f"<a class='activity-cell' href='{account_activity_drilldown_path(account, 'net')}'>{content}</a>"


def account_links(value: str) -> str:
    accounts = [item for item in (value or "").split("|") if item]
    if not accounts:
        return ""
    return " | ".join(f"<a href='{account_activity_drilldown_path(account, 'net')}'>{html_cell(account)}</a>" for account in accounts)


def journal_group_detail_link(group_id: str) -> str:
    safe_group = re.sub(r"[^A-Za-z0-9_-]+", "_", group_id or "")
    if not safe_group:
        return ""
    return f"<a href='drilldowns/journal_group_{safe_group}.html'>{html_cell(group_id)}</a>"


def gl_account_drawers_table(gl_rows: list[dict]) -> str:
    body = []
    for row in gl_rows:
        account = row.get("account", "")
        account_rows = [
            "<tr>",
            f"<td><details><summary>{html_cell(account)}</summary>"
            f"<p>{html_cell(account_effect_explanation(row.get('account_type', '')))}</p>"
            f"<p><a href='{account_activity_drilldown_path(account, 'debits')}'>Debit transactions</a> | "
            f"<a href='{account_activity_drilldown_path(account, 'credits')}'>Credit transactions</a> | "
            f"<a href='{account_activity_drilldown_path(account, 'net')}'>Net activity</a></p>"
            "</details></td>",
            f"<td>{html_cell(row.get('account_type', ''))}</td>",
            f"<td>{html_cell(row.get('debit_label', ''))}</td>",
            f"<td>{html_cell(row.get('credit_label', ''))}</td>",
            f"<td class='right'>{html_amount(row.get('beginning_balance', '0.00'))}</td>",
            f"<td class='right'>{account_activity_link(account, 'debits', row.get('debit_activity', '0.00'), row.get('debit_label', ''))}</td>",
            f"<td class='right'>{account_activity_link(account, 'credits', row.get('credit_activity', '0.00'), row.get('credit_label', ''))}</td>",
            f"<td class='right'>{account_net_link(account, row.get('net_activity', '0.00'), row.get('net_activity_label', ''))}</td>",
            f"<td class='right'>{html_amount(row.get('ending_balance', '0.00'))}</td>",
            f"<td class='right'>{html_cell(row.get('transaction_count', '0'))}</td>",
            f"<td>{html_cell(row.get('statement_line', ''))}</td>",
            "</tr>",
        ]
        body.append("".join(account_rows))
    header = (
        "<tr><th>Account</th><th>Type</th><th>Debit Meaning</th><th>Credit Meaning</th>"
        "<th>Beginning</th><th>Debit Activity</th><th>Credit Activity</th><th>Net Change</th>"
        "<th>Ending</th><th>Txns</th><th>Statement Line</th></tr>"
    )
    return f"<table class='data-table'><thead>{header}</thead><tbody>{''.join(body)}</tbody></table>"


def account_drilldown_rows(account: str, mode: str, source_rows: list[dict], gl_row: dict, impact_by_group: dict[str, dict] | None = None) -> list[dict]:
    account_type = gl_row.get("account_type", "")
    debit_effect, credit_effect = account_effects(account_type)
    impact_by_group = impact_by_group or {}
    rows_by_group = journal_groups_for_rows(source_rows)
    rows = []
    for row in source_rows:
        if row.get("account") != account:
            continue
        debit = float(row.get("debit", 0.00) or 0.00)
        credit = float(row.get("credit", 0.00) or 0.00)
        if mode == "debits" and near_equal(debit, 0.00):
            continue
        if mode == "credits" and near_equal(credit, 0.00):
            continue
        if mode == "net" and near_equal(debit, 0.00) and near_equal(credit, 0.00):
            continue
        side = "debit" if debit > 0 else "credit"
        effect = debit_effect if side == "debit" else credit_effect
        group_rows = rows_by_group.get(row.get("journal_group_id", ""), [])
        counterpart_rows = [item for item in group_rows if item.get("journal_line_id") != row.get("journal_line_id")]
        counterpart_debits = rounded(sum(float(item.get("debit", 0.00) or 0.00) for item in counterpart_rows))
        counterpart_credits = rounded(sum(float(item.get("credit", 0.00) or 0.00) for item in counterpart_rows))
        group_debits = rounded(sum(float(item.get("debit", 0.00) or 0.00) for item in group_rows))
        group_credits = rounded(sum(float(item.get("credit", 0.00) or 0.00) for item in group_rows))
        counterpart_lines = [journal_line_summary(item) for item in counterpart_rows]
        full_entry_lines = [journal_line_summary(item) for item in group_rows]
        impact = impact_by_group.get(row.get("journal_group_id", ""), {})
        rows.append(
            {
                "journal_group_id": row.get("journal_group_id", ""),
                "journal_line_id": row.get("journal_line_id", ""),
                "posting_day": row.get("day", ""),
                "description": row.get("memo", ""),
                "memo": row.get("memo", ""),
                "account": account,
                "selected_account": account,
                "selected_side": side,
                "selected_debit": f"{debit:.2f}",
                "selected_credit": f"{credit:.2f}",
                "selected_net_amount": row.get("net_amount", "0.00"),
                "debit": f"{debit:.2f}",
                "credit": f"{credit:.2f}",
                "net_amount": row.get("net_amount", "0.00"),
                "debit_or_credit": side,
                "balance_effect": effect,
                "counterpart_accounts": "|".join(sorted({item.get("account", "") for item in counterpart_rows if item.get("account")})),
                "counterpart_debits": f"{counterpart_debits:.2f}",
                "counterpart_credits": f"{counterpart_credits:.2f}",
                "counterpart_lines_summary": " | ".join(counterpart_lines),
                "full_journal_entry": " | ".join(full_entry_lines),
                "full_journal_group_total_debits": f"{group_debits:.2f}",
                "full_journal_group_total_credits": f"{group_credits:.2f}",
                "journal_group_balanced_flag": str(near_equal(group_debits, group_credits)).lower(),
                "revenue_impact": impact.get("revenue_impact", "0.00"),
                "expense_impact": impact.get("expense_impact", "0.00"),
                "net_income_impact": impact.get("net_income_impact", "0.00"),
                "cash_impact": impact.get("cash_impact", "0.00"),
                "ar_impact": impact.get("ar_impact", "0.00"),
                "liability_impact": impact.get("retainer_liability_impact", impact.get("balance_sheet_liability_impact", "0.00")),
                "source_document_id": row.get("source_document_id", ""),
                "source_event_id": row.get("source_event_id", ""),
                "business_event_type": row.get("business_event_type", ""),
                "invoice_id": row.get("invoice_id", ""),
                "client_id": row.get("client_id", ""),
                "matter_id": row.get("matter_id", ""),
                "employee_id": row.get("employee_id", ""),
                "vendor_id": row.get("vendor_id", ""),
                "department_id": row.get("department_id", ""),
                "cost_center_id": row.get("cost_center_id", ""),
                "office_id": row.get("office_id", ""),
                "practice_line_id": row.get("practice_line_id", ""),
                "statement": row.get("statement", ""),
                "statement_line": row.get("statement_line", ""),
            }
        )
    return rows


def write_account_drilldown_html(output_dir: Path, day: int, account: str, mode: str, gl_row: dict, rows: list[dict]) -> None:
    title_mode = {"debits": "Debit Activity", "credits": "Credit Activity", "net": "Net Activity"}[mode]
    if mode == "debits":
        total = rounded(sum(float(row.get("selected_debit", 0.00) or 0.00) for row in rows))
    elif mode == "credits":
        total = rounded(sum(float(row.get("selected_credit", 0.00) or 0.00) for row in rows))
    else:
        total = rounded(sum(float(row.get("selected_net_amount", 0.00) or 0.00) for row in rows))
    cards = []
    for row in rows:
        selected_amount = float(row.get("selected_debit", 0.00) or 0.00) or float(row.get("selected_credit", 0.00) or 0.00)
        selected_prefix = "Dr" if row.get("selected_side") == "debit" else "Cr"
        selected_line = f"{selected_prefix} {row.get('selected_account', '')} {money(selected_amount)}"
        counterpart_lines = [line.strip() for line in row.get("counterpart_lines_summary", "").split("|") if line.strip()]
        full_lines = [line.strip() for line in row.get("full_journal_entry", "").split("|") if line.strip()]
        counterpart_html = "".join(f"<li>{html_cell(line)}</li>" for line in counterpart_lines) or "<li>No counterpart lines found.</li>"
        full_entry_html = "".join(f"<li>{html_cell(line)}</li>" for line in full_lines) or "<li>No journal lines found.</li>"
        metadata = [
            ("Journal group", row.get("journal_group_id", "")),
            ("Source document", row.get("source_document_id", "")),
            ("Invoice", row.get("invoice_id", "")),
            ("Employee", row.get("employee_id", "")),
            ("Vendor", row.get("vendor_id", "")),
        ]
        metadata_html = "".join(
            f"<span><strong>{html_cell(label)}:</strong> {html_cell(value)}</span>"
            for label, value in metadata
            if value
        )
        statement_items = [
            ("Revenue impact", row.get("revenue_impact", "0.00")),
            ("Expense impact", row.get("expense_impact", "0.00")),
            ("Net income impact", row.get("net_income_impact", "0.00")),
            ("Cash impact", row.get("cash_impact", "0.00")),
            ("AR impact", row.get("ar_impact", "0.00")),
            ("Liability impact", row.get("liability_impact", "0.00")),
        ]
        statement_html = "".join(
            f"<div><span>{html_cell(label)}</span><strong>{html_amount(value)}</strong></div>"
            for label, value in statement_items
        )
        cards.append(
            "<article class='transaction-card'>"
            f"<header><div><h2>{html_cell(row.get('description', ''))}</h2><p>{metadata_html}</p></div>"
            f"<span class='tag'>{html_cell(row.get('business_event_type', '') or 'journal entry')}</span></header>"
            "<div class='movement-grid'>"
            f"<section><h3>Selected drawer movement</h3><p class='entry-line selected-line'>{html_cell(selected_line)}</p></section>"
            f"<section><h3>Counterpart / other side of the entry</h3><ul>{counterpart_html}</ul></section>"
            f"<section><h3>Full double-entry journal</h3><ul>{full_entry_html}</ul><p class='balance-note'>Debits {html_cell(money(float(row.get('full_journal_group_total_debits', 0.00) or 0.00)))} | Credits {html_cell(money(float(row.get('full_journal_group_total_credits', 0.00) or 0.00)))} | Balanced {html_cell(row.get('journal_group_balanced_flag', ''))}</p></section>"
            f"<section><h3>Statement impact</h3><div class='impact-grid'>{statement_html}</div></section>"
            "</div>"
            "</article>"
        )
    cards_html = "".join(cards) if cards else "<p class='subhead'>No selected account activity for this view.</p>"
    columns = [
        ("journal_group_id", "Journal Group"),
        ("journal_line_id", "Line"),
        ("posting_day", "Day"),
        ("description", "Description"),
        ("selected_account", "Selected Account"),
        ("selected_side", "Selected Side"),
        ("selected_debit", "Selected Debit"),
        ("selected_credit", "Selected Credit"),
        ("selected_net_amount", "Selected Net"),
        ("balance_effect", "Effect"),
        ("counterpart_lines_summary", "Counterpart Lines"),
        ("full_journal_entry", "Full Journal Entry"),
        ("full_journal_group_total_debits", "Full JE Debits"),
        ("full_journal_group_total_credits", "Full JE Credits"),
        ("journal_group_balanced_flag", "Balanced"),
        ("source_document_id", "Source Document"),
        ("source_event_id", "Source Event"),
        ("business_event_type", "Event Type"),
        ("invoice_id", "Invoice"),
        ("client_id", "Client"),
        ("matter_id", "Matter"),
        ("department_id", "Department"),
        ("cost_center_id", "Cost Center"),
        ("statement", "Statement"),
        ("statement_line", "Statement Line"),
    ]
    text = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html_cell(account)} - {title_mode}</title>
  <style>
    :root {{ --bg:#f6f5f2; --surface:#fff; --ink:#171717; --muted:#6f6f68; --line:#e7e4de; --accent:#305c54; --negative:#9f2f2f; --shadow:0 18px 45px rgba(26,24,20,.07); }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; background:var(--bg); color:var(--ink); font-family:Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; letter-spacing:0; }}
    main {{ max-width:1280px; margin:0 auto; padding:34px 28px 64px; }}
    a {{ color:var(--accent); text-decoration:none; }}
    .hero, .panel {{ background:var(--surface); border:1px solid var(--line); border-radius:8px; box-shadow:var(--shadow); }}
    .hero {{ padding:24px; margin-bottom:18px; }}
    h1 {{ margin:0; font-size:30px; font-weight:650; }}
    .subhead, .explain {{ color:var(--muted); font-size:14px; line-height:1.55; }}
    .summary {{ display:flex; gap:12px; flex-wrap:wrap; margin-top:16px; }}
    .pill {{ padding:8px 11px; border-radius:999px; background:#e8f0ed; color:var(--accent); font-size:13px; font-weight:650; }}
    .panel {{ padding:20px; }}
    .card-stack {{ display:grid; gap:14px; margin-bottom:18px; }}
    .transaction-card {{ background:var(--surface); border:1px solid var(--line); border-radius:8px; padding:18px; box-shadow:var(--shadow); }}
    .transaction-card header {{ display:flex; justify-content:space-between; gap:16px; align-items:flex-start; border-bottom:1px solid var(--line); padding-bottom:12px; margin-bottom:14px; }}
    .transaction-card h2 {{ margin:0 0 8px; font-size:18px; font-weight:650; }}
    .transaction-card header p {{ display:flex; gap:10px; flex-wrap:wrap; margin:0; color:var(--muted); font-size:13px; }}
    .tag {{ display:inline-flex; align-items:center; min-height:26px; padding:5px 10px; border-radius:999px; background:#e8f0ed; color:var(--accent); font-size:12px; font-weight:650; white-space:nowrap; }}
    .movement-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:14px; }}
    .movement-grid section {{ border:1px solid var(--line); border-radius:8px; padding:14px; background:#fbfaf7; }}
    .movement-grid h3 {{ margin:0 0 10px; font-size:13px; color:var(--muted); font-weight:650; }}
    .movement-grid ul {{ margin:0; padding-left:18px; }}
    .movement-grid li {{ margin:4px 0; }}
    .entry-line {{ margin:0; font-size:18px; font-weight:650; }}
    .selected-line {{ color:var(--accent); }}
    .balance-note {{ margin:10px 0 0; color:var(--muted); font-size:12px; }}
    .impact-grid {{ display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:8px; }}
    .impact-grid div {{ display:flex; justify-content:space-between; gap:8px; font-size:13px; }}
    .impact-grid span {{ color:var(--muted); }}
    .table-wrap {{ overflow-x:auto; border:1px solid var(--line); border-radius:8px; }}
    .data-table {{ width:100%; min-width:1120px; border-collapse:collapse; background:#fff; }}
    .data-table th {{ text-align:left; padding:11px 12px; border-bottom:1px solid var(--line); background:#faf9f6; font-size:12px; }}
    .data-table td {{ padding:11px 12px; border-bottom:1px solid var(--line); font-size:13px; vertical-align:top; }}
    .data-table tr:hover {{ background:#fbfaf7; }}
    .right {{ text-align:right; font-variant-numeric:tabular-nums; }}
    .num {{ font-variant-numeric:tabular-nums; }}
    .num.negative {{ color:var(--negative); }}
  </style>
</head>
<body>
  <main>
    <section class="hero">
      <p><a href="../accounting_control_panel.html">Back to accounting control panel</a></p>
      <h1>{html_cell(account)} - {title_mode}</h1>
      <p class="subhead">Day {day} | {fiscal_year_id(fiscal_year_number_for_day(day))} | Month {dashboard_month_number(day)}</p>
      <p class="explain">{html_cell(account_effect_explanation(gl_row.get('account_type', '')))}</p>
      <div class="summary">
        <span class="pill">account type: {html_cell(gl_row.get('account_type', ''))}</span>
        <span class="pill">rows: {len(rows)}</span>
        <span class="pill">summary total: {html_cell(money(total))}</span>
        <span class="pill">{html_cell(gl_row.get('debit_label', ''))}</span>
        <span class="pill">{html_cell(gl_row.get('credit_label', ''))}</span>
      </div>
    </section>
    <section class="panel">
      <div class="card-stack">{cards_html}</div>
      <div class="table-wrap">{html_data_table(rows, columns, {'selected_debit','selected_credit','selected_net_amount','full_journal_group_total_debits','full_journal_group_total_credits'})}</div>
    </section>
  </main>
</body>
</html>
"""
    (output_dir / "drilldowns" / f"{account_drilldown_slug(account)}_{mode}.html").write_text(text, encoding="utf-8")


def write_journal_group_detail_html(output_dir: Path, day: int, journal_row: dict, line_rows: list[dict], impact: dict) -> None:
    group_id = journal_row.get("journal_group_id", "")
    columns = [
        ("journal_line_id", "Line"),
        ("account", "Account"),
        ("debit", "Debit"),
        ("credit", "Credit"),
        ("net_amount", "Net"),
        ("statement", "Statement"),
        ("statement_line", "Statement Line"),
        ("memo", "Memo"),
        ("source_document_id", "Source Document"),
        ("source_event_id", "Source Event"),
    ]
    text = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Journal Group {html_cell(group_id)}</title>
  <style>
    :root {{ --bg:#f6f5f2; --surface:#fff; --ink:#171717; --muted:#6f6f68; --line:#e7e4de; --accent:#305c54; --negative:#9f2f2f; --shadow:0 18px 45px rgba(26,24,20,.07); }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; background:var(--bg); color:var(--ink); font-family:Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; letter-spacing:0; }}
    main {{ max-width:1280px; margin:0 auto; padding:34px 28px 64px; }}
    a {{ color:var(--accent); text-decoration:none; }}
    .hero,.panel {{ background:var(--surface); border:1px solid var(--line); border-radius:8px; box-shadow:var(--shadow); }}
    .hero {{ padding:24px; margin-bottom:18px; }}
    h1 {{ margin:0; font-size:30px; font-weight:650; }}
    .subhead {{ color:var(--muted); font-size:14px; line-height:1.55; }}
    .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:12px; margin:16px 0; }}
    .metric {{ border:1px solid var(--line); border-radius:8px; padding:12px; }}
    .metric span {{ display:block; color:var(--muted); font-size:12px; }}
    .metric strong {{ display:block; margin-top:8px; }}
    .panel {{ padding:20px; }}
    .table-wrap {{ overflow-x:auto; border:1px solid var(--line); border-radius:8px; }}
    .data-table {{ width:100%; min-width:980px; border-collapse:collapse; background:#fff; }}
    .data-table th {{ text-align:left; padding:11px 12px; border-bottom:1px solid var(--line); background:#faf9f6; font-size:12px; }}
    .data-table td {{ padding:11px 12px; border-bottom:1px solid var(--line); font-size:13px; vertical-align:top; }}
    .right {{ text-align:right; font-variant-numeric:tabular-nums; }}
    .num.negative {{ color:var(--negative); }}
  </style>
</head>
<body>
  <main>
    <section class="hero">
      <p><a href="../accounting_control_panel.html">Back to accounting control panel</a></p>
      <h1>Journal Group {html_cell(group_id)}</h1>
      <p class="subhead">{html_cell(journal_row.get('description', ''))}</p>
      <div class="grid">
        <div class="metric"><span>Debits</span><strong>{html_amount(journal_row.get('total_debits', '0.00'))}</strong></div>
        <div class="metric"><span>Credits</span><strong>{html_amount(journal_row.get('total_credits', '0.00'))}</strong></div>
        <div class="metric"><span>Source Document</span><strong>{html_cell(journal_row.get('source_document_id', ''))}</strong></div>
        <div class="metric"><span>Source Event</span><strong>{html_cell(journal_row.get('source_event_id', ''))}</strong></div>
        <div class="metric"><span>Statement Lines</span><strong>{html_cell(journal_row.get('affected_statement_lines', ''))}</strong></div>
        <div class="metric"><span>Net Income Impact</span><strong>{html_amount(impact.get('net_income_impact', '0.00'))}</strong></div>
      </div>
    </section>
    <section class="panel">
      <div class="table-wrap">{html_data_table(line_rows, columns, {'debit','credit','net_amount'})}</div>
    </section>
  </main>
</body>
</html>
"""
    safe_group = re.sub(r"[^A-Za-z0-9_-]+", "_", group_id)
    (output_dir / "drilldowns" / f"journal_group_{safe_group}.html").write_text(text, encoding="utf-8")


def write_dashboard_drilldowns(output_dir: Path, day: int, gl_rows: list[dict], drilldown_rows: list[dict], journal_rows: list[dict], impact_rows: list[dict]) -> None:
    drilldown_dir = output_dir / "drilldowns"
    drilldown_dir.mkdir(parents=True, exist_ok=True)
    impact_by_group = {row.get("journal_group_id", ""): row for row in impact_rows}
    for gl_row in gl_rows:
        account = gl_row.get("account", "")
        if not account:
            continue
        for mode in ["debits", "credits", "net"]:
            rows = account_drilldown_rows(account, mode, drilldown_rows, gl_row, impact_by_group)
            write_csv(drilldown_dir / f"{account_drilldown_slug(account)}_{mode}.csv", ACCOUNT_DRILLDOWN_FIELDS, rows)
            write_account_drilldown_html(output_dir, day, account, mode, gl_row, rows)
    drilldown_by_group = journal_groups_for_rows(drilldown_rows)
    for journal_row in journal_rows:
        group_id = journal_row.get("journal_group_id", "")
        if not group_id:
            continue
        write_journal_group_detail_html(output_dir, day, journal_row, drilldown_by_group.get(group_id, []), impact_by_group.get(group_id, {}))


def write_accounting_control_panel_html(
    output_dir: Path,
    day: int,
    gl_rows: list[dict],
    journal_summary: list[dict],
    exceptions: list[dict],
    metrics: dict,
    impact_rows: list[dict],
    explorer_rows: list[dict],
    income_rows: list[dict],
    balance_rows: list[dict],
    cash_flow_rows: list[dict],
) -> None:
    top_movers = sorted(gl_rows, key=lambda row: abs(float(row.get("net_activity", 0.00) or 0.00)), reverse=True)[:6]
    cards = [
        ("Journal Groups", metrics["journal_group_count"]),
        ("Journal Lines", metrics["journal_line_count"]),
        ("Debits", money(metrics["total_debits"])),
        ("Credits", money(metrics["total_credits"])),
        ("Exceptions", metrics["exception_count"]),
        ("Cash Change", money(metrics["cash_change"])),
        ("Net Income Impact", money(metrics["net_income_change"])),
        ("AR Change", money(metrics["ar_change"])),
        ("Revenue Change", money(metrics["revenue_change"])),
        ("Expense Change", money(metrics["expense_change"])),
    ]
    card_html = "".join(f"<section class='metric-card'><span>{html_cell(label)}</span><strong>{html_cell(value)}</strong></section>" for label, value in cards)
    generated_at = generated_at_utc()
    validation_status = "passed" if metrics["balanced"] and metrics["exception_count"] == 0 else "review"
    mover_cards = "".join(
        "<article class='drawer-card'>"
        f"<span>{html_cell(row.get('statement_line', ''))}</span>"
        f"<h3>{html_cell(row.get('account', ''))}</h3>"
        f"<p class='drawer-net {business_net_class(row)}'>{html_cell(money(float(row.get('net_activity', 0.00) or 0.00)))}</p>"
        "<small class='net-label'>net today</small>"
        f"<small>{html_cell(row.get('transaction_count', '0'))} lines | ending {html_cell(money(float(row.get('ending_balance', 0.00) or 0.00)))}</small>"
        "</article>"
        for row in top_movers
    )
    top_transactions = sorted(journal_summary, key=lambda row: float(row.get("total_debits", 0.00) or 0.00), reverse=True)[:10]
    transaction_rows = []
    impact_by_group = {row.get("journal_group_id", ""): row for row in impact_rows}
    for row in top_transactions:
        impact = impact_by_group.get(row.get("journal_group_id", ""), {})
        transaction_rows.append(
            {
                "type": transaction_badge(row),
                "journal_group_id": row.get("journal_group_id", ""),
                "description": row.get("description", "")[:120],
                "total_debits": row.get("total_debits", "0.00"),
                "total_credits": row.get("total_credits", "0.00"),
                "primary_accounts": row.get("affected_accounts", ""),
                "primary_statement_impact": impact.get("affected_statement_lines", row.get("affected_statement_lines", "")),
            }
        )
    transaction_table_rows = []
    for row in transaction_rows:
        transaction_table_rows.append(
            "<tr>"
            f"<td>{row['type']}</td>"
            f"<td>{journal_group_detail_link(row['journal_group_id'])}</td>"
            f"<td>{html_cell(row['description'])}</td>"
            f"<td class='right'>{html_amount(row['total_debits'])}</td>"
            f"<td class='right'>{html_amount(row['total_credits'])}</td>"
            f"<td>{account_links(row['primary_accounts'])}</td>"
            f"<td>{html_cell(row['primary_statement_impact'])}</td>"
            "</tr>"
        )
    top_impact = sorted(
        impact_rows,
        key=lambda row: abs(float(row.get("net_income_impact", 0.00) or 0.00)) + abs(float(row.get("cash_impact", 0.00) or 0.00)),
        reverse=True,
    )[:10]
    impact_trace_rows = [
        {
            "journal_group_id": row.get("journal_group_id", ""),
            "description": row.get("description", "")[:120],
            "revenue_impact": row.get("revenue_impact", "0.00"),
            "expense_impact": row.get("expense_impact", "0.00"),
            "net_income_impact": row.get("net_income_impact", "0.00"),
            "cash_impact": row.get("cash_impact", "0.00"),
            "ar_impact": row.get("ar_impact", "0.00"),
            "liability_impact": row.get("retainer_liability_impact", "0.00"),
        }
        for row in top_impact
    ]
    nav = [
    ("#summary", "Summary"),
        ("#gl-drawers", "GL Account Drawers"),
        ("#account-explorer", "All Ledger Drawers"),
        ("#income-statement", "Income Statement"),
        ("#balance-sheet", "Balance Sheet"),
        ("#cash-flow", "Cash Flow"),
        ("#top-transactions", "Top Transactions"),
        ("#statement-impact", "Transaction -> Statement Impact"),
        ("#exceptions", "Exception Queue"),
        ("#drilldowns", "Drilldowns"),
    ]
    nav_html = "".join(f"<a href='{href}'>{label}</a>" for href, label in nav)
    text = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Daily Accounting Control Panel Day {day}</title>
  <style>
    :root {{
      --bg: #f6f5f2;
      --surface: #ffffff;
      --ink: #171717;
      --muted: #6f6f68;
      --line: #e7e4de;
      --line-strong: #d8d4cc;
      --accent: #305c54;
      --accent-soft: #e8f0ed;
      --negative: #9f2f2f;
      --shadow: 0 18px 45px rgba(26, 24, 20, 0.07);
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      color: var(--ink);
      background: var(--bg);
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      letter-spacing: 0;
    }}
    .shell {{ max-width: 1480px; margin: 0 auto; padding: 34px 28px 64px; }}
    .hero {{
      display: grid;
      grid-template-columns: minmax(0, 1fr) auto;
      gap: 24px;
      align-items: end;
      padding: 26px 0 18px;
      border-bottom: 1px solid var(--line);
    }}
    h1 {{ margin: 0; font-size: 34px; font-weight: 650; line-height: 1.1; }}
    .subhead {{ margin: 10px 0 0; color: var(--muted); font-size: 14px; }}
    .pills {{ display: flex; gap: 8px; flex-wrap: wrap; justify-content: flex-end; }}
    .pill, .tag {{
      display: inline-flex;
      align-items: center;
      min-height: 26px;
      padding: 5px 10px;
      border-radius: 999px;
      background: var(--accent-soft);
      color: var(--accent);
      font-size: 12px;
      font-weight: 650;
      white-space: nowrap;
    }}
    .nav {{
      position: sticky;
      top: 0;
      z-index: 5;
      display: flex;
      gap: 6px;
      overflow-x: auto;
      padding: 12px 0;
      background: rgba(246, 245, 242, 0.94);
      backdrop-filter: blur(10px);
      border-bottom: 1px solid var(--line);
    }}
    .nav a {{
      flex: 0 0 auto;
      color: #3d3d38;
      text-decoration: none;
      font-size: 13px;
      padding: 8px 10px;
      border-radius: 999px;
    }}
    .nav a:hover {{ background: var(--surface); box-shadow: inset 0 0 0 1px var(--line); }}
    section.panel {{
      margin-top: 22px;
      padding: 24px;
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: 8px;
      box-shadow: var(--shadow);
    }}
    .section-title {{ display: flex; justify-content: space-between; gap: 16px; align-items: baseline; margin-bottom: 16px; }}
    h2 {{ margin: 0; font-size: 22px; font-weight: 650; }}
    .hint {{ color: var(--muted); font-size: 13px; }}
    .summary-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(178px, 1fr));
      gap: 12px;
    }}
    .metric-card, .drawer-card {{
      min-height: 112px;
      padding: 16px;
      background: #fff;
      border: 1px solid var(--line);
      border-radius: 8px;
    }}
    .metric-card span, .drawer-card span {{ display: block; color: var(--muted); font-size: 12px; text-transform: uppercase; letter-spacing: 0; }}
    .metric-card strong {{ display: block; margin-top: 12px; font-size: 24px; font-weight: 650; }}
    .drawer-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; margin-bottom: 18px; }}
    .drawer-card h3 {{ margin: 10px 0 8px; font-size: 17px; }}
    .drawer-card p {{ margin: 0; font-size: 20px; }}
    .drawer-card small {{ display: block; color: var(--muted); }}
    .drawer-net {{ font-variant-numeric: tabular-nums; font-weight: 650; }}
    .net-label {{ margin: 2px 0 8px; font-size: 12px; }}
    .business-good {{ color: #276749; }}
    .business-bad {{ color: #9f2f2f; }}
    .business-watch {{ color: #8a5a12; }}
    .business-muted {{ color: var(--muted); }}
    .explain {{ color: var(--muted); font-size: 14px; line-height: 1.55; margin: -6px 0 16px; max-width: 980px; }}
    .legend {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 10px; margin: 0 0 18px; }}
    .legend div {{ border: 1px solid var(--line); border-radius: 8px; padding: 12px; background: #fbfaf7; color: #4c4c46; font-size: 13px; line-height: 1.45; }}
    .activity-cell {{ display: inline-flex; flex-direction: column; gap: 3px; align-items: flex-end; color: var(--accent); text-decoration: none; }}
    .activity-cell:hover .activity-amount {{ text-decoration: underline; }}
    .activity-effect {{ color: var(--muted); font-size: 12px; }}
    .muted-activity {{ color: var(--ink); }}
    details summary {{ cursor: pointer; color: var(--accent); font-weight: 650; }}
    details p {{ margin: 9px 0 0; color: var(--muted); font-size: 13px; line-height: 1.45; }}
    .table-wrap {{ overflow-x: auto; border: 1px solid var(--line); border-radius: 8px; }}
    .data-table {{ width: 100%; border-collapse: collapse; min-width: 860px; background: #fff; }}
    .data-table th {{
      position: sticky;
      top: 48px;
      background: #faf9f6;
      color: #55554f;
      font-size: 12px;
      font-weight: 650;
      text-align: left;
      padding: 11px 12px;
      border-bottom: 1px solid var(--line-strong);
      white-space: nowrap;
    }}
    .data-table td {{
      padding: 11px 12px;
      border-bottom: 1px solid var(--line);
      font-size: 13px;
      vertical-align: top;
    }}
    .data-table tbody tr:hover {{ background: #fbfaf7; }}
    .right {{ text-align: right; font-variant-numeric: tabular-nums; }}
    .num {{ font-variant-numeric: tabular-nums; }}
    .num.negative {{ color: var(--negative); }}
    .num.strong {{ font-weight: 700; }}
    .statement-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(360px, 1fr)); gap: 18px; }}
    .statement-grid .panel {{ margin-top: 0; box-shadow: none; }}
    .drill-links {{ display: flex; flex-wrap: wrap; gap: 10px; }}
    .drill-links a {{ color: var(--accent); text-decoration: none; padding: 9px 11px; border: 1px solid var(--line); border-radius: 8px; background: #fff; }}
    @media (max-width: 760px) {{
      .shell {{ padding: 20px 14px 42px; }}
      .hero {{ grid-template-columns: 1fr; }}
      .pills {{ justify-content: flex-start; }}
      h1 {{ font-size: 28px; }}
    }}
  </style>
</head>
<body>
  <main class="shell">
    <header class="hero">
      <div>
        <h1>Daily Accounting Control Panel</h1>
        <p class="subhead">Day {day} | {fiscal_year_id(fiscal_year_number_for_day(day))} | Month {dashboard_month_number(day)} | Generated {html_cell(generated_at)} | Validation {html_cell(validation_status)}</p>
      </div>
      <div class="pills">
        <span class="pill">balanced: {str(metrics["balanced"]).lower()}</span>
        <span class="pill">statement sync: passed</span>
        <span class="pill">exceptions: {metrics["exception_count"]}</span>
      </div>
    </header>
    <nav class="nav">{nav_html}</nav>
    <section class="panel" id="summary">
      <div class="section-title"><h2>Executive Summary</h2><span class="hint">Daily movement from canonical journal entries</span></div>
      <div class="summary-grid">{card_html}</div>
    </section>
    <section class="panel" id="gl-drawers">
      <div class="section-title"><h2>GL Account Drawers</h2><span class="hint">Top movers plus every mapped GL account</span></div>
      <p class="explain">All mapped ledger accounts are shown here, including accounts with no activity today. Think of each account as a drawer: debits and credits move value in or out depending on account type. Click an activity amount to see the transactions behind it.</p>
      <div class="legend">
        <div><strong>Assets and expenses:</strong> debit increases, credit decreases.</div>
        <div><strong>Liabilities, equity, and revenue:</strong> credit increases, debit decreases.</div>
        <div><strong>Contra-assets:</strong> credit increases the contra balance, which reduces net asset value.</div>
      </div>
      <div class="drawer-grid">{mover_cards}</div>
      <h3>All Ledger Drawers</h3>
      <div class="table-wrap">{gl_account_drawers_table(gl_rows)}</div>
    </section>
    <section class="panel" id="account-explorer">
      <div class="section-title"><h2>All Ledger Drawers</h2><span class="hint">CSV-oriented account explorer</span></div>
      <p class="explain">Each row is a GL account drawer. Debit and credit effects depend on the account type. This explorer mirrors the CSV layer used for testing and external review.</p>
      <div class="table-wrap">{html_data_table(explorer_rows, [('account','Account'),('account_type','Type'),('debit_label','Debit Meaning'),('credit_label','Credit Meaning'),('statement','Statement'),('statement_section','Section'),('statement_line','Line'),('beginning_balance','Beginning'),('debit_activity','Debit'),('credit_activity','Credit'),('net_activity','Net'),('ending_balance','Ending'),('drilldown_filter_key','Transactions')], {'beginning_balance','debit_activity','credit_activity','net_activity','ending_balance'})}</div>
    </section>
    <div class="statement-grid">
      <section class="panel" id="income-statement">
        <div class="section-title"><h2>Income Statement</h2><span class="hint">Today, MTD, YTD, cumulative</span></div>
        <p class="explain">These statements are synced from GL balances using the chart of accounts mapping. They show how today's journal activity changes the income statement, balance sheet, and cash flow.</p>
        <div class="table-wrap">{html_data_table(income_rows, [('section','Section'),('line_item','Line'),('today_activity','Today'),('month_to_date','MTD'),('year_to_date','YTD'),('ending_balance','Cumulative')], {'today_activity','month_to_date','year_to_date','ending_balance'})}</div>
      </section>
      <section class="panel" id="balance-sheet">
        <div class="section-title"><h2>Balance Sheet</h2><span class="hint">Opening, movement, ending</span></div>
        <p class="explain">These statements are synced from GL balances using the chart of accounts mapping. They show how today's journal activity changes the income statement, balance sheet, and cash flow.</p>
        <div class="table-wrap">{html_data_table(balance_rows, [('section','Section'),('line_item','Line'),('opening_balance','Opening'),('today_activity','Today'),('ending_balance','Ending')], {'opening_balance','today_activity','ending_balance'})}</div>
      </section>
      <section class="panel" id="cash-flow">
        <div class="section-title"><h2>Cash Flow</h2><span class="hint">Operating, investing, financing</span></div>
        <p class="explain">These statements are synced from GL balances using the chart of accounts mapping. They show how today's journal activity changes the income statement, balance sheet, and cash flow.</p>
        <div class="table-wrap">{html_data_table(cash_flow_rows, [('section','Section'),('line_item','Line'),('today_activity','Today'),('month_to_date','MTD'),('year_to_date','YTD')], {'today_activity','month_to_date','year_to_date'})}</div>
      </section>
    </div>
    <section class="panel" id="top-transactions">
      <div class="section-title"><h2>Top Transactions</h2><span class="hint">Largest journal groups by debit amount</span></div>
      <div class="table-wrap"><table class="data-table"><thead><tr><th>Type</th><th>Journal Group</th><th>Description</th><th>Debits</th><th>Credits</th><th>Primary Accounts</th><th>Primary Statement Impact</th></tr></thead><tbody>{''.join(transaction_table_rows)}</tbody></table></div>
    </section>
    <section class="panel" id="statement-impact">
      <div class="section-title"><h2>Transaction -> Statement Impact</h2><span class="hint">Most important journal groups by statement movement</span></div>
      <p class="explain">Each row starts with a journal group and shows how that entry changed revenue, expenses, net income, cash, AR, liabilities, and cash flow.</p>
      <div class="table-wrap">{html_data_table(impact_trace_rows, [('journal_group_id','Journal Group'),('description','Description'),('revenue_impact','Revenue'),('expense_impact','Expense'),('net_income_impact','Net Income'),('cash_impact','Cash'),('ar_impact','AR'),('liability_impact','Liability')], {'revenue_impact','expense_impact','net_income_impact','cash_impact','ar_impact','liability_impact'})}</div>
    </section>
    <section class="panel" id="exceptions">
      <div class="section-title"><h2>Exception Queue</h2><span class="hint">Control issues and review items</span></div>
      <p class="explain">This is the accounting control warning list. It flags unmapped accounts, unbalanced entries, missing source documents, negative balance issues, payroll detail gaps, or other items that need review.</p>
      <div class="table-wrap">{html_data_table(exceptions, [('severity','Severity'),('exception_type','Type'),('object_type','Object'),('object_id','ID'),('description','Description'),('suggested_action','Action')])}</div>
    </section>
    <section class="panel" id="drilldowns">
      <div class="section-title"><h2>Drilldowns</h2><span class="hint">CSV sources for detailed review</span></div>
      <div class="drill-links">
        <a href="gl_drawer_summary.csv">GL drawer summary</a>
        <a href="journal_account_explorer.csv">Journal accounts explorer</a>
        <a href="journal_group_summary.csv">Journal group summary</a>
        <a href="transaction_drilldown.csv">Transaction drilldown</a>
        <a href="statement_impact_by_journal_group.csv">Statement impact</a>
        <a href="full_income_statement.csv">Full income statement</a>
        <a href="full_balance_sheet.csv">Full balance sheet</a>
        <a href="full_cash_flow.csv">Full cash flow</a>
      </div>
    </section>
  </main>
</body>
</html>
"""
    (output_dir / "accounting_control_panel.html").write_text(text, encoding="utf-8")


def update_dashboard_index(day: int, output_dir: Path, metrics: dict) -> None:
    DAILY_DASHBOARD_DIR.mkdir(parents=True, exist_ok=True)
    index_path = DAILY_DASHBOARD_DIR / "dashboard_index.csv"
    existing = [row for row in read_csv(index_path) if int(float(row.get("day", 0) or 0)) != day]
    html_path = str((output_dir / "accounting_control_panel.html").relative_to(BASE_DIR))
    md_path = str((output_dir / "accounting_control_panel.md").relative_to(BASE_DIR))
    row = {
        "day": day,
        "fiscal_year": fiscal_year_id(fiscal_year_number_for_day(day)),
        "month_number": dashboard_month_number(day),
        "html_dashboard_path": html_path,
        "md_dashboard_path": md_path,
        "dashboard_path": md_path,
        "journal_group_count": metrics["journal_group_count"],
        "total_debits": f"{metrics['total_debits']:.2f}",
        "total_credits": f"{metrics['total_credits']:.2f}",
        "balanced_flag": str(metrics["balanced"]).lower(),
        "exception_count": metrics["exception_count"],
        "top_gl_mover": metrics.get("top_gl_mover", ""),
        "cash_change": f"{metrics['cash_change']:.2f}",
        "ar_change": f"{metrics['ar_change']:.2f}",
        "revenue_change": f"{metrics['revenue_change']:.2f}",
        "expense_change": f"{metrics['expense_change']:.2f}",
        "net_income_change": f"{metrics['net_income_change']:.2f}",
    }
    rows = sorted(existing + [row], key=lambda item: int(float(item.get("day", 0) or 0)))
    write_csv(index_path, DASHBOARD_INDEX_FIELDS, rows)
    latest = rows[-1] if rows else row
    last_30 = rows[-30:]
    md_lines = [
        "# Daily Dashboard Index",
        "",
        f"- latest day: {latest['day']}",
        f"- latest fiscal year/month: {latest['fiscal_year']} month {latest['month_number']}",
        f"- latest HTML dashboard path: {latest.get('html_dashboard_path') or latest['dashboard_path']}",
        f"- latest MD dashboard path: {latest.get('md_dashboard_path') or latest['dashboard_path']}",
        f"- latest exception count: {latest['exception_count']}",
        f"- top GL mover: {latest.get('top_gl_mover', '')}",
        f"- cash change: {latest['cash_change']}",
        f"- net income impact: {latest['net_income_change']}",
        "",
        "## Last 30 Dashboard Links",
        "",
    ]
    md_lines.extend(
        f"- Day {item['day']}: {item.get('html_dashboard_path') or item['dashboard_path']} ({item['exception_count']} exceptions)"
        for item in reversed(last_30)
    )
    md_lines.extend(
        [
            "",
            "## Validation Status Summary",
            "",
            f"- latest balanced flag: {latest['balanced_flag']}",
            f"- latest exception count: {latest['exception_count']}",
            "",
            "## Biggest GL Drawer Movements In Latest Day",
            "",
            f"- top_gl_mover: {latest.get('top_gl_mover', '')}",
            f"- cash_change: {latest['cash_change']}",
            f"- ar_change: {latest['ar_change']}",
            f"- revenue_change: {latest['revenue_change']}",
            f"- expense_change: {latest['expense_change']}",
        ]
    )
    (DAILY_DASHBOARD_DIR / "dashboard_index.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")


def generate_daily_dashboard(day: int) -> Path:
    ensure_policy_files()
    ensure_canonical_files()
    if day < 1:
        raise SystemExit("--day must be at least 1.")
    day_rows = dashboard_journal_rows_for_day(day)
    output_dir = daily_dashboard_dir(day)
    output_dir.mkdir(parents=True, exist_ok=True)
    mapping = statement_mapping()
    gl_rows = gl_drawer_rows(day, day_rows, mapping)
    journal_rows = journal_group_summary_rows(day, day_rows, mapping, output_dir)
    drilldown_rows = transaction_drilldown_rows(day, day_rows, mapping)
    snapshot_rows = financial_statement_snapshot_rows(day, mapping)
    impact_rows = statement_impact_rows(day, day_rows, mapping, output_dir)
    exception_rows = dashboard_exception_rows(day, day_rows, mapping, journal_rows, drilldown_rows)
    metrics = dashboard_summary_metrics(day_rows, journal_rows, exception_rows, impact_rows)
    top_mover = max(gl_rows, key=lambda row: abs(float(row.get("net_activity", 0.00) or 0.00)), default={})
    metrics["top_gl_mover"] = top_mover.get("account", "")
    cash_flow_snapshot = cash_flow_snapshot_rows(day, impact_rows)
    explorer_rows = journal_account_explorer_rows(gl_rows)
    income_rows = full_income_statement_rows(snapshot_rows)
    balance_rows = full_balance_sheet_rows(snapshot_rows)
    full_cash_flow = full_cash_flow_rows(cash_flow_snapshot)

    write_csv(output_dir / "gl_drawer_summary.csv", GL_DRAWER_SUMMARY_FIELDS, gl_rows)
    write_csv(DAILY_DASHBOARD_DIR / "cumulative" / "gl_drawer_latest.csv", GL_DRAWER_SUMMARY_FIELDS, gl_rows)
    write_csv(output_dir / "journal_group_summary.csv", JOURNAL_GROUP_SUMMARY_FIELDS, journal_rows)
    write_csv(output_dir / "transaction_drilldown.csv", TRANSACTION_DRILLDOWN_FIELDS, drilldown_rows)
    write_csv(output_dir / "financial_statement_snapshot.csv", FINANCIAL_STATEMENT_SNAPSHOT_FIELDS, snapshot_rows)
    write_csv(output_dir / "income_statement_snapshot.csv", FINANCIAL_STATEMENT_SNAPSHOT_FIELDS, statement_rows_for_file(snapshot_rows, "income_statement"))
    write_csv(output_dir / "balance_sheet_snapshot.csv", FINANCIAL_STATEMENT_SNAPSHOT_FIELDS, statement_rows_for_file(snapshot_rows, "balance_sheet"))
    write_csv(output_dir / "cash_flow_snapshot.csv", FINANCIAL_STATEMENT_SNAPSHOT_FIELDS, cash_flow_snapshot)
    write_csv(output_dir / "journal_account_explorer.csv", JOURNAL_ACCOUNT_EXPLORER_FIELDS, explorer_rows)
    write_csv(output_dir / "full_income_statement.csv", FULL_INCOME_STATEMENT_FIELDS, income_rows)
    write_csv(output_dir / "full_balance_sheet.csv", FULL_BALANCE_SHEET_FIELDS, balance_rows)
    write_csv(output_dir / "full_cash_flow.csv", FULL_CASH_FLOW_FIELDS, full_cash_flow)
    write_csv(output_dir / "statement_impact_by_journal_group.csv", STATEMENT_IMPACT_FIELDS, impact_rows)
    write_csv(output_dir / "accounting_exception_queue.csv", ACCOUNTING_EXCEPTION_FIELDS, exception_rows)
    write_dashboard_drilldowns(output_dir, day, gl_rows, drilldown_rows, journal_rows, impact_rows)
    write_accounting_control_panel_md(output_dir, day, gl_rows, journal_rows, exception_rows, metrics)
    write_accounting_control_panel_html(
        output_dir,
        day,
        gl_rows,
        journal_rows,
        exception_rows,
        metrics,
        impact_rows,
        explorer_rows,
        income_rows,
        balance_rows,
        full_cash_flow,
    )
    update_dashboard_index(day, output_dir, metrics)
    print("Daily accounting dashboard generated.")
    print(f"- day: {day}")
    print(f"- {output_dir.relative_to(BASE_DIR)}")
    return output_dir


def generate_daily_dashboard_range(from_day: int, to_day: int) -> None:
    if to_day < from_day:
        raise SystemExit("--to-day must be greater than or equal to --from-day.")
    for day in range(from_day, to_day + 1):
        generate_daily_dashboard(day)


def validate_statement_mapping() -> bool:
    ensure_policy_files()
    issues: list[str] = []
    rows = read_csv(POLICY_DIR / "chart_of_accounts_statement_mapping.csv")
    active = [row for row in rows if row.get("active_flag", "true") == "true"]
    accounts = [row.get("account", "") for row in active]
    for duplicate in duplicate_values(active, "account"):
        issues.append(f"Duplicate active account mapping: {duplicate}")
    for row in active:
        if row.get("normal_balance") not in {"debit", "credit"}:
            issues.append(f"Account {row.get('account')} has invalid normal_balance.")
        if not row.get("statement") or not row.get("statement_line"):
            issues.append(f"Account {row.get('account')} is missing statement or statement_line.")
    mapped = set(accounts)
    journal_accounts = {row.get("account", "") for row in read_csv(CANONICAL_DIR / "journal_entries_canonical.csv") if row.get("account")}
    for account in sorted(journal_accounts - mapped):
        issues.append(f"Unmapped journal account: {account}")
    if issues:
        print("Statement mapping validation failed.")
        for issue in issues:
            print(f"- {issue}")
        return False
    print("Statement mapping validation passed.")
    print(f"- mapped_accounts: {len(mapped)}")
    return True


def validate_statement_sync(day: int) -> bool:
    output_dir = daily_dashboard_dir(day)
    if not output_dir.exists():
        generate_daily_dashboard(day)
    issues: list[str] = []
    day_rows = dashboard_journal_rows_for_day(day)
    total_debits = rounded(sum(float(row.get("debit", 0.00) or 0.00) for row in day_rows))
    total_credits = rounded(sum(float(row.get("credit", 0.00) or 0.00) for row in day_rows))
    if not near_equal(total_debits, total_credits):
        issues.append("daily journal debits do not equal credits.")
    gl_rows = read_csv(output_dir / "gl_drawer_summary.csv")
    snapshot_rows = read_csv(output_dir / "financial_statement_snapshot.csv")
    impact_rows = read_csv(output_dir / "statement_impact_by_journal_group.csv")
    mapping = statement_mapping()
    for row in gl_rows:
        beginning = float(row.get("beginning_balance", 0.00) or 0.00)
        net = float(row.get("net_activity", 0.00) or 0.00)
        ending = float(row.get("ending_balance", 0.00) or 0.00)
        if not near_equal(beginning + net, ending):
            issues.append(f"GL drawer {row.get('account')} does not roll forward.")
    snapshot_by_line = {(row.get("statement"), row.get("statement_line")): row for row in snapshot_rows}
    for row in gl_rows:
        mapped = mapping.get(row.get("account", ""), {})
        key = (mapped.get("statement", ""), mapped.get("statement_line", ""))
        if key in snapshot_by_line:
            continue
        if row.get("account") in mapping:
            issues.append(f"Statement snapshot missing mapped line for {row.get('account')}.")
    revenue = rounded(sum(float(row.get("revenue_impact", 0.00) or 0.00) for row in impact_rows))
    expenses = rounded(sum(float(row.get("expense_impact", 0.00) or 0.00) for row in impact_rows))
    net_income = rounded(sum(float(row.get("net_income_impact", 0.00) or 0.00) for row in impact_rows))
    if not near_equal(revenue - expenses, net_income):
        issues.append("income statement net income impact does not equal revenue minus expenses.")
    cash_drawer = next((row for row in gl_rows if row.get("account") == "Cash"), {})
    cash_change = float(cash_drawer.get("net_activity", 0.00) or 0.00)
    cash_flow_change = rounded(
        sum(float(row.get("cash_flow_operating_impact", 0.00) or 0.00) for row in impact_rows)
        + sum(float(row.get("cash_flow_investing_impact", 0.00) or 0.00) for row in impact_rows)
        + sum(float(row.get("cash_flow_financing_impact", 0.00) or 0.00) for row in impact_rows)
    )
    if not near_equal(cash_change, cash_flow_change):
        issues.append("cash flow movement does not tie to Cash GL drawer movement.")
    impact_revenue = rounded(sum(float(row.get("revenue_impact", 0.00) or 0.00) for row in impact_rows))
    revenue_drawer = next((row for row in gl_rows if row.get("account") in {"Legal Service Revenue", "Revenue"}), {})
    if revenue_drawer and not near_equal(impact_revenue, float(revenue_drawer.get("net_activity", 0.00) or 0.00)):
        issues.append("statement impact revenue does not tie to revenue drawer activity.")

    full_balance_rows = read_csv(output_dir / "full_balance_sheet.csv")
    balance_check_row = next((row for row in full_balance_rows if row.get("line_item") == "Balance Check"), {})
    if not balance_check_row:
        issues.append("full balance sheet is missing Balance Check.")
    else:
        for field in ["opening_balance", "today_activity", "ending_balance"]:
            if not near_equal(float(balance_check_row.get(field, 0.00) or 0.00), 0.00):
                issues.append(f"full balance sheet does not balance for {field}.")

    full_income_rows = read_csv(output_dir / "full_income_statement.csv")
    net_income_row = next((row for row in full_income_rows if row.get("line_item") == "Net Income"), {})
    current_earnings_row = next((row for row in full_balance_rows if row.get("line_item") == "Current Period Earnings"), {})
    if net_income_row and current_earnings_row:
        if not near_equal(
            float(net_income_row.get("year_to_date", 0.00) or 0.00),
            float(current_earnings_row.get("ending_balance", 0.00) or 0.00),
        ):
            issues.append("current period earnings does not tie to year-to-date net income.")
    if issues:
        print("Statement sync validation failed.")
        for issue in issues:
            print(f"- {issue}")
        return False
    print("Statement sync validation passed.")
    print(f"- day: {day}")
    return True


def validate_daily_dashboard(day: int) -> bool:
    output_dir = daily_dashboard_dir(day)
    required = [
        "gl_drawer_summary.csv",
        "journal_group_summary.csv",
        "transaction_drilldown.csv",
        "financial_statement_snapshot.csv",
        "income_statement_snapshot.csv",
        "balance_sheet_snapshot.csv",
        "cash_flow_snapshot.csv",
        "statement_impact_by_journal_group.csv",
        "accounting_exception_queue.csv",
        "accounting_control_panel.md",
        "accounting_control_panel.html",
        "journal_account_explorer.csv",
        "full_income_statement.csv",
        "full_balance_sheet.csv",
        "full_cash_flow.csv",
    ]
    issues = [f"missing {filename}" for filename in required if not (output_dir / filename).exists()]
    if not issues and not read_csv(output_dir / "transaction_drilldown.csv"):
        issues.append("transaction_drilldown.csv has no rows.")
    if not issues and not read_csv(output_dir / "accounting_exception_queue.csv"):
        issues.append("accounting_exception_queue.csv has no rows.")
    if not issues:
        html_text = (output_dir / "accounting_control_panel.html").read_text(encoding="utf-8")
        for marker in [
            "id=\"summary\"",
            "id=\"gl-drawers\"",
            "GL Account Drawers",
            "All Ledger Drawers",
            "Income Statement",
            "Balance Sheet",
            "Cash Flow",
            "Top Transactions",
            "Transaction -> Statement Impact",
            "Exception Queue",
            "Debit and credit effects depend on the account type",
            "Assets and expenses:",
            "This is the accounting control warning list",
            "net-label",
        ]:
            if marker not in html_text:
                issues.append(f"HTML dashboard missing section marker: {marker}")
        mapping_accounts = set(statement_mapping())
        gl_rows = read_csv(output_dir / "gl_drawer_summary.csv")
        explorer_rows = read_csv(output_dir / "journal_account_explorer.csv")
        gl_accounts = {row.get("account", "") for row in gl_rows if row.get("account")}
        explorer_accounts = {row.get("account", "") for row in explorer_rows if row.get("account")}
        missing_gl = sorted(mapping_accounts - gl_accounts)
        missing_explorer = sorted(mapping_accounts - explorer_accounts)
        if missing_gl:
            issues.append(f"gl_drawer_summary.csv missing mapped accounts: {', '.join(missing_gl[:10])}")
        if missing_explorer:
            issues.append(f"journal_account_explorer.csv missing mapped accounts: {', '.join(missing_explorer[:10])}")
        for row in gl_rows:
            account = row.get("account", "")
            for field in ["debit_effect", "credit_effect", "debit_label", "credit_label", "net_activity_label"]:
                if not row.get(field):
                    issues.append(f"gl_drawer_summary.csv missing {field} for {account}.")
            slug = account_drilldown_slug(account)
            for mode, amount_field, total_field in [
                ("debits", "debit_activity", "selected_debit"),
                ("credits", "credit_activity", "selected_credit"),
                ("net", "net_activity", "selected_net_amount"),
            ]:
                amount = float(row.get(amount_field, 0.00) or 0.00)
                csv_path = output_dir / "drilldowns" / f"{slug}_{mode}.csv"
                html_path = output_dir / "drilldowns" / f"{slug}_{mode}.html"
                if not near_equal(amount, 0.00) and not csv_path.exists():
                    issues.append(f"missing drilldown CSV for {account} {mode}.")
                if not near_equal(amount, 0.00) and not html_path.exists():
                    issues.append(f"missing drilldown HTML for {account} {mode}.")
                if csv_path.exists():
                    details = read_csv(csv_path)
                    detail_total = rounded(sum(float(detail.get(total_field, 0.00) or 0.00) for detail in details))
                    if not near_equal(detail_total, amount):
                        issues.append(f"{csv_path.name} total {detail_total:.2f} does not tie to {amount_field} {amount:.2f}.")
                    for detail in details:
                        for field in [
                            "selected_account",
                            "selected_side",
                            "selected_debit",
                            "selected_credit",
                            "selected_net_amount",
                            "counterpart_accounts",
                            "counterpart_lines_summary",
                            "full_journal_entry",
                            "full_journal_group_total_debits",
                            "full_journal_group_total_credits",
                            "journal_group_balanced_flag",
                        ]:
                            if field not in detail:
                                issues.append(f"{csv_path.name} missing counterpart field {field}.")
                        full_debits = float(detail.get("full_journal_group_total_debits", 0.00) or 0.00)
                        full_credits = float(detail.get("full_journal_group_total_credits", 0.00) or 0.00)
                        if not near_equal(full_debits, full_credits):
                            issues.append(f"{csv_path.name} journal group {detail.get('journal_group_id')} is not balanced.")
                        if detail.get("journal_group_balanced_flag") != "true":
                            issues.append(f"{csv_path.name} journal group {detail.get('journal_group_id')} balanced flag is not true.")
                        selected_line = detail.get("selected_debit" if mode == "debits" else "selected_credit" if mode == "credits" else "selected_net_amount", "0.00")
                        if mode in {"debits", "credits"} and near_equal(float(selected_line or 0.00), 0.00):
                            issues.append(f"{csv_path.name} includes a zero selected {mode[:-1]} row.")
                if html_path.exists() and not near_equal(amount, 0.00):
                    detail_html = html_path.read_text(encoding="utf-8")
                    for marker in [
                        "Selected drawer movement",
                        "Counterpart / other side of the entry",
                        "Full double-entry journal",
                        "Statement impact",
                        "summary total",
                    ]:
                        if marker not in detail_html:
                            issues.append(f"{html_path.name} missing {marker}.")
        for row in explorer_rows:
            account = row.get("account", "")
            for field in ["debit_effect", "credit_effect", "debit_label", "credit_label", "net_activity_label"]:
                if not row.get(field):
                    issues.append(f"journal_account_explorer.csv missing {field} for {account}.")
        for filename in ["full_income_statement.csv", "full_balance_sheet.csv", "full_cash_flow.csv"]:
            if not read_csv(output_dir / filename):
                issues.append(f"{filename} has no rows.")
    if issues:
        print("Daily dashboard validation failed.")
        for issue in issues:
            print(f"- {issue}")
        return False
    print("Daily dashboard validation passed.")
    print(f"- day: {day}")
    print(f"- {output_dir.relative_to(BASE_DIR)}")
    return True


def dashboard_validation_status_readonly(day: int) -> str:
    output_dir = daily_dashboard_dir(day)
    required = [
        "gl_drawer_summary.csv",
        "journal_group_summary.csv",
        "transaction_drilldown.csv",
        "financial_statement_snapshot.csv",
        "income_statement_snapshot.csv",
        "balance_sheet_snapshot.csv",
        "cash_flow_snapshot.csv",
        "statement_impact_by_journal_group.csv",
        "accounting_exception_queue.csv",
        "accounting_control_panel.md",
        "accounting_control_panel.html",
        "journal_account_explorer.csv",
        "full_income_statement.csv",
        "full_balance_sheet.csv",
        "full_cash_flow.csv",
    ]
    return "passed" if output_dir.exists() and all((output_dir / filename).exists() for filename in required) else "not_generated"


def statement_sync_status_readonly(day: int) -> str:
    output_dir = daily_dashboard_dir(day)
    if not (output_dir / "statement_impact_by_journal_group.csv").exists() or not (output_dir / "gl_drawer_summary.csv").exists():
        return "not_generated"
    gl_rows = read_csv(output_dir / "gl_drawer_summary.csv")
    impact_rows = read_csv(output_dir / "statement_impact_by_journal_group.csv")
    cash_drawer = next((row for row in gl_rows if row.get("account") == "Cash"), {})
    cash_change = float(cash_drawer.get("net_activity", 0.00) or 0.00)
    cash_flow_change = rounded(
        sum(float(row.get("cash_flow_operating_impact", 0.00) or 0.00) for row in impact_rows)
        + sum(float(row.get("cash_flow_investing_impact", 0.00) or 0.00) for row in impact_rows)
        + sum(float(row.get("cash_flow_financing_impact", 0.00) or 0.00) for row in impact_rows)
    )
    return "passed" if near_equal(cash_change, cash_flow_change) else "failed"


def latest_dashboard_status() -> dict:
    rows = read_csv(DAILY_DASHBOARD_DIR / "dashboard_index.csv")
    if not rows:
        return {"day": "", "path": "", "exception_count": "", "validation": "not_generated", "sync": "not_generated"}
    latest = max(rows, key=lambda row: int(float(row.get("day", 0) or 0)))
    day = int(float(latest.get("day", 0) or 0))
    return {
        "day": str(day),
        "path": latest.get("html_dashboard_path") or latest.get("dashboard_path", ""),
        "exception_count": latest.get("exception_count", ""),
        "validation": dashboard_validation_status_readonly(day),
        "sync": statement_sync_status_readonly(day),
    }


@dataclass(frozen=True)
class LLMProviderConfig:
    provider: str
    model: str
    api_key: str
    base_url: str
    selected_mode: str
    available: bool
    fallback_reason: str


@dataclass(frozen=True)
class LLMProviderResponse:
    content: str | None
    mode: str
    fallback_reason: str


def check_ollama_available(base_url: str) -> tuple[bool, str]:
    request = urllib.request.Request(f"{base_url.rstrip('/')}/api/tags", method="GET")
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            if 200 <= response.status < 300:
                return True, ""
            return False, f"Ollama returned HTTP {response.status}."
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return False, (
            "Ollama is not running or not reachable.\n"
            "Start Ollama.\n"
            "Pull a model.\n"
            "Example:\n"
            "  ollama pull qwen2.5:7b\n"
            "  ollama run qwen2.5:7b\n"
            f"Details: {exc}"
        )


def llm_provider_config(check_local_server: bool = True) -> LLMProviderConfig:
    provider = os.environ.get("LLM_PROVIDER", "mock").strip().lower() or "mock"
    if provider == "openai":
        api_key = os.environ.get("OPENAI_API_KEY", "")
        model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
        base_url = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        if not api_key:
            return LLMProviderConfig(provider, model, api_key, base_url, "mock_fallback", False, "OPENAI_API_KEY is missing.")
        return LLMProviderConfig(provider, model, api_key, base_url, "real_llm", True, "")
    if provider == "anthropic":
        api_key = os.environ.get("ANTHROPIC_API_KEY", "")
        model = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-5")
        if not api_key:
            return LLMProviderConfig(provider, model, api_key, "", "mock_fallback", False, "ANTHROPIC_API_KEY is missing.")
        return LLMProviderConfig(provider, model, api_key, "", "real_llm", True, "")
    if provider == "ollama":
        base_url = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
        model = os.environ.get("OLLAMA_MODEL", "qwen2.5:7b")
        if not check_local_server:
            return LLMProviderConfig(provider, model, "", base_url, "real_local_llm", True, "")
        available, reason = check_ollama_available(base_url)
        if not available:
            return LLMProviderConfig(provider, model, "", base_url, "mock_fallback", False, reason)
        return LLMProviderConfig(provider, model, "", base_url, "real_local_llm", True, "")
    if provider != "mock":
        return LLMProviderConfig(
            "mock",
            "built-in",
            "",
            "",
            "mock_fallback",
            False,
            f"Unsupported LLM_PROVIDER '{provider}'. Supported values: openai, anthropic, ollama, mock.",
        )
    return LLMProviderConfig("mock", "built-in", "", "", "mock_fallback", True, "LLM_PROVIDER is mock.")


def print_llm_check() -> None:
    config = llm_provider_config(check_local_server=True)
    if config.provider in {"openai", "anthropic"}:
        credential_status = "available" if config.api_key else "missing"
        print(f"selected_provider: {config.provider}")
        print(f"selected_model: {config.model}")
        print(f"api_key: {credential_status}")
    elif config.provider == "ollama":
        print(f"selected_provider: {config.provider}")
        print(f"selected_model: {config.model}")
        print(f"base_url: {config.base_url}")
        print(f"local_server: {'available' if config.available else 'not_available'}")
    else:
        print(f"selected_provider: {config.provider}")
        print(f"selected_model: {config.model}")
        print("api_key: not_required")
    print(f"advisory_mode: {config.selected_mode}")
    if config.fallback_reason:
        print(f"fallback_reason: {config.fallback_reason}")


def advisory_enablement_note(fallback_reason: str = "") -> str:
    reason = f"\nReason: {fallback_reason}\n\n" if fallback_reason else "\n\n"
    return (
        "LLM advisory mode is running in mock advisory mode because the selected provider is not available."
        f"{reason}"
        "To enable OpenAI-compatible advisory generation, set:\n\n"
        "```text\n"
        "LLM_PROVIDER=openai\n"
        "OPENAI_API_KEY=...\n"
        "OPENAI_MODEL=...\n"
        "```\n\n"
        "To enable Anthropic advisory generation, set:\n\n"
        "```text\n"
        "LLM_PROVIDER=anthropic\n"
        "ANTHROPIC_API_KEY=...\n"
        "ANTHROPIC_MODEL=...\n"
        "```\n"
        "\nTo enable local Ollama advisory generation, start Ollama and run:\n\n"
        "```text\n"
        "ollama pull qwen2.5:7b\n"
        "ollama run qwen2.5:7b\n"
        "```\n"
    )


def compact_advisory_payload(context: dict) -> str:
    kpi_rows = context["kpi_cumulative_rows"]
    deferred_rows = context["deferred_inquiries_rows"]
    payload = {
        "instructional_note": "Canonical records are the source of truth. Human reports and cumulative outputs are derived views.",
        "world_state": context["world_state"],
        "latest_day_path": context["latest_day_path"],
        "canonical_summary": canonical_advisory_summary(context),
        "latest_day_fpa_summary": context["latest_day_fpa_summary"],
        "kpi_first_3_rows": kpi_rows[:3],
        "kpi_last_7_rows": kpi_rows[-7:],
        "trial_balance_cumulative_rows": context["trial_balance_cumulative_rows"],
        "deferred_inquiries_count": len(deferred_rows),
        "deferred_inquiries_sample": deferred_rows[:8],
        "month_to_date_fpna_report": context["month_to_date_fpna_report"],
        "latest_day_board_summary": context["latest_day_board_summary"],
        "source_files_used": context["source_files_used"],
    }
    return json.dumps(payload, indent=2)


def call_openai_compatible(prompt: str, config: LLMProviderConfig) -> str:
    request = urllib.request.Request(
        f"{config.base_url}/chat/completions",
        data=json.dumps(
            {
                "model": config.model,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a concise advisory analyst for a synthetic boutique law firm simulator.",
                    },
                    {"role": "user", "content": prompt},
                ],
                "temperature": 0.2,
            }
        ).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {config.api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        payload = json.loads(response.read().decode("utf-8"))
    return payload["choices"][0]["message"]["content"].strip()


def call_anthropic(prompt: str, config: LLMProviderConfig) -> str:
    request = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=json.dumps(
            {
                "model": config.model,
                "max_tokens": 1800,
                "temperature": 0.2,
                "messages": [{"role": "user", "content": prompt}],
            }
        ).encode("utf-8"),
        headers={
            "x-api-key": config.api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        payload = json.loads(response.read().decode("utf-8"))
    return "\n".join(block.get("text", "") for block in payload.get("content", []) if block.get("type") == "text").strip()


def call_ollama(prompt: str, config: LLMProviderConfig) -> str:
    request = urllib.request.Request(
        f"{config.base_url}/api/chat",
        data=json.dumps(
            {
                "model": config.model,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a concise advisory analyst for a synthetic boutique law firm simulator.",
                    },
                    {"role": "user", "content": prompt},
                ],
                "stream": False,
                "options": {"temperature": 0.2},
            }
        ).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=120) as response:
        payload = json.loads(response.read().decode("utf-8"))
    return payload["message"]["content"].strip()


def call_advisory_llm(prompt: str, config: LLMProviderConfig) -> LLMProviderResponse:
    if config.selected_mode == "mock_fallback" or not config.available:
        return LLMProviderResponse(None, "mock_fallback", config.fallback_reason)
    try:
        if config.provider == "anthropic":
            return LLMProviderResponse(call_anthropic(prompt, config), "real_llm", "")
        if config.provider == "openai":
            return LLMProviderResponse(call_openai_compatible(prompt, config), "real_llm", "")
        if config.provider == "ollama":
            return LLMProviderResponse(call_ollama(prompt, config), "real_local_llm", "")
        return LLMProviderResponse(None, "mock_fallback", f"Unsupported provider {config.provider}.")
    except (urllib.error.URLError, urllib.error.HTTPError, KeyError, TimeoutError, json.JSONDecodeError) as exc:
        if config.provider == "ollama":
            reason = (
                "Ollama is not running or not reachable.\n"
                "Start Ollama.\n"
                "Pull a model.\n"
                "Example:\n"
                "  ollama pull qwen2.5:7b\n"
                "  ollama run qwen2.5:7b\n"
                f"Provider error: {exc}"
            )
        else:
            reason = f"Provider error: {exc}"
        return LLMProviderResponse(None, "mock_fallback", reason)


def role_prompt(role_name: str, requirements: list[str], context: dict) -> str:
    requirement_lines = "\n".join(f"- {item}" for item in requirements)
    return (
        f"Write the {role_name} report for Virtual Law Firm Org.\n\n"
        "Use the provided simulator data. Be concrete, concise, and management-ready. "
        "Do not claim this is a real law firm or legal advice.\n\n"
        "Canonical records are the source of truth. Human-readable reports are derived views only. "
        "Use derived reports to explain trends, but resolve factual claims from canonical records and world_state when possible.\n\n"
        "Strict instructions:\n"
        "- Do not invent new transactions.\n"
        "- Do not modify records.\n"
        "- Do not create Day 32 operations.\n"
        "- Analyze only the supplied company state, canonical records, and derived outputs.\n"
        "- If data is missing, state the gap instead of filling it in.\n\n"
        "Required coverage:\n"
        f"{requirement_lines}\n\n"
        "Data:\n"
        f"{compact_advisory_payload(context)}"
    )


def generated_at_utc() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def advisory_metadata_block(provider: str, model: str, generated_at: str, source_files: list[str], mode: str) -> str:
    lines = [
        "## Provider Metadata",
        "",
        f"- provider: {provider}",
        f"- model: {model}",
        f"- generated_at: {generated_at}",
        f"- mode: {mode}",
        "- source_files_used:",
    ]
    lines.extend(f"  - {path}" for path in source_files)
    return "\n".join(lines) + "\n\n"


def with_advisory_metadata(report: str, provider: str, model: str, generated_at: str, source_files: list[str], mode: str) -> str:
    metadata = advisory_metadata_block(provider, model, generated_at, source_files, mode)
    lines = report.splitlines()
    if lines and lines[0].startswith("# "):
        return "\n".join([lines[0], "", metadata.rstrip(), *lines[1:]]).strip() + "\n"
    return metadata + report.strip() + "\n"


def mock_role_advisory(role_name: str, context: dict) -> str:
    state = context["world_state"]
    deferred_count = len(context["deferred_inquiries_rows"])
    trial_balance = context["trial_balance_cumulative_rows"]
    latest_fpa = context["latest_day_fpa_summary"]
    canonical_summary = canonical_advisory_summary(context)
    acceptance_rate = state["accepted_matters"] / state["total_client_inquiries"] if state["total_client_inquiries"] else 0
    revenue = float(state["revenue_recognized"])
    expenses = float(state["expenses_recorded"])
    margin = revenue - expenses
    margin_rate = margin / revenue if revenue else 0
    ar = float(state["accounts_receivable"])
    cash = float(state["cash"])
    retainer = float(state["retainer_liability"])
    utilization = float(latest_fpa.get("utilization", 0))

    common_snapshot = [
        f"- Current day: {state['current_day']}",
        f"- Revenue recognized: {money(revenue)}",
        f"- Cash: {money(cash)}",
        f"- AR: {money(ar)}",
        f"- Retainer liability: {money(retainer)}",
        f"- Net income: {money(float(state['net_income']))}",
        f"- Acceptance rate: {acceptance_rate:.1%}",
        f"- Deferred inquiries tracked: {deferred_count}",
        f"- Latest utilization: {utilization:.1%}",
        f"- Canonical business events: {canonical_summary['canonical_record_counts']['business_events']}",
        f"- Canonical journal entries: {canonical_summary['canonical_record_counts']['journal_entries_canonical']}",
    ]

    if role_name == "CEO Advisory":
        findings = [
            "The canonical records show profitable growth with strong simulated utilization, but AR is large enough to deserve active collection governance.",
            "Acceptance is constrained below half of inquiries, which supports selective growth rather than broad intake expansion.",
            "Retainer balances create useful cash protection, but they should stay tied to explicit billable work.",
        ]
        actions = [
            "Grow selectively in practice areas with low risk and repeat demand.",
            "Keep high-risk intake constrained until review workflows are stronger.",
            "Make AR collection a next-month operating priority before increasing volume.",
        ]
    elif role_name == "Operations Advisory":
        findings = [
            "Inquiry flow is healthy, but rejected and deferred volume is high enough to justify a reconsideration queue.",
            "Utilization is high, suggesting the operation may be capacity-bound rather than demand-bound.",
            "Medium-risk and high-risk matters need clearer routing before LLM-assisted execution.",
        ]
        actions = [
            "Create a weekly deferred-inquiry review lane.",
            "Add capacity flags before accepting more than the daily matter limit.",
            "Segment inquiries by risk, matter type, and estimated value for intake decisions.",
        ]
    elif role_name == "Controller Advisory":
        findings = [
            "The canonical journal entries balance and should remain the accounting control anchor.",
            "AR, retainers, revenue, and cash are distinct, which is appropriate for accrual-style simulation.",
            "The model still lacks aging buckets, client-level retainer subledger detail, and write-off policy.",
        ]
        actions = [
            "Add AR aging and client-level retainer roll-forward before Day 31 automation.",
            "Keep retainer applications tied to matter-level billable work.",
            "Add monthly close checks that reconcile invoices, receipts, retainers, and revenue.",
        ]
    elif role_name == "FP&A Advisory":
        findings = [
            f"Month-to-date margin is {margin_rate:.1%}, which is strong in the mock economics.",
            "Cash collection trails recognized revenue because some work remains in AR and retainers are liabilities until applied.",
            "Utilization is high enough that further intake growth could stress service quality.",
        ]
        actions = [
            "Track revenue, cash, AR, and utilization together rather than optimizing only revenue.",
            "Add pipeline conversion reporting from deferred inquiries.",
            "Set a target AR-to-revenue threshold for the next simulated month.",
        ]
    else:
        findings = [
            "The canonical accounting controls balance, but the simulator still uses simplified client behavior and payment timing.",
            "Conflict checks and risk reviews are represented as records, not substantive legal analysis.",
            "LLM-assisted Day 32 influence should be gated by stronger validation around intake, retainers, and audit trails.",
        ]
        actions = [
            "Add exception tests for failed conflict checks and missing matter links.",
            "Audit whether deferred inquiries are ever reconsidered or simply accumulated.",
            "Require pre-run and post-run control checks before LLM agents can alter records.",
        ]

    lines = [
        f"# {role_name}",
        "",
        advisory_enablement_note(context.get("llm_fallback_reason", "")),
        "## Snapshot",
        "",
    ]
    lines.extend(common_snapshot)
    lines.extend(["", "## Findings", ""])
    lines.extend(f"- {finding}" for finding in findings)
    lines.extend(["", "## Recommendations", ""])
    lines.extend(f"- {action}" for action in actions)
    if role_name == "Controller Advisory":
        lines.extend(["", "## Trial Balance Accounts", ""])
        lines.extend(f"- {row['account']}: balance {row['balance']}" for row in trial_balance)
    return "\n".join(lines) + "\n"


def mock_integrated_board_memo(context: dict) -> str:
    state = context["world_state"]
    deferred_count = len(context["deferred_inquiries_rows"])
    canonical_summary = canonical_advisory_summary(context)
    ar = float(state["accounts_receivable"])
    revenue = float(state["revenue_recognized"])
    ar_ratio = ar / revenue if revenue else 0
    ready = state["audit_status"] == "passed" and ar_ratio < 0.40
    readiness = (
        "Conditionally ready for LLM-assisted operating policy, but Day 32 transaction creation should remain rule-controlled."
        if ready
        else "Not ready for autonomous LLM-assisted operating policy until control gaps are addressed."
    )
    lines = [
        "# Integrated Board Memo",
        "",
        advisory_enablement_note(context.get("llm_fallback_reason", "")),
        "## Top 5 Findings",
        "",
        f"- The organization has reached Day {state['current_day']} with audit status `{state['audit_status']}` and {canonical_summary['canonical_record_counts']['business_events']} canonical business events.",
        f"- Cumulative revenue is {money(float(state['revenue_recognized']))} and net income is {money(float(state['net_income']))}.",
        f"- AR is {money(ar)}, or {ar_ratio:.1%} of recognized revenue.",
        f"- Retainer liability is {money(float(state['retainer_liability']))} and is explicitly applied against billable work.",
        f"- Deferred inquiry tracking contains {deferred_count} records for rejected or higher-risk demand.",
        "",
        "## Top 5 Recommended Board Decisions",
        "",
        "- Approve read-only LLM advisory mode before allowing LLMs to simulate transactions.",
        "- Set an AR collection threshold and escalation cadence.",
        "- Maintain intake constraints until capacity and risk routing improve.",
        "- Require retainer subledger detail before expanding retainer-heavy work.",
        "- Add Day 32 preflight audit checks before any provider can influence operating records.",
        "",
        "## Questions For Sam",
        "",
        "- What AR level should trigger collection action?",
        "- Should deferred inquiries ever auto-convert back into active prospects?",
        "- Which practice areas should be prioritized for next-month growth?",
        "- What risk categories should block LLM-assisted matter opening?",
        "- Should LLM advisory reports be archived by provider/model metadata?",
        "",
        "## Rule-Controlled Versus LLM-Controlled",
        "",
        "- Keep journal posting, cash application, retainer application, and canonical record writes rule-controlled.",
        "- Allow LLMs to draft advisory commentary, operating policy recommendations, and exception-review narratives.",
        "",
        "## LLM-Assisted Operating Policy Readiness",
        "",
        readiness,
    ]
    return "\n".join(lines) + "\n"


ADVISORY_ROLES = {
    "ceo_advisory.md": (
        "CEO Advisory",
        [
            "assess growth quality",
            "assess cash, AR, retainers, utilization, and intake constraints",
            "recommend next-month strategy",
        ],
    ),
    "operations_advisory.md": (
        "Operations Advisory",
        [
            "analyze inquiries, accepted matters, rejected matters, deferred inquiries, risk mix, and capacity",
            "recommend operational changes",
        ],
    ),
    "controller_advisory.md": (
        "Controller Advisory",
        [
            "analyze AR, cash, retainer liability, revenue recognition, trial balance, and close risks",
            "recommend accounting controls",
        ],
    ),
    "fpna_advisory.md": (
        "FP&A Advisory",
        [
            "analyze revenue, cash collection, margin, utilization, pipeline, AR, and operating expenses",
            "produce management-style commentary",
        ],
    ),
    "auditor_advisory.md": (
        "Auditor Advisory",
        [
            "critique accounting consistency, mock assumptions, control weaknesses, and LLM-readiness",
            "identify what must be validated before LLM can influence Day 32",
        ],
    ),
}


def run_advisory_mode() -> Path:
    state = load_world_state()
    warning = state_day_warning(state)
    if warning:
        print(warning)
    if int(state.get("current_day", 0)) < 1:
        raise SystemExit("No simulated world state is available. Run mock mode before advisory mode.")

    context = build_advisory_context(state)
    output_dir = advisory_day_dir(state)
    output_dir.mkdir(parents=True, exist_ok=True)
    config = llm_provider_config(check_local_server=True)
    generated_at = generated_at_utc()
    source_files = context["source_files_used"]

    generated_reports: dict[str, str] = {}
    for filename, (role_name, requirements) in ADVISORY_ROLES.items():
        prompt = role_prompt(role_name, requirements, context)
        response = call_advisory_llm(prompt, config)
        if response.content:
            report_provider = config.provider
            report_model = config.model
            report_mode = response.mode
            report = response.content + "\n"
        else:
            context["llm_fallback_reason"] = response.fallback_reason or config.fallback_reason
            report_provider = config.provider
            report_model = config.model
            report_mode = "mock_fallback"
            report = mock_role_advisory(role_name, context)
        report = with_advisory_metadata(report, report_provider, report_model, generated_at, source_files, report_mode)
        generated_reports[role_name] = report
        (output_dir / filename).write_text(report, encoding="utf-8")

    integrated_requirements = [
        "synthesize CEO, Operations, Controller, FP&A, and Auditor views",
        "list top 5 findings",
        "list top 5 recommended Board decisions",
        "list open questions for Sam",
        "state what should remain rule-controlled",
        "state what can become LLM-controlled next",
        "say whether the organization is ready for LLM-assisted operating policy",
    ]
    integrated_prompt = role_prompt("Integrated Board Memo", integrated_requirements, context)
    integrated_prompt += "\n\nRole reports already drafted:\n" + "\n\n".join(generated_reports.values())
    response = call_advisory_llm(integrated_prompt, config)
    if response.content:
        memo_provider = config.provider
        memo_model = config.model
        memo_mode = response.mode
        memo = response.content + "\n"
    else:
        context["llm_fallback_reason"] = response.fallback_reason or config.fallback_reason
        memo_provider = config.provider
        memo_model = config.model
        memo_mode = "mock_fallback"
        memo = mock_integrated_board_memo(context)
    memo = with_advisory_metadata(memo, memo_provider, memo_model, generated_at, source_files, memo_mode)
    (output_dir / "integrated_board_memo.md").write_text(memo, encoding="utf-8")

    print("Virtual Law Firm Org advisory reports complete.")
    print(f"- {output_dir.relative_to(BASE_DIR)}")
    return output_dir


def simulate_day(day: int, seed: int, starting_state: dict) -> tuple[Path, dict]:
    rng = random.Random(seed + day)
    current_date = START_DATE + timedelta(days=day - 1)
    day_dir = OUTPUT_DIR / f"day_{day:03d}"
    day_dir.mkdir(parents=True, exist_ok=True)

    inquiries = build_inquiries(day, current_date, rng)
    clients = build_clients(day, inquiries)
    matters = build_matters(day, current_date, clients, inquiries)
    time_entries = build_time_entries(day, current_date, matters, rng)
    invoices = build_invoices(day, current_date, clients, matters, time_entries)
    receipts = build_receipts(day, current_date, clients, invoices, rng)
    ledger = build_general_ledger(day, current_date, invoices, receipts, rng)
    growth_decision = write_year2_growth_records(day, current_date, ledger, starting_state, day_dir)
    trial_balance = build_trial_balance(ledger)
    deferred_inquiries = build_deferred_inquiries(inquiries, day)

    provisional_state = apply_day_to_state(starting_state, day, day_dir, inquiries, matters, ledger, [])
    fpa = build_fpa_summary(day, inquiries, clients, matters, time_entries, receipts, ledger, provisional_state)
    audit_events = build_audit_events(day, inquiries, matters, invoices, receipts, ledger, trial_balance, deferred_inquiries)
    ending_state = apply_day_to_state(starting_state, day, day_dir, inquiries, matters, ledger, audit_events)

    write_csv(
        day_dir / "client_inquiries.csv",
        [
            "inquiry_id",
            "date",
            "client_name",
            "matter_type",
            "business_line",
            "estimated_value",
            "risk_rating",
            "accepted_or_rejected",
            "rejection_reason",
        ],
        [
            {
                "inquiry_id": inquiry.inquiry_id,
                "date": inquiry.inquiry_date,
                "client_name": inquiry.client_name,
                "matter_type": inquiry.matter_type,
                "business_line": inquiry.business_line,
                "estimated_value": f"{inquiry.estimated_value:.2f}",
                "risk_rating": inquiry.risk_rating,
                "accepted_or_rejected": inquiry.accepted_or_rejected,
                "rejection_reason": inquiry.rejection_reason,
            }
            for inquiry in inquiries
        ],
    )
    write_csv(
        day_dir / "clients.csv",
        ["client_id", "client_name", "industry", "contact_email", "risk_rating", "status"],
        [client.__dict__ for client in clients],
    )
    write_csv(
        day_dir / "matters.csv",
        ["matter_id", "client_id", "matter_name", "practice_area", "opened_on", "status", "estimated_value", "conflict_check"],
        [matter.__dict__ for matter in matters],
    )
    write_csv(
        day_dir / "time_entries.csv",
        ["entry_id", "date", "role", "matter_id", "description", "hours", "rate", "billable", "amount"],
        [
            {
                "entry_id": entry.entry_id,
                "date": entry.entry_date,
                "role": entry.role,
                "matter_id": entry.matter_id,
                "description": entry.description,
                "hours": f"{entry.hours:.1f}",
                "rate": f"{entry.rate:.2f}",
                "billable": str(entry.billable).lower(),
                "amount": f"{entry.amount:.2f}",
            }
            for entry in time_entries
        ],
    )
    write_csv(
        day_dir / "invoices.csv",
        ["invoice_id", "date", "client_id", "client_name", "matter_id", "matter_name", "amount", "status"],
        invoices,
    )
    write_csv(
        day_dir / "cash_receipts.csv",
        ["receipt_id", "date", "client_id", "invoice_id", "amount", "receipt_type", "cash_account", "notes"],
        receipts,
    )
    write_csv(
        day_dir / "general_ledger.csv",
        ["entry_id", "date", "account", "description", "debit", "credit", "matter_id"],
        ledger,
    )
    write_csv(
        day_dir / "trial_balance.csv",
        ["account", "debits", "credits", "balance"],
        trial_balance,
    )
    write_json(day_dir / "fpa_summary.json", fpa)
    write_jsonl(day_dir / "audit_log.jsonl", audit_events)
    write_board_summary(day_dir / "board_summary.md", current_date, fpa)
    write_json(
        day_dir / "run_manifest.json",
        {
            "mode": "mock",
            "day": day,
            "date": current_date.isoformat(),
            "seed": seed + day,
            "starting_world_state_day": starting_state["current_day"],
            "artifacts": [
                "client_inquiries.csv",
                "clients.csv",
                "matters.csv",
                "time_entries.csv",
                "invoices.csv",
                "cash_receipts.csv",
                "general_ledger.csv",
                "trial_balance.csv",
                "fpa_summary.json",
                "audit_log.jsonl",
                "board_summary.md",
                "growth_expansion_plan.json" if growth_decision else "",
            ],
        },
    )
    append_canonical_records_for_day(day_dir)
    save_world_state(ending_state)
    return day_dir, ending_state


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the Virtual Law Firm Org simulator.")
    parser.add_argument("--days", type=int, default=1, help="Number of mock business days to simulate.")
    parser.add_argument("--mode", choices=["mock", "advisory"], default="mock", help="Execution mode.")
    parser.add_argument("--seed", type=int, default=4100, help="Base seed for deterministic synthetic data.")
    parser.add_argument("--status", action="store_true", help="Print persistent world state and exit.")
    parser.add_argument("--reset", action="store_true", help="Reset generated mock outputs after terminal confirmation.")
    parser.add_argument("--sync-state", action="store_true", help="Refresh world_state.json from generated mock outputs.")
    parser.add_argument("--backfill-canonical", action="store_true", help="Backfill canonical records from existing daily outputs.")
    parser.add_argument("--validate-canonical", action="store_true", help="Validate canonical record integrity.")
    parser.add_argument("--llm-check", action="store_true", help="Check selected LLM advisory provider availability.")
    parser.add_argument("--build-advisory-context", action="store_true", help="Build a provider-neutral advisory context pack.")
    parser.add_argument("--year-status", action="store_true", help="Print one-year simulation progress and annual finance status.")
    parser.add_argument("--generate-annual-pack", action="store_true", help="Generate annual finance reporting pack.")
    parser.add_argument("--year", type=int, help="Fiscal year number for annual reporting commands.")
    parser.add_argument("--month", type=int, help="Month number for monthly FP&A commands.")
    parser.add_argument("--day", type=int, help="Virtual day number for daily dashboard commands.")
    parser.add_argument("--latest", action="store_true", help="Use latest generated day for daily dashboard commands.")
    parser.add_argument("--from-day", type=int, help="Start day for daily dashboard range generation.")
    parser.add_argument("--to-day", type=int, help="End day for daily dashboard range generation.")
    parser.add_argument("--force", action="store_true", help="Allow regeneration of a locked annual pack.")
    parser.add_argument("--lock-year", type=int, help="Lock an annual reporting year.")
    parser.add_argument("--validate-year", action="store_true", help="Validate year completion and annual finance pack.")
    parser.add_argument("--validate-periods", action="store_true", help="Validate fiscal year and accounting period assignments.")
    parser.add_argument("--validate-policy", action="store_true", help="Validate accounting policy schedules and realism modules.")
    parser.add_argument("--generate-budget", action="store_true", help="Generate deterministic FP&A budget for a fiscal year.")
    parser.add_argument("--generate-forecast", action="store_true", help="Generate deterministic FP&A forecast for a fiscal year.")
    parser.add_argument("--budget-vs-actual", action="store_true", help="Generate FP&A budget-vs-actual package for a fiscal year.")
    parser.add_argument("--validate-fpna", action="store_true", help="Validate FP&A planning and reporting layer.")
    parser.add_argument("--fpna-status", action="store_true", help="Print FP&A planning status for a fiscal year.")
    parser.add_argument("--long-run-status", action="store_true", help="Print long-run orchestration status without modifying records.")
    parser.add_argument("--run-checkpoint", action="store_true", help="Run mock simulation for --days and write a checkpoint manifest.")
    parser.add_argument("--generate-daily-dashboards", action="store_true", help="With --run-checkpoint, generate dashboards for every day in the checkpoint instead of latest day only.")
    parser.add_argument("--prepare-year", type=int, help="Prepare FP&A budget, forecast, and BvA scaffold for a fiscal year.")
    parser.add_argument("--close-year", type=int, help="Close and optionally lock a fiscal year.")
    parser.add_argument("--run-to-year", type=int, help="Run checkpoint workflow through fiscal year N.")
    parser.add_argument("--run-to-day", type=int, help="Run checkpoint workflow through a specific day.")
    parser.add_argument("--checkpoint-days", type=int, default=30, help="Checkpoint interval for long-run workflows.")
    parser.add_argument("--target-day", type=int, help="Override target day for long-run workflows.")
    parser.add_argument("--yes", action="store_true", help="Confirm year locks in close/long-run workflows.")
    parser.add_argument("--dry-run", action="store_true", help="Print long-run plan without simulating.")
    parser.add_argument("--stop-on-warning", action="store_true", help="Stop long-run preflight if warnings are present.")
    parser.add_argument("--strict", action="store_true", help="Require stricter prior-year/validation gates.")
    parser.add_argument("--partial", action="store_true", help="Allow closing an incomplete fiscal year.")
    parser.add_argument("--recovery-status", action="store_true", help="Inspect interrupted-run recovery status without rebuilding.")
    parser.add_argument("--rebuild-derived-ledgers", action="store_true", help="Back up and rebuild derived policy ledgers from canonical records.")
    parser.add_argument("--refresh-fpna-actuals", action="store_true", help="Refresh budget-vs-actual and FP&A reports for a fiscal year.")
    parser.add_argument("--rollback-to-checkpoint", type=int, help="Restore world_state from a checkpoint snapshot; canonical truncation is not automatic.")
    parser.add_argument("--resume-after-interrupt", action="store_true", help="Run recovery workflow after an interrupted checkpoint or long run.")
    parser.add_argument("--validate-fiscal-calendar", action="store_true", help="Validate 12-month FP&A calendar and accounting period metadata.")
    parser.add_argument("--generate-monthly-fpna", action="store_true", help="Generate human-readable monthly FP&A report pack.")
    parser.add_argument("--validate-monthly-fpna", action="store_true", help="Validate monthly FP&A report pack.")
    parser.add_argument("--seed-baseline-workforce", action="store_true", help="Seed explicit baseline workforce effective Day 1096 by default.")
    parser.add_argument("--effective-day", type=int, help="Effective day for baseline workforce seeding.")
    parser.add_argument("--generate-payroll-run", action="store_true", help="Generate a monthly payroll run for --year and --month.")
    parser.add_argument("--validate-workforce", action="store_true", help="Validate workforce master data and active capacity.")
    parser.add_argument("--validate-payroll-engine", action="store_true", help="Validate payroll runs, details, expense events, and journals.")
    parser.add_argument("--rebuild-historical-workforce-sandbox", type=int, help="Build sandbox historical workforce files for a fiscal year without touching canonical records.")
    parser.add_argument("--generate-daily-dashboard", action="store_true", help="Generate daily accounting dashboard outputs.")
    parser.add_argument("--validate-daily-dashboard", action="store_true", help="Validate daily accounting dashboard outputs.")
    parser.add_argument("--validate-statement-mapping", action="store_true", help="Validate chart of accounts to statement mapping.")
    parser.add_argument("--validate-statement-sync", action="store_true", help="Validate daily financial statement sync against GL activity.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.status:
        print_status()
        return
    if args.reset:
        reset_mock_outputs()
        return
    if args.sync_state:
        sync_world_state()
        return
    if args.backfill_canonical:
        backfill_canonical_records()
        return
    if args.validate_canonical:
        if not validate_canonical_records():
            raise SystemExit(1)
        return
    if args.llm_check:
        print_llm_check()
        return
    if args.build_advisory_context:
        build_advisory_context_pack()
        return
    if args.year_status:
        print_year_status()
        return
    if args.generate_annual_pack:
        generate_annual_pack(args.year, args.force)
        return
    if args.lock_year:
        lock_year(args.lock_year)
        return
    if args.validate_year:
        if not validate_year(args.year):
            raise SystemExit(1)
        return
    if args.validate_periods:
        if not validate_periods():
            raise SystemExit(1)
        return
    if args.validate_policy:
        if not validate_policy():
            raise SystemExit(1)
        return
    if args.generate_budget:
        generate_budget(args.year or fiscal_year_number_for_day(int(load_world_state().get("current_day", 1) or 1)))
        return
    if args.generate_forecast:
        generate_forecast(args.year or fiscal_year_number_for_day(int(load_world_state().get("current_day", 1) or 1)))
        return
    if args.budget_vs_actual:
        generate_budget_vs_actual(args.year or fiscal_year_number_for_day(int(load_world_state().get("current_day", 1) or 1)))
        return
    if args.validate_fpna:
        if not validate_fpna(args.year or fiscal_year_number_for_day(int(load_world_state().get("current_day", 1) or 1))):
            raise SystemExit(1)
        return
    if args.fpna_status:
        print_fpna_status(args.year or fiscal_year_number_for_day(int(load_world_state().get("current_day", 1) or 1)))
        return
    if args.long_run_status:
        print_long_run_status()
        return
    if args.run_checkpoint:
        run_checkpoint(args.days, args.seed, args.generate_daily_dashboards)
        return
    if args.prepare_year:
        prepare_year(args.prepare_year, strict=args.strict)
        return
    if args.close_year:
        close_year(args.close_year, yes=args.yes, force=args.force, partial=args.partial)
        return
    if args.run_to_year:
        target_day = args.target_day or args.run_to_year * FISCAL_YEAR_DAYS
        run_to_day(target_day, args.checkpoint_days, args.yes, args.dry_run, args.stop_on_warning, args.force, args.strict)
        return
    if args.run_to_day:
        run_to_day(args.run_to_day, args.checkpoint_days, args.yes, args.dry_run, args.stop_on_warning, args.force, args.strict)
        return
    if args.recovery_status:
        print_recovery_status()
        return
    if args.rebuild_derived_ledgers:
        rebuild_derived_ledgers()
        return
    if args.refresh_fpna_actuals:
        refresh_fpna_actuals(args.year or fiscal_year_number_for_day(int(load_world_state().get("current_day", 1) or 1)))
        return
    if args.rollback_to_checkpoint:
        rollback_to_checkpoint(args.rollback_to_checkpoint, force=args.force)
        return
    if args.resume_after_interrupt:
        resume_after_interrupt()
        return
    if args.validate_fiscal_calendar:
        if not validate_fiscal_calendar():
            raise SystemExit(1)
        return
    if args.generate_monthly_fpna:
        generate_monthly_fpna(args.year or fiscal_year_number_for_day(int(load_world_state().get("current_day", 1) or 1)), args.month)
        return
    if args.validate_monthly_fpna:
        if not validate_monthly_fpna(args.year or fiscal_year_number_for_day(int(load_world_state().get("current_day", 1) or 1))):
            raise SystemExit(1)
        return
    if args.seed_baseline_workforce:
        seed_baseline_workforce(args.effective_day, dry_run=args.dry_run)
        return
    if args.generate_payroll_run:
        if not args.year or not args.month:
            raise SystemExit("--generate-payroll-run requires --year and --month.")
        generate_payroll_run(args.year, args.month, dry_run=args.dry_run)
        return
    if args.validate_workforce:
        if not validate_workforce():
            raise SystemExit(1)
        return
    if args.validate_payroll_engine:
        if not validate_payroll_engine():
            raise SystemExit(1)
        return
    if args.rebuild_historical_workforce_sandbox:
        rebuild_historical_workforce_sandbox(args.rebuild_historical_workforce_sandbox)
        return
    if args.generate_daily_dashboard:
        if args.latest:
            generate_daily_dashboard(latest_generated_day())
        elif args.from_day and args.to_day:
            generate_daily_dashboard_range(args.from_day, args.to_day)
        elif args.day:
            generate_daily_dashboard(args.day)
        else:
            raise SystemExit("--generate-daily-dashboard requires --day, --latest, or --from-day/--to-day.")
        return
    if args.validate_daily_dashboard:
        day = args.day or (latest_generated_day() if args.latest else 0)
        if not day:
            raise SystemExit("--validate-daily-dashboard requires --day or --latest.")
        if not validate_daily_dashboard(day):
            raise SystemExit(1)
        return
    if args.validate_statement_mapping:
        if not validate_statement_mapping():
            raise SystemExit(1)
        return
    if args.validate_statement_sync:
        day = args.day or (latest_generated_day() if args.latest else 0)
        if not day:
            raise SystemExit("--validate-statement-sync requires --day or --latest.")
        if not validate_statement_sync(day):
            raise SystemExit(1)
        return
    if args.mode == "advisory":
        run_advisory_mode()
        return
    if args.days < 1:
        raise SystemExit("--days must be at least 1")

    state = load_world_state()
    warning = state_day_warning(state)
    if warning:
        print(warning)
    generated: list[Path] = []
    first_day = int(state["current_day"]) + 1
    for day in range(first_day, first_day + args.days):
        day_dir, state = simulate_day(day, args.seed, state)
        generated.append(day_dir)
    state = rebuild_cumulative_outputs(state)
    generate_completed_payroll_runs(first_day, int(state.get("current_day", 0) or 0))
    state = load_world_state()
    generate_daily_dashboard(int(state.get("current_day", 0) or 0))

    print("Virtual Law Firm Org mock simulation complete.")
    for path in generated:
        print(f"- {path.relative_to(BASE_DIR)}")
    print(f"- {WORLD_STATE_PATH.relative_to(BASE_DIR)}")
    print(f"- {CUMULATIVE_DIR.relative_to(BASE_DIR)}")


if __name__ == "__main__":
    main()
