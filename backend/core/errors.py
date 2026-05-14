class CyberTownError(Exception):
    """Base exception for Cyber Town backend errors."""


class RegistryDataError(CyberTownError):
    """Raised when registry source data is missing or malformed."""


class UnknownNPCError(CyberTownError):
    """Raised when an NPC id is not present in the registry."""
