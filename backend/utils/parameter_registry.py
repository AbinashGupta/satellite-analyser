"""Registry of available parameters."""

from typing import List, Dict, Any

AVAILABLE_PARAMETERS: List[Dict[str, Any]] = [
    {
        "id": "sector_analysis",
        "name": "Sector Analysis",
        "description": "Are there visible sectoral tailwinds or headwinds affecting the company's industry?",
        "scoring_guidance": {
            "+1": "Sector experiencing tailwinds (positive trends, growth, government support, favorable policies)",
            "0": "No clear sector signal or mixed signals",
            "-1": "Sector experiencing headwinds (regulatory issues, declining demand, adverse policies)"
        }
    },
    {
        "id": "orderbook_changes",
        "name": "Orderbook Changes",
        "description": "Are there significant new orders, contracts, or backlog increases/decreases?",
        "scoring_guidance": {
            "+1": "New large orders, contract wins, or significant backlog increases",
            "0": "No significant orderbook news or changes",
            "-1": "Order cancellations, contract losses, or significant backlog decreases"
        }
    },
    {
        "id": "recent_results",
        "name": "Recent Results",
        "description": "Were the last quarterly results strong (revenue/profit growth, margins, guidance)?",
        "scoring_guidance": {
            "+1": "Strong results (revenue growth, profit growth, margin expansion, beat estimates, positive guidance)",
            "0": "No recent results or neutral/mixed results",
            "-1": "Weak results (revenue decline, losses, margin compression, miss estimates, negative guidance)"
        }
    },
    {
        "id": "upcoming_results",
        "name": "Upcoming Results",
        "description": "Are quarterly results expected within the next two weeks or significant analyst expectations?",
        "scoring_guidance": {
            "+1": "Results expected within 2 weeks",
            "0": "No results expected within 2 weeks",
            "-1": "Not applicable (this parameter typically doesn't use -1)"
        }
    },
    {
        "id": "telegram_sentiment",
        "name": "Telegram Sentiment",
        "description": "Is sentiment in popular Telegram investor groups mostly positive, neutral, or negative recently?",
        "scoring_guidance": {
            "+1": "Positive sentiment, bullish chatter, high engagement, optimistic discussions",
            "0": "No mentions or neutral sentiment",
            "-1": "Negative sentiment, bearish chatter, concerns raised, pessimistic discussions"
        }
    },
    {
        "id": "technofunda_report",
        "name": "TechnoFunda Report",
        "description": "Have recent research reports (TechnoFunda or brokerage) shown a positive or negative stance?",
        "scoring_guidance": {
            "+1": "Reports have positive/bullish view (buy rating, upward target price, optimistic outlook)",
            "0": "No report found or neutral view (hold rating)",
            "-1": "Reports have negative/bearish view (sell rating, downward target price, pessimistic outlook)"
        }
    },
    {
        "id": "promoter_holding_change",
        "name": "Promoter Holding",
        "description": "Has promoter or institutional shareholding increased, decreased, or remained stable recently?",
        "scoring_guidance": {
            "+1": "Promoter/institutional holding increased (confidence signal)",
            "0": "No change or data not available",
            "-1": "Promoter/institutional holding decreased (concern signal)"
        }
    },
    {
        "id": "corporate_governance",
        "name": "Corporate Governance",
        "description": "Any red flags, controversies, audits, or SEBI actions recently?",
        "scoring_guidance": {
            "+1": "Not applicable (this parameter typically doesn't use +1)",
            "0": "No governance issues detected",
            "-1": "Governance issues found (red flags, controversies, audits, SEBI actions, regulatory penalties)"
        }
    },
    {
        "id": "geography_expansion",
        "name": "Geography Expansion",
        "description": "Any announcements or confirmations of expansion into new regions or countries?",
        "scoring_guidance": {
            "+1": "New geography expansion detected (new markets, international expansion, new regions)",
            "0": "No expansion detected",
            "-1": "Not applicable (this parameter typically doesn't use -1)"
        }
    },
    {
        "id": "product_launch",
        "name": "Product Launch",
        "description": "Any new product introductions, service launches, or operational upgrades?",
        "scoring_guidance": {
            "+1": "New product launch detected (new products, services, or significant operational upgrades)",
            "0": "No product launch detected",
            "-1": "Not applicable (this parameter typically doesn't use -1)"
        }
    },
]


def get_parameter_by_id(param_id: str) -> Dict[str, Any]:
    """Get parameter info by ID."""
    for param in AVAILABLE_PARAMETERS:
        if param["id"] == param_id:
            return param
    return None


def get_parameter_names_for_prompt(selected_ids: List[str]) -> Dict[str, str]:
    """
    Get mapping of parameter IDs to their display names for prompt construction.
    
    Args:
        selected_ids: List of parameter IDs to include
        
    Returns:
        Dictionary mapping parameter ID to display name
    """
    mapping = {}
    for param_id in selected_ids:
        param_info = get_parameter_by_id(param_id)
        if param_info:
            mapping[param_id] = param_info["name"]
    return mapping

