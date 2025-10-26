"""Report writer for CSV and HTML output."""

import json
from pathlib import Path
from typing import List
import pandas as pd
from loguru import logger

from core.types import TickerReport


def write_csv_report(reports: List[TickerReport], output_path: Path) -> None:
    """
    Write CSV report from ticker reports.

    Args:
        reports: List of TickerReport objects
        output_path: Path to save CSV file
    """
    rows = []
    for report in reports:
        row = {
            "ticker": report.ticker,
            "company_name": report.company_name or "",
            "date_scored": report.date_scored.strftime("%Y-%m-%d %H:%M:%S"),
        }

        # Add all parameter flags
        for param_name, result in report.parameters.items():
            row[f"{param_name}_flag"] = result.flag
            row[f"{param_name}_explanation"] = result.explanation

        row["remarks"] = report.remarks

        rows.append(row)

    df = pd.DataFrame(rows)
    df.to_csv(output_path, index=False)
    logger.info(f"CSV report written to {output_path}")


def write_html_report(reports: List[TickerReport], output_path: Path) -> None:
    """
    Write HTML report from ticker reports.

    Args:
        reports: List of TickerReport objects
        output_path: Path to save HTML file
    """
    html_parts = [_get_html_header()]

    # Add summary table
    html_parts.append('<div class="container">')
    html_parts.append("<h1>Stock Analysis Report</h1>")
    html_parts.append(f'<p class="timestamp">Generated: {reports[0].date_scored.strftime("%Y-%m-%d %H:%M:%S")}</p>')

    # Create summary table
    html_parts.append('<table class="report-table">')
    html_parts.append("<thead><tr>")
    html_parts.append("<th>Ticker</th>")
    html_parts.append("<th>Company</th>")

    # Get parameter names from first report
    param_names = list(reports[0].parameters.keys())
    for param_name in param_names:
        html_parts.append(f"<th>{_format_param_name(param_name)}</th>")

    html_parts.append("</tr></thead>")
    html_parts.append("<tbody>")

    # Add rows for each ticker
    for report in reports:
        html_parts.append("<tr>")
        html_parts.append(f'<td class="ticker">{report.ticker}</td>')
        html_parts.append(f"<td>{report.company_name or '-'}</td>")

        for param_name in param_names:
            result = report.parameters[param_name]
            flag_class = _get_flag_class(result.flag)
            html_parts.append(
                f'<td class="flag {flag_class}" title="{result.explanation}">{result.flag:+d}</td>'
            )

        html_parts.append("</tr>")

        # Add details row
        html_parts.append('<tr class="details-row">')
        html_parts.append(f'<td colspan="{len(param_names) + 2}">')
        html_parts.append('<div class="details">')
        html_parts.append("<h3>Details:</h3>")

        for param_name, result in report.parameters.items():
            if result.flag != 0 or result.evidence:
                html_parts.append(f"<p><strong>{_format_param_name(param_name)}:</strong> {result.explanation}</p>")
                if result.evidence:
                    html_parts.append("<ul>")
                    for ev in result.evidence[:3]:
                        if ev.source_type == "news":
                            html_parts.append(
                                f'<li><a href="{ev.source_id}" target="_blank">{ev.snippet}</a></li>'
                            )
                        else:
                            html_parts.append(f"<li>{ev.source_type}: {ev.snippet}</li>")
                    html_parts.append("</ul>")

        html_parts.append("</div>")
        html_parts.append("</td>")
        html_parts.append("</tr>")

    html_parts.append("</tbody>")
    html_parts.append("</table>")
    html_parts.append("</div>")

    html_parts.append(_get_html_footer())

    # Write to file
    with open(output_path, "w") as f:
        f.write("\n".join(html_parts))

    logger.info(f"HTML report written to {output_path}")


def save_evidence(report: TickerReport, output_path: Path) -> None:
    """
    Save evidence as JSON file.

    Args:
        report: TickerReport object
        output_path: Path to save JSON file
    """
    evidence_data = {
        "ticker": report.ticker,
        "company_name": report.company_name,
        "date_scored": report.date_scored.isoformat(),
        "parameters": {},
    }

    for param_name, result in report.parameters.items():
        evidence_data["parameters"][param_name] = {
            "flag": result.flag,
            "explanation": result.explanation,
            "confidence": result.confidence,
            "evidence": [
                {
                    "source_type": ev.source_type,
                    "source_id": ev.source_id,
                    "snippet": ev.snippet,
                    "relevance_score": ev.relevance_score,
                }
                for ev in result.evidence
            ],
        }

    with open(output_path, "w") as f:
        json.dump(evidence_data, f, indent=2)


def _format_param_name(param_name: str) -> str:
    """Format parameter name for display."""
    return param_name.replace("_", " ").title()


def _get_flag_class(flag: int) -> str:
    """Get CSS class for flag value."""
    if flag > 0:
        return "positive"
    elif flag < 0:
        return "negative"
    else:
        return "neutral"


def _get_html_header() -> str:
    """Get HTML header with CSS."""
    return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Stock Analysis Report</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            background: #f5f7fa;
            padding: 20px;
            color: #2c3e50;
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        
        h1 {
            color: #2c3e50;
            margin-bottom: 10px;
            font-size: 32px;
        }
        
        .timestamp {
            color: #7f8c8d;
            margin-bottom: 30px;
        }
        
        .report-table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }
        
        .report-table th {
            background: #3498db;
            color: white;
            padding: 12px 8px;
            text-align: center;
            font-weight: 600;
            font-size: 14px;
            border: 1px solid #2980b9;
        }
        
        .report-table td {
            padding: 10px 8px;
            text-align: center;
            border: 1px solid #ddd;
            font-size: 14px;
        }
        
        .report-table tbody tr:nth-child(4n+1) {
            background: #f8f9fa;
        }
        
        .ticker {
            font-weight: 600;
            color: #2c3e50;
            font-size: 16px;
        }
        
        .flag {
            font-weight: 700;
            font-size: 18px;
            cursor: help;
        }
        
        .flag.positive {
            color: #27ae60;
            background: #d5f4e6;
        }
        
        .flag.negative {
            color: #e74c3c;
            background: #fadbd8;
        }
        
        .flag.neutral {
            color: #95a5a6;
            background: #ecf0f1;
        }
        
        .details-row {
            background: #fafbfc !important;
        }
        
        .details {
            padding: 15px;
            text-align: left;
            border-top: 2px solid #3498db;
        }
        
        .details h3 {
            color: #2c3e50;
            margin-bottom: 10px;
            font-size: 18px;
        }
        
        .details p {
            margin-bottom: 10px;
            line-height: 1.6;
        }
        
        .details ul {
            margin-left: 20px;
            margin-bottom: 10px;
        }
        
        .details li {
            margin-bottom: 5px;
        }
        
        .details a {
            color: #3498db;
            text-decoration: none;
        }
        
        .details a:hover {
            text-decoration: underline;
        }
        
        @media print {
            body {
                background: white;
            }
            
            .container {
                box-shadow: none;
            }
        }
    </style>
</head>
<body>"""


def _get_html_footer() -> str:
    """Get HTML footer."""
    return """
</body>
</html>"""

