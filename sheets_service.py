"""
Google Sheets Integration Service
Handles all read/write operations with Google Sheets
"""
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from typing import List, Dict, Any, Optional
from datetime import datetime
import json
import time
from config import settings


class GoogleSheetsService:
    """Service for Google Sheets operations with retry logic"""

    SCOPES = ['https://www.googleapis.com/auth/spreadsheets']

    # Sheet tab names
    EXPENSES_TAB = "Expenses"
    INCOME_TAB = "Income"
    BUDGETS_TAB = "Budgets"
    GOALS_TAB = "Goals"
    META_TAB = "Meta"

    def __init__(self):
        self.spreadsheet_id = settings.google_sheets_spreadsheet_id
        self.service = self._get_service()
        self._ensure_sheet_structure()

    def _get_service(self):
        """Initialize Google Sheets API service"""
        try:
            credentials = Credentials.from_service_account_file(
                settings.google_application_credentials,
                scopes=self.SCOPES
            )
            service = build('sheets', 'v4', credentials=credentials)
            return service
        except Exception as e:
            raise Exception(f"Failed to initialize Google Sheets service: {str(e)}")

    def _ensure_sheet_structure(self):
        """Ensure all required tabs and headers exist"""
        try:
            # Check existing sheets
            sheet_metadata = self.service.spreadsheets().get(
                spreadsheetId=self.spreadsheet_id
            ).execute()

            existing_sheets = {sheet['properties']['title'] 
                             for sheet in sheet_metadata.get('sheets', [])}

            # Create missing sheets
            required_sheets = {
                self.EXPENSES_TAB: self._get_expense_headers(),
                self.INCOME_TAB: self._get_income_headers(),
                self.BUDGETS_TAB: self._get_budget_headers(),
                self.GOALS_TAB: self._get_goal_headers(),
                self.META_TAB: self._get_meta_headers()
            }

            for sheet_name, headers in required_sheets.items():
                if sheet_name not in existing_sheets:
                    self._create_sheet_with_headers(sheet_name, headers)

        except HttpError as e:
            print(f"Error ensuring sheet structure: {e}")

    def _create_sheet_with_headers(self, sheet_name: str, headers: List[str]):
        """Create a new sheet with headers"""
        try:
            # Add sheet
            request = {
                'addSheet': {
                    'properties': {'title': sheet_name}
                }
            }
            self.service.spreadsheets().batchUpdate(
                spreadsheetId=self.spreadsheet_id,
                body={'requests': [request]}
            ).execute()

            # Add headers
            self.service.spreadsheets().values().update(
                spreadsheetId=self.spreadsheet_id,
                range=f"{sheet_name}!A1",
                valueInputOption='RAW',
                body={'values': [headers]}
            ).execute()

            print(f"✅ Created sheet: {sheet_name}")
        except Exception as e:
            print(f"Error creating sheet {sheet_name}: {e}")

    @staticmethod
    def _get_expense_headers() -> List[str]:
        return ["Date", "Time", "Amount", "Currency", "Category", "Subcategory",
                "Description", "Vendor", "PaymentMethod", "Tags", "ReceiptURL",
                "CreatedAt", "UpdatedAt", "Source"]

    @staticmethod
    def _get_income_headers() -> List[str]:
        return ["Date", "Time", "Amount", "Currency", "SourceName", "Notes",
                "Tags", "CreatedAt", "UpdatedAt", "Source"]

    @staticmethod
    def _get_budget_headers() -> List[str]:
        return ["Month", "Category", "BudgetAmount", "Notes", "CreatedAt", "UpdatedAt"]

    @staticmethod
    def _get_goal_headers() -> List[str]:
        return ["GoalName", "TargetAmount", "TargetDate", "CurrentProgress",
                "Priority", "Notes", "Status", "CreatedAt", "UpdatedAt"]

    @staticmethod
    def _get_meta_headers() -> List[str]:
        return ["Version", "LastReconciledAt", "SheetOwnerEmail", "ServiceAccountEmail"]

    def _retry_request(self, func, max_retries=3, delay=1):
        """Retry logic for API requests"""
        for attempt in range(max_retries):
            try:
                return func()
            except HttpError as e:
                if attempt == max_retries - 1:
                    raise
                if e.resp.status in [429, 500, 503]:
                    time.sleep(delay * (2 ** attempt))
                else:
                    raise

    def append_expense(self, expense_data: Dict[str, Any]) -> Dict[str, Any]:
        """Append expense row to Expenses sheet"""
        now = datetime.now().isoformat()

        row = [
            expense_data.get("date", datetime.now().strftime("%Y-%m-%d")),
            expense_data.get("time", datetime.now().strftime("%H:%M:%S")),
            expense_data.get("amount"),
            expense_data.get("currency", settings.default_currency),
            expense_data.get("category", "Other Expense"),
            expense_data.get("subcategory", ""),
            expense_data.get("description", ""),
            expense_data.get("vendor", ""),
            expense_data.get("payment_method", ""),
            ",".join(expense_data.get("tags", [])),
            expense_data.get("receipt_url", ""),
            now,
            now,
            expense_data.get("source", "chat")
        ]

        def append_func():
            return self.service.spreadsheets().values().append(
                spreadsheetId=self.spreadsheet_id,
                range=f"{self.EXPENSES_TAB}!A:N",
                valueInputOption='USER_ENTERED',
                insertDataOption='INSERT_ROWS',
                body={'values': [row]}
            ).execute()

        result = self._retry_request(append_func)

        return {
            "success": True,
            "sheet": self.EXPENSES_TAB,
            "row_added": result.get('updates', {}).get('updatedRange'),
            "data": expense_data,
            "timestamp": now
        }

    def append_income(self, income_data: Dict[str, Any]) -> Dict[str, Any]:
        """Append income row to Income sheet"""
        now = datetime.now().isoformat()

        row = [
            income_data.get("date", datetime.now().strftime("%Y-%m-%d")),
            income_data.get("time", datetime.now().strftime("%H:%M:%S")),
            income_data.get("amount"),
            income_data.get("currency", settings.default_currency),
            income_data.get("source_name", ""),
            income_data.get("notes", ""),
            ",".join(income_data.get("tags", [])),
            now,
            now,
            income_data.get("source", "chat")
        ]

        def append_func():
            return self.service.spreadsheets().values().append(
                spreadsheetId=self.spreadsheet_id,
                range=f"{self.INCOME_TAB}!A:J",
                valueInputOption='USER_ENTERED',
                insertDataOption='INSERT_ROWS',
                body={'values': [row]}
            ).execute()

        result = self._retry_request(append_func)

        return {
            "success": True,
            "sheet": self.INCOME_TAB,
            "row_added": result.get('updates', {}).get('updatedRange'),
            "data": income_data,
            "timestamp": now
        }

    def read_range(self, range_name: str) -> List[List[Any]]:
        """Read data from a specific range"""
        def read_func():
            result = self.service.spreadsheets().values().get(
                spreadsheetId=self.spreadsheet_id,
                range=range_name
            ).execute()
            return result.get('values', [])

        return self._retry_request(read_func)

    def get_monthly_data(self, month: str) -> Dict[str, List[List[Any]]]:
        """Get all data for a specific month (YYYY-MM format)"""
        expenses = self.read_range(f"{self.EXPENSES_TAB}!A2:N")
        income = self.read_range(f"{self.INCOME_TAB}!A2:J")

        # Filter by month
        filtered_expenses = [row for row in expenses if row and row[0].startswith(month)]
        filtered_income = [row for row in income if row and row[0].startswith(month)]

        return {
            "expenses": filtered_expenses,
            "income": filtered_income,
            "month": month
        }

    def update_budget(self, budget_data: Dict[str, Any]) -> Dict[str, Any]:
        """Update or create budget entry"""
        budgets = self.read_range(f"{self.BUDGETS_TAB}!A2:F")
        month = budget_data.get("month")
        category = budget_data.get("category")

        # Find existing budget
        row_index = None
        for idx, row in enumerate(budgets):
            if len(row) >= 2 and row[0] == month and row[1] == category:
                row_index = idx + 2  # +2 for header and 0-indexing
                break

        now = datetime.now().isoformat()
        new_row = [
            month,
            category,
            budget_data.get("budget_amount"),
            budget_data.get("notes", ""),
            budgets[row_index - 2][4] if row_index else now,  # Keep original CreatedAt
            now
        ]

        if row_index:
            # Update existing
            self.service.spreadsheets().values().update(
                spreadsheetId=self.spreadsheet_id,
                range=f"{self.BUDGETS_TAB}!A{row_index}:F{row_index}",
                valueInputOption='USER_ENTERED',
                body={'values': [new_row]}
            ).execute()
            action = "updated"
        else:
            # Append new
            self.service.spreadsheets().values().append(
                spreadsheetId=self.spreadsheet_id,
                range=f"{self.BUDGETS_TAB}!A:F",
                valueInputOption='USER_ENTERED',
                insertDataOption='INSERT_ROWS',
                body={'values': [new_row]}
            ).execute()
            action = "created"

        return {
            "success": True,
            "action": action,
            "data": budget_data,
            "timestamp": now
        }

    def update_goal(self, goal_data: Dict[str, Any]) -> Dict[str, Any]:
        """Update or create goal entry"""
        goals = self.read_range(f"{self.GOALS_TAB}!A2:I")
        goal_name = goal_data.get("goal_name")

        # Find existing goal
        row_index = None
        for idx, row in enumerate(goals):
            if len(row) >= 1 and row[0] == goal_name:
                row_index = idx + 2
                break

        now = datetime.now().isoformat()
        new_row = [
            goal_name,
            goal_data.get("target_amount"),
            goal_data.get("target_date"),
            goal_data.get("current_progress", 0),
            goal_data.get("priority", "medium"),
            goal_data.get("notes", ""),
            goal_data.get("status", "active"),
            goals[row_index - 2][7] if row_index else now,
            now
        ]

        if row_index:
            self.service.spreadsheets().values().update(
                spreadsheetId=self.spreadsheet_id,
                range=f"{self.GOALS_TAB}!A{row_index}:I{row_index}",
                valueInputOption='USER_ENTERED',
                body={'values': [new_row]}
            ).execute()
            action = "updated"
        else:
            self.service.spreadsheets().values().append(
                spreadsheetId=self.spreadsheet_id,
                range=f"{self.GOALS_TAB}!A:I",
                valueInputOption='USER_ENTERED',
                insertDataOption='INSERT_ROWS',
                body={'values': [new_row]}
            ).execute()
            action = "created"

        return {
            "success": True,
            "action": action,
            "data": goal_data,
            "timestamp": now
        }


# Singleton instance
sheets_service = GoogleSheetsService()
