"""
Visualization and Export Module.

Handles chart generation, result formatting, and CSV export.
"""

import logging
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import csv
from pathlib import Path
import numpy as np

import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

from .config import (
    OUTPUT_DIR,
    EXPORT_FORMAT,
    EXPORT_INCLUDE_COLUMNS,
    DEFAULT_TOP_K,
    TIMESTAMP_FORMAT,
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class VisualizationEngine:
    """
    Visualization and export engine for resume screening results.
    """

    @staticmethod
    def create_score_distribution_chart(
        scores: Dict[str, float],
        bins: int = 10
    ) -> go.Figure:
        """
        Create histogram of score distribution.
        
        Args:
            scores: Dictionary with resume names and scores
            bins: Number of bins for histogram
            
        Returns:
            Plotly Figure object
        """
        score_values = list(scores.values())

        fig = go.Figure(data=[
            go.Histogram(
                x=score_values,
                nbinsx=bins,
                marker_color="#2c7be5",
                opacity=0.7,
            )
        ])

        fig.update_layout(
            title="Score Distribution",
            xaxis_title="Similarity Score",
            yaxis_title="Number of Resumes",
            hovermode="x unified",
            template="plotly_white",
            height=400,
        )

        return fig

    @staticmethod
    def create_top_candidates_chart(
        rankings: List[Tuple[int, str, float]],
        top_k: int = 10
    ) -> go.Figure:
        """
        Create bar chart of top K candidates.
        
        Args:
            rankings: List of (rank, name, score) tuples
            top_k: Number of top candidates to show
            
        Returns:
            Plotly Figure object
        """
        top_results = rankings[:top_k]

        if not top_results:
            return go.Figure()

        names = [name.replace("_", " ").replace(".txt", "").replace(".pdf", "").replace(".docx", "") 
                for _, name, _ in top_results]
        scores = [score * 100 for _, _, score in top_results]
        colors = ["#2c7be5" if i == 0 else "#1d5fa8" if i < 3 else "#5a8fd1" 
                 for i in range(len(scores))]

        fig = go.Figure(data=[
            go.Bar(
                y=names,
                x=scores,
                orientation="h",
                marker_color=colors,
                text=[f"{s:.1f}%" for s in scores],
                textposition="auto",
            )
        ])

        fig.update_layout(
            title=f"Top {top_k} Candidates",
            xaxis_title="Match Score (%)",
            yaxis_title="Resume",
            hovermode="y",
            template="plotly_white",
            height=400,
            yaxis=dict(autorange="reversed"),
        )

        return fig

    @staticmethod
    def create_score_trend_chart(
        rankings: List[Tuple[int, str, float]]
    ) -> go.Figure:
        """
        Create line chart showing score trend.
        
        Args:
            rankings: List of (rank, name, score) tuples
            
        Returns:
            Plotly Figure object
        """
        if not rankings:
            return go.Figure()

        ranks = [rank for rank, _, _ in rankings]
        scores = [score * 100 for _, _, score in rankings]

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=ranks,
            y=scores,
            mode="lines+markers",
            name="Score",
            line=dict(color="#2c7be5", width=2),
            marker=dict(size=6),
        ))

        fig.update_layout(
            title="Score Trend Across Rankings",
            xaxis_title="Rank",
            yaxis_title="Match Score (%)",
            hovermode="x unified",
            template="plotly_white",
            height=400,
        )

        return fig

    @staticmethod
    def create_statistics_summary(statistics: Dict) -> Dict[str, str]:
        """
        Create summary statistics for display.
        
        Args:
            statistics: Dictionary with statistics
            
        Returns:
            Dictionary with formatted statistics
        """
        if not statistics:
            return {}

        summary = {
            "Total Candidates": str(statistics.get("total_resumes", 0)),
            "Top Score": f"{statistics.get('max', 0) * 100:.2f}%",
            "Average Score": f"{statistics.get('mean', 0) * 100:.2f}%",
            "Median Score": f"{statistics.get('median', 0) * 100:.2f}%",
            "Score Std Dev": f"{statistics.get('std', 0) * 100:.2f}%",
            "Top 5 Average": f"{statistics.get('top_5_average', 0) * 100:.2f}%",
        }

        return summary

    @staticmethod
    def export_to_csv(
        rankings: List[Tuple[int, str, float]],
        detailed_results: Dict[str, Dict],
        filename: Optional[str] = None
    ) -> Optional[Path]:
        """
        Export ranking results to CSV file.
        
        Args:
            rankings: List of (rank, name, score) tuples
            detailed_results: Dictionary with detailed results
            filename: Custom filename (generates default if None)
            
        Returns:
            Path to generated CSV file
        """
        try:
            if filename is None:
                timestamp = datetime.now().strftime(TIMESTAMP_FORMAT)
                filename = f"resume_screening_results_{timestamp}.csv"

            output_path = OUTPUT_DIR / filename

            with open(output_path, "w", newline="", encoding="utf-8") as csvfile:
                fieldnames = [
                    "Rank",
                    "Resume Name",
                    "Score (%)",
                    "Matched Keywords",
                    "Keyword Count",
                    "Total Occurrences",
                ]

                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()

                for rank, resume_name, score in rankings:
                    detailed = detailed_results.get(resume_name, {})
                    matched_keywords = detailed.get("matched_keywords", {})
                    keyword_list = ", ".join(matched_keywords.keys())

                    writer.writerow({
                        "Rank": rank,
                        "Resume Name": resume_name,
                        "Score (%)": f"{score * 100:.2f}",
                        "Matched Keywords": keyword_list,
                        "Keyword Count": len(matched_keywords),
                        "Total Occurrences": sum(matched_keywords.values()),
                    })

            logger.info(f"Results exported to {output_path}")
            return output_path

        except Exception as e:
            logger.error(f"Error exporting to CSV: {str(e)}")
            return None

    @staticmethod
    def format_result_table(
        rankings: List[Tuple[int, str, float]],
        detailed_results: Dict[str, Dict]
    ) -> List[Dict]:
        """
        Format rankings for display in table.
        
        Args:
            rankings: List of (rank, name, score) tuples
            detailed_results: Dictionary with detailed results
            
        Returns:
            List of dictionaries for table display
        """
        table_data = []

        for rank, resume_name, score in rankings:
            detailed = detailed_results.get(resume_name, {})
            matched_keywords = detailed.get("matched_keywords", {})
            snippet = detailed.get("snippets", [""])[0] if detailed.get("snippets") else ""

            # Clean up snippet
            snippet = snippet.replace("...", "…")
            if len(snippet) > 100:
                snippet = snippet[:100] + "…"

            row = {
                "Rank": rank,
                "Resume": resume_name,
                "Score (%)": f"{score * 100:.2f}%",
                "Keywords": ", ".join(list(matched_keywords.keys())[:5]),
                "Count": len(matched_keywords),
                "Snippet": snippet,
            }

            table_data.append(row)

        return table_data

    @staticmethod
    def get_resume_preview(text: str, max_length: int = 500) -> str:
        """
        Get preview text from resume.
        
        Args:
            text: Resume text
            max_length: Maximum length of preview
            
        Returns:
            Preview text
        """
        preview = text[:max_length]
        if len(text) > max_length:
            preview += "…"
        return preview

    @staticmethod
    def highlight_keywords(text: str, keywords: List[str]) -> str:
        """
        Create HTML with highlighted keywords.
        
        Args:
            text: Original text
            keywords: Keywords to highlight
            
        Returns:
            HTML string with highlighted keywords
        """
        highlighted = text
        for keyword in keywords:
            highlighted = highlighted.replace(
                keyword,
                f"<mark style='background-color: #fff3cd'>{keyword}</mark>"
            )
        return highlighted
