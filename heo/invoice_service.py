"""
Invoice Service Module
======================

Handles all invoice-related business logic including:
- Status automation (business days calculation)
- Manual status updates
- Invoice lifecycle management
- Status validation and rules

Author: HEO System Development Team
Version: 2.0
"""

from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple
from enum import Enum
import logging

from .db import get_connection

logger = logging.getLogger(__name__)


class InvoiceStatus(str, Enum):
    """Invoice status enumeration."""
    PENDING = "Pending"
    PAID = "Paid"
    CANCELLED = "Cancelled"


class StatusChangeSource(str, Enum):
    """Source of status change."""
    MANUAL = "manual"
    AUTOMATIC = "automatic"


class BusinessDayCalculator:
    """
    Utility class for business day calculations.
    Excludes weekends (Saturday=5, Sunday=6).
    """
    
    @staticmethod
    def is_weekend(date: datetime) -> bool:
        """
        Check if a date falls on a weekend.
        
        Args:
            date: Date to check
            
        Returns:
            True if weekend, False otherwise
        """
        return date.weekday() in (5, 6)  # Saturday=5, Sunday=6
    
    @staticmethod
    def add_business_days(start_date: datetime, days: int) -> datetime:
        """
        Add business days to a date (excluding weekends).
        
        Args:
            start_date: Starting date
            days: Number of business days to add
            
        Returns:
            New date after adding business days
        """
        current = start_date
        remaining = days
        
        while remaining > 0:
            current += timedelta(days=1)
            if not BusinessDayCalculator.is_weekend(current):
                remaining -= 1
        
        return current
    
    @staticmethod
    def count_business_days(start_date: datetime, end_date: datetime) -> int:
        """
        Count business days between two dates (excluding weekends).
        
        Args:
            start_date: Start date
            end_date: End date
            
        Returns:
            Number of business days
        """
        if start_date > end_date:
            return 0
        
        count = 0
        current = start_date
        
        while current <= end_date:
            if not BusinessDayCalculator.is_weekend(current):
                count += 1
            current += timedelta(days=1)
        
        return count
    
    @staticmethod
    def get_business_days_since(start_date: datetime) -> int:
        """
        Get business days since a date until now.
        
        Args:
            start_date: Start date
            
        Returns:
            Number of business days since start date
        """
        now = datetime.utcnow()
        return BusinessDayCalculator.count_business_days(start_date, now)


class InvoiceStatusManager:
    """
    Manages invoice status changes and automation rules.
    """
    
    AUTO_CANCEL_BUSINESS_DAYS = 15
    
    @staticmethod
    def can_auto_cancel(invoice: Dict[str, Any]) -> Tuple[bool, Optional[int]]:
        """
        Check if an invoice can be auto-cancelled.
        
        Args:
            invoice: Invoice record
            
        Returns:
            Tuple of (can_cancel, days_elapsed)
        """
        # Only auto-cancel Pending invoices
        if invoice.get("status") != InvoiceStatus.PENDING.value:
            return False, None
        
        # Check if manually locked
        if invoice.get("status_locked", False):
            return False, None
        
        # Parse created date
        try:
            created_str = invoice.get("created_at", "")
            created_date = datetime.strptime(created_str[:19], '%Y-%m-%d %H:%M:%S')
        except (ValueError, TypeError):
            logger.error(f"Invalid created_at date for invoice {invoice.get('id')}")
            return False, None
        
        # Count business days
        days_elapsed = BusinessDayCalculator.get_business_days_since(created_date)
        
        # Check if threshold exceeded
        can_cancel = days_elapsed >= InvoiceStatusManager.AUTO_CANCEL_BUSINESS_DAYS
        
        return can_cancel, days_elapsed
    
    @staticmethod
    def get_days_until_auto_cancel(invoice: Dict[str, Any]) -> Optional[int]:
        """
        Get remaining business days until auto-cancel.
        
        Args:
            invoice: Invoice record
            
        Returns:
            Days remaining, or None if not applicable
        """
        # Support passing either an invoice dict OR an invoice id (int/str)
        if not hasattr(invoice, "get"):
            # treat as invoice id
            try:
                invoice_id = int(invoice)
            except Exception:
                return None
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT * FROM invoices WHERE id = ?", (invoice_id,))
            row = cur.fetchone()
            conn.close()
            if not row:
                return None
            invoice = dict(row)

        if invoice.get("status") != InvoiceStatus.PENDING.value:
            return None

        if invoice.get("status_locked", False):
            return None
        
        try:
            created_str = invoice.get("created_at", "")
            created_date = datetime.strptime(created_str[:19], '%Y-%m-%d %H:%M:%S')
        except (ValueError, TypeError):
            return None
        
        days_elapsed = BusinessDayCalculator.get_business_days_since(created_date)
        days_remaining = InvoiceStatusManager.AUTO_CANCEL_BUSINESS_DAYS - days_elapsed
        
        return max(0, days_remaining)
    
    @staticmethod
    def update_status(
        invoice_id: int,
        new_status: str,
        source: str = StatusChangeSource.MANUAL.value,
        lock_status: bool = False
    ) -> Dict[str, Any]:
        """
        Update invoice status with proper validation.
        
        Args:
            invoice_id: Invoice ID
            new_status: New status value
            source: Source of change (manual/automatic)
            lock_status: Whether to lock status from auto-updates
            
        Returns:
            Dictionary with success status and message
        """
        try:
            # Validate status
            if new_status not in [s.value for s in InvoiceStatus]:
                logger.error(f"Invalid status: {new_status}")
                return {
                    "success": False,
                    "message": f"Invalid status: {new_status}"
                }
            
            conn = get_connection()
            cur = conn.cursor()
            
            # Get current invoice
            cur.execute("SELECT * FROM invoices WHERE id = ?", (invoice_id,))
            row = cur.fetchone()
            
            if not row:
                logger.error(f"Invoice {invoice_id} not found")
                conn.close()
                return {
                    "success": False,
                    "message": f"Invoice {invoice_id} not found"
                }
            
            invoice = dict(row)
            
            # Check if status is locked
            if invoice.get("status_locked", False) and source == StatusChangeSource.AUTOMATIC.value:
                logger.info(f"Invoice {invoice_id} is locked, skipping automatic update")
                conn.close()
                return {
                    "success": False,
                    "message": "Invoice status is locked"
                }
            
            # Update status
            now = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
            
            cur.execute("""
                UPDATE invoices 
                SET status = ?,
                    status_locked = ?,
                    status_changed_at = ?,
                    status_change_source = ?,
                    updated_at = ?
                WHERE id = ?
            """, (new_status, 1 if lock_status else 0, now, source, now, invoice_id))
            
            conn.commit()
            conn.close()
            
            logger.info(
                f"Invoice {invoice_id} status changed: "
                f"{invoice.get('status')} → {new_status} (source: {source})"
            )
            
            return {
                "success": True,
                "message": f"Invoice status updated to {new_status}",
                "invoice_id": invoice_id,
                "old_status": invoice.get("status"),
                "new_status": new_status
            }
            
        except Exception as e:
            logger.error(f"Error updating invoice status: {e}")
            return {
                "success": False,
                "message": f"Error: {str(e)}"
            }
    
    @staticmethod
    def auto_cancel_pending_invoices() -> Dict[str, Any]:
        """
        Automatically cancel pending invoices that exceeded business day threshold.
        
        Returns:
            Dictionary with results (count, invoice_ids)
        """
        try:
            conn = get_connection()
            cur = conn.cursor()
            
            # Get all pending, unlocked invoices
            cur.execute("""
                SELECT * FROM invoices 
                WHERE status = ? 
                AND (status_locked IS NULL OR status_locked = 0)
            """, (InvoiceStatus.PENDING.value,))
            
            pending_invoices = [dict(row) for row in cur.fetchall()]
            conn.close()
            
            cancelled_ids = []
            
            for invoice in pending_invoices:
                can_cancel, days_elapsed = InvoiceStatusManager.can_auto_cancel(invoice)
                
                if can_cancel:
                    result = InvoiceStatusManager.update_status(
                        invoice["id"],
                        InvoiceStatus.CANCELLED.value,
                        source=StatusChangeSource.AUTOMATIC.value,
                        lock_status=False
                    )
                    
                    if result["success"]:
                        cancelled_ids.append(invoice["id"])
                        logger.info(
                            f"Auto-cancelled invoice #{invoice.get('invoice_number')} "
                            f"after {days_elapsed} business days"
                        )
            
            return {
                "success": True,
                "cancelled_count": len(cancelled_ids),
                "invoice_ids": cancelled_ids,
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error in auto-cancel job: {e}")
            return {
                "success": False,
                "error": str(e),
                "cancelled_count": 0,
                "invoice_ids": []
            }
    
    @staticmethod
    def get_status_statistics() -> Dict[str, int]:
        """
        Get invoice count by status.
        
        Returns:
            Dictionary with status counts
        """
        try:
            conn = get_connection()
            cur = conn.cursor()
            
            stats = {}
            
            for status in InvoiceStatus:
                cur.execute(
                    "SELECT COUNT(*) as count FROM invoices WHERE status = ?",
                    (status.value,)
                )
                result = cur.fetchone()
                stats[status.value] = result["count"] if result else 0
            
            conn.close()
            return stats
            
        except Exception as e:
            logger.error(f"Error getting status statistics: {e}")
            return {status.value: 0 for status in InvoiceStatus}


class InvoiceFilter:
    """
    Handles invoice filtering and search.
    """
    
    @staticmethod
    def apply_filters(
        invoices: List[Dict[str, Any]],
        status_filter: Optional[str] = None,
        search_query: Optional[str] = None,
        sort_by: str = "created_at",
        sort_order: str = "desc"
    ) -> List[Dict[str, Any]]:
        """
        Apply filters and sorting to invoices.
        
        Args:
            invoices: List of invoice records
            status_filter: Filter by status
            search_query: Search in invoice number or client name
            sort_by: Field to sort by
            sort_order: Sort order (asc/desc)
            
        Returns:
            Filtered and sorted invoice list
        """
        filtered = invoices.copy()
        
        # Status filter
        if status_filter and status_filter != "All":
            filtered = [inv for inv in filtered if inv.get("status") == status_filter]
        
        # Search filter
        if search_query:
            search_lower = search_query.lower()
            filtered = [
                inv for inv in filtered
                if search_lower in inv.get("invoice_number", "").lower()
                or search_lower in inv.get("client_name", "").lower()
            ]
        
        # Sorting
        reverse = sort_order.lower() == "desc"
        
        try:
            if sort_by == "created_at":
                filtered.sort(
                    key=lambda x: x.get("created_at", ""),
                    reverse=reverse
                )
            elif sort_by == "total":
                filtered.sort(
                    key=lambda x: float(x.get("total", 0)),
                    reverse=reverse
                )
            elif sort_by == "invoice_number":
                filtered.sort(
                    key=lambda x: x.get("invoice_number", ""),
                    reverse=reverse
                )
            elif sort_by == "client_name":
                filtered.sort(
                    key=lambda x: x.get("client_name", ""),
                    reverse=reverse
                )
        except Exception as e:
            logger.error(f"Error sorting invoices: {e}")
        
        return filtered
    
    @staticmethod
    def paginate(
        invoices: List[Dict[str, Any]],
        page: int = 1,
        per_page: int = 10
    ) -> Tuple[List[Dict[str, Any]], int]:
        """
        Paginate invoice list.
        
        Args:
            invoices: List of invoices
            page: Page number (1-indexed)
            per_page: Items per page
            
        Returns:
            Tuple of (paginated_list, total_pages)
        """
        total = len(invoices)
        total_pages = (total + per_page - 1) // per_page
        
        start = (page - 1) * per_page
        end = start + per_page
        
        paginated = invoices[start:end]
        
        return paginated, total_pages
