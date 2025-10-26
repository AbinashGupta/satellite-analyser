"""TechnoFunda research report analyser - extracts signals from research reports."""

from typing import Optional
from loguru import logger

from parameters.base_parameter import BaseParameter
from core.types import ParameterResult, Config, Evidence
from collectors.pdf_collector import PDFCollector
from nlp.rag_indexer import RAGIndexer
from nlp.llm_clients import OpenRouterClient


class TechnofundaResearchReportAnalyser(BaseParameter):
    """
    Extract signals from TechnoFunda research reports.

    Flag Values:
    - +1: Report has positive/bullish view
    - 0: No report found or neutral view
    - -1: Report has negative/bearish view
    """

    def __init__(self, config: Config):
        """Initialize the TechnoFunda report analyser."""
        super().__init__(config)
        self.pdf_collector = PDFCollector(config)
        self.rag_indexer = RAGIndexer(config)
        self.llm_client = OpenRouterClient(config)

    @property
    def parameter_name(self) -> str:
        """Return the parameter name."""
        return "technofunda_report"

    async def analyse(
        self, ticker: str, company_name: Optional[str] = None, detailed: bool = False
    ) -> ParameterResult:
        """
        Analyse TechnoFunda reports for the given ticker.

        Args:
            ticker: Stock ticker symbol
            company_name: Optional company name

        Returns:
            ParameterResult with report analysis
        """
        logger.info(f"Analysing TechnoFunda reports for {ticker}")

        try:
            # Index all PDF documents if not already done
            documents = self.pdf_collector.collect_technofunda_reports()
            if documents:
                self.rag_indexer.index_documents(documents)

            # Query for ticker-specific information
            passages = self.rag_indexer.query_ticker(ticker, company_name, top_k=5)

            if not passages:
                # Fallback: Direct search in PDFs
                results = self.pdf_collector.search_ticker_in_pdfs(ticker, company_name)
                if not results:
                    return self._create_result(
                        flag=0,
                        explanation="No TechnoFunda reports found for this ticker",
                        evidence=[],
                
                    )

                # Use direct search results
                doc, snippets = results[0]
                combined_text = "\n".join(snippets[:5])
                evidence_source = doc.filename
            else:
                # Use RAG results
                combined_text = "\n".join([p["text"] for p in passages])
                evidence_source = passages[0]["metadata"].get("filename", "report.pdf")

            # Use LLM to analyze
            result = self.llm_client.extract_flag_with_reasoning(
                text=combined_text,
                parameter_name="TechnoFunda Report",
                context="Extract recommendation (BUY/HOLD/SELL), price target, and overall outlook from research report",
            )

            # Create evidence
            evidence = [
                Evidence(
                    source_type="pdf",
                    source_id=evidence_source,
                    snippet=combined_text[:200],
                )
            ]

            return self._create_result(
                flag=result["flag"],
                explanation=result["explanation"],
                evidence=evidence,
                confidence=result.get("confidence",
                ),
            )

        except Exception as e:
            logger.error(f"Error analysing TechnoFunda reports for {ticker}: {e}")
            return self._create_result(
                flag=0,
                explanation=f"Analysis failed: {str(e)[:100]}",
                evidence=[],
                
            )

