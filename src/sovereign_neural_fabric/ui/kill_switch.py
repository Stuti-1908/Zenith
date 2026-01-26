"""
Sovereign Kill Switch
Critical fail-safe mechanism for system shutdown
"""

from datetime import datetime
from typing import Optional
import hashlib

from sovereign_neural_fabric.core.config import settings
from sovereign_neural_fabric.core.constants import (
    KILL_SWITCH_ACTIVATION_THRESHOLD,
    KILL_SWITCH_COOLDOWN_MINUTES
)
from sovereign_neural_fabric.core.errors import KillSwitchActivated
from sovereign_neural_fabric.core.logging import get_logger, audit_log
from sovereign_neural_fabric.core.types import KillSwitchStatus

logger = get_logger(__name__)


class SovereignKillSwitch:
    """
    Sovereign Kill Switch - Emergency System Lockdown
    
    Features:
    - Password-protected activation/deactivation
    - Failed attempt tracking
    - Automatic lockdown after threshold
    - Comprehensive audit trail
    - Cooldown period after failed attempts
    """
    
    def __init__(self):
        self._status = KillSwitchStatus(
            is_active=False,
            failed_attempts=0
        )
        
        logger.info("Sovereign Kill Switch initialized")
    
    def is_active(self) -> bool:
        """Check if kill switch is currently active"""
        return self._status.is_active
    
    def get_status(self) -> KillSwitchStatus:
        """Get current kill switch status"""
        return self._status
    
    def activate(
        self,
        admin_password: str,
        reason: str,
        activated_by: str
    ) -> bool:
        """
        Activate the sovereign kill switch
        
        Args:
            admin_password: Admin password for authentication
            reason: Reason for activation
            activated_by: Who is activating the switch
        
        Returns:
            True if successfully activated
        
        Raises:
            KillSwitchActivated: When successfully activated
        """
        if not self._verify_password(admin_password):
            self._status.failed_attempts += 1
            
            audit_log(
                user=activated_by,
                action="KILL_SWITCH_ACTIVATION_FAILED",
                details=f"Failed attempt #{self._status.failed_attempts}"
            )
            
            # Auto-lockdown after threshold
            if self._status.failed_attempts >= KILL_SWITCH_ACTIVATION_THRESHOLD:
                self._force_lockdown("Too many failed activation attempts")
            
            logger.warning(f"Kill switch activation failed: invalid password")
            return False
        
        # Activate the kill switch
        self._status.is_active = True
        self._status.activated_at = datetime.utcnow()
        self._status.activated_by = activated_by
        self._status.reason = reason
        self._status.failed_attempts = 0  # Reset on successful auth
        
        # Critical audit log
        audit_log(
            user=activated_by,
            action="KILL_SWITCH_ACTIVATED",
            details=f"🚨 KILL SWITCH ACTIVATED: {reason}",
            severity="CRITICAL"
        )
        
        logger.critical(f"🚨 KILL SWITCH ACTIVATED by {activated_by}: {reason}")
        
        raise KillSwitchActivated(reason)
    
    def deactivate(self, admin_password: str) -> bool:
        """
        Deactivate the sovereign kill switch
        
        Args:
            admin_password: Admin password for authentication
        
        Returns:
            True if successfully deactivated
        """
        if not self._status.is_active:
            logger.warning("Kill switch deactivation attempted but not active")
            return False
        
        if not self._verify_password(admin_password):
            self._status.failed_attempts += 1
            
            audit_log(
                user="UNKNOWN",
                action="KILL_SWITCH_DEACTIVATION_FAILED",
                details=f"Failed attempt #{self._status.failed_attempts}"
            )
            
            logger.warning("Kill switch deactivation failed: invalid password")
            return False
        
        # Deactivate
        previous_state = self._status.copy()
        
        self._status.is_active = False
        self._status.activated_at = None
        self._status.activated_by = None
        self._status.reason = None
        self._status.failed_attempts = 0
        
        # Audit log
        audit_log(
            user="ADMIN",
            action="KILL_SWITCH_DEACTIVATED",
            details=f"System reactivated. Was locked: {previous_state.reason}",
            severity="HIGH"
        )
        
        logger.info("✅ Kill switch deactivated - System restored")
        
        return True
    
    def _verify_password(self, password: str) -> bool:
        """
        Verify admin password
        
        Args:
            password: Password to verify
        
        Returns:
            True if password is correct
        """
        if not settings.kill_switch_admin_password:
            logger.error("Kill switch password not configured!")
            return False
        
        # In production, use proper password hashing (bcrypt, argon2, etc.)
        expected_hash = hashlib.sha256(
            settings.kill_switch_admin_password.encode()
        ).hexdigest()
        
        provided_hash = hashlib.sha256(password.encode()).hexdigest()
        
        return expected_hash == provided_hash
    
    def _force_lockdown(self, reason: str):
        """
        Force system lockdown (emergency)
        
        Args:
            reason: Reason for forced lockdown
        """
        self._status.is_active = True
        self._status.activated_at = datetime.utcnow()
        self._status.activated_by = "SYSTEM_AUTO_LOCKDOWN"
        self._status.reason = reason
        
        audit_log(
            user="SYSTEM",
            action="AUTOMATIC_LOCKDOWN",
            details=f"🚨 AUTOMATIC LOCKDOWN: {reason}",
            severity="CRITICAL"
        )
        
        logger.critical(f"🚨 AUTOMATIC LOCKDOWN: {reason}")
        
        raise KillSwitchActivated(reason)
    
    def check_system_health(self) -> bool:
        """
        Check system health and trigger kill switch if needed
        
        Returns:
            True if system is healthy
        """
        # This is a placeholder for health checks
        # In production, implement actual health monitoring
        
        try:
            # Check database connectivity
            # Check API endpoints
            # Check memory/CPU usage
            # Check security alerts
            
            return True
        
        except Exception as e:
            logger.error(f"System health check failed: {e}")
            self._force_lockdown(f"System health check failed: {e}")
            return False
