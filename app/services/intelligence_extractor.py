"""
Intelligence extraction using regex patterns
"""
import re
from typing import List, Set
import logging

logger = logging.getLogger(__name__)


class IntelligenceExtractor:
    """Extract intelligence using regex patterns"""
    
    # Regex patterns
    PATTERNS = {
        "ifsc": r"\b[A-Z]{4}0[A-Z0-9]{6}\b",
        "account_number": r"\b\d{9,18}\b",
        "upi_generic": r"\b[\w\.\-]+@(?:paytm|phonepe|googlepay|ybl|okhdfcbank|okicici|okaxis|oksbi|airtel|freecharge|jiomoney|mobikwik|apl|axl|ibl|icici|yesbank|pnb)\b",
        "upi_simple": r"\b[\w\.\-]+@[\w]+\b",
        "phone_indian": r"(?:\+91|91)?[6-9]\d{9}",
        "url": r"https?://[^\s]+",
        "url_suspicious": r"(?:bit\.ly|tinyurl\.com|goo\.gl|t\.co|ow\.ly|is\.gd|buff\.ly|adf\.ly)/[^\s]+",
    }
    
    SUSPICIOUS_KEYWORDS = [
        "urgent", "immediately", "verify", "blocked", "suspended", "account",
        "OTP", "password", "upi", "bank", "KYC", "update", "confirm",
        "click", "link", "expire", "today", "now", "cashback", "refund",
        "prize", "won", "lottery", "reward", "congratulations", "legal action",
        "arrest", "police", "court", "pay", "payment", "transfer", "send"
    ]
    
    def extract_bank_accounts(self, text: str) -> List[str]:
        """Extract bank account numbers and IFSC codes"""
        accounts = set()
        
        # Extract IFSC codes
        ifsc_matches = re.findall(self.PATTERNS["ifsc"], text, re.IGNORECASE)
        accounts.update(ifsc_matches)
        
        # Extract account numbers (with some validation)
        account_matches = re.findall(self.PATTERNS["account_number"], text)
        # Filter out phone numbers and dates
        for match in account_matches:
            if not (match.startswith('91') or match.startswith('6') or 
                    match.startswith('7') or match.startswith('8') or 
                    match.startswith('9')):
                accounts.add(match)
        
        return list(accounts)
    
    def extract_upi_ids(self, text: str) -> List[str]:
        """Extract UPI IDs"""
        upi_ids = set()
        
        # Try specific UPI patterns first
        specific_matches = re.findall(self.PATTERNS["upi_generic"], text, re.IGNORECASE)
        upi_ids.update(specific_matches)
        
        # If no specific matches, try generic pattern
        if not upi_ids:
            generic_matches = re.findall(self.PATTERNS["upi_simple"], text, re.IGNORECASE)
            # Filter to only include those that look like UPI IDs
            for match in generic_matches:
                if '@' in match and not match.endswith('@gmail.com') and not match.endswith('@yahoo.com'):
                    upi_ids.add(match)
        
        return list(upi_ids)
    
    def extract_phone_numbers(self, text: str) -> List[str]:
        """Extract phone numbers"""
        phones = set()
        
        matches = re.findall(self.PATTERNS["phone_indian"], text)
        for match in matches:
            # Normalize format
            phone = match.replace('+91', '').replace('91', '')
            if len(phone) == 10:
                phones.add(f"+91{phone}")
        
        return list(phones)
    
    def extract_links(self, text: str) -> List[str]:
        """Extract URLs and links"""
        links = set()
        
        # Extract all URLs
        url_matches = re.findall(self.PATTERNS["url"], text, re.IGNORECASE)
        links.update(url_matches)
        
        # Extract suspicious shortened URLs
        suspicious_matches = re.findall(self.PATTERNS["url_suspicious"], text, re.IGNORECASE)
        links.update([f"http://{match}" for match in suspicious_matches])
        
        return list(links)
    
    def extract_keywords(self, text: str) -> List[str]:
        """Extract suspicious keywords"""
        found_keywords = set()
        
        text_lower = text.lower()
        for keyword in self.SUSPICIOUS_KEYWORDS:
            if keyword.lower() in text_lower:
                found_keywords.add(keyword)
        
        return list(found_keywords)
    
    def extract_all(self, text: str) -> dict:
        """Extract all intelligence from text"""
        return {
            "bankAccounts": self.extract_bank_accounts(text),
            "upiIds": self.extract_upi_ids(text),
            "phishingLinks": self.extract_links(text),
            "phoneNumbers": self.extract_phone_numbers(text),
            "suspiciousKeywords": self.extract_keywords(text)
        }
    
    def merge_intelligence(self, intel1: dict, intel2: dict) -> dict:
        """Merge two intelligence dictionaries"""
        merged = {
            "bankAccounts": list(set(intel1.get("bankAccounts", []) + intel2.get("bankAccounts", []))),
            "upiIds": list(set(intel1.get("upiIds", []) + intel2.get("upiIds", []))),
            "phishingLinks": list(set(intel1.get("phishingLinks", []) + intel2.get("phishingLinks", []))),
            "phoneNumbers": list(set(intel1.get("phoneNumbers", []) + intel2.get("phoneNumbers", []))),
            "suspiciousKeywords": list(set(intel1.get("suspiciousKeywords", []) + intel2.get("suspiciousKeywords", [])))
        }
        return merged
