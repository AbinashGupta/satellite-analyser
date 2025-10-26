"""Registry of available parameters."""

from typing import List, Dict, Any

AVAILABLE_PARAMETERS: List[Dict[str, Any]] = [
    {
        "id": "sector_analysis",
        "name": "Sector Analysis",
        "description": "Detect sector headwinds or tailwinds",
    },
    {
        "id": "orderbook_changes",
        "name": "Orderbook Changes",
        "description": "New orders or contract wins",
    },
    {
        "id": "recent_results",
        "name": "Recent Results",
        "description": "Most recent quarterly results analysis",
    },
    {
        "id": "upcoming_results",
        "name": "Upcoming Results",
        "description": "Flag if results expected within 2 weeks",
    },
    {
        "id": "telegram_sentiment",
        "name": "Telegram Sentiment",
        "description": "Gauge sentiment from Telegram discussions",
    },
    {
        "id": "technofunda_report",
        "name": "TechnoFunda Report",
        "description": "Extract signals from research reports",
    },
    {
        "id": "promoter_holding_change",
        "name": "Promoter Holding",
        "description": "Detect promoter shareholding changes",
    },
    {
        "id": "corporate_governance",
        "name": "Corporate Governance",
        "description": "Detect corporate governance issues",
    },
    {
        "id": "geography_expansion",
        "name": "Geography Expansion",
        "description": "New market/geography expansion",
    },
    {
        "id": "product_launch",
        "name": "Product Launch",
        "description": "New product launches",
    },
]


def get_parameter_by_id(param_id: str) -> Dict[str, Any]:
    """Get parameter info by ID."""
    for param in AVAILABLE_PARAMETERS:
        if param["id"] == param_id:
            return param
    return None

