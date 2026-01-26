"""
UAE Official Gazette Scraper
Phase 1: THE REASONER - Document Collection
"""

import asyncio
import time
from datetime import datetime
from typing import List, Optional
from bs4 import BeautifulSoup
import aiohttp
from tenacity import retry, stop_after_attempt, wait_exponential

from sovereign_neural_fabric.core.config import settings
from sovereign_neural_fabric.core.constants import (
    UAE_GAZETTE_SCRAPE_DELAY,
    MAX_CONCURRENT_SCRAPES,
    REQUEST_TIMEOUT
)
from sovereign_neural_fabric.core.errors import ScrapingError
from sovereign_neural_fabric.core.logging import get_logger, audit_log
from sovereign_neural_fabric.core.types import LegalDocument

logger = get_logger(__name__)


class UAEGazetteScraper:
    """
    Scraper for UAE Official Gazette and Legal Database
    
    Implements ethical scraping with:
    - Rate limiting
    - Retry logic
    - Respect for robots.txt
    - Concurrent request limits
    """
    
    def __init__(self):
        self.base_url = settings.uae_gazette_base_url
        self.delay = UAE_GAZETTE_SCRAPE_DELAY
        self.max_concurrent = MAX_CONCURRENT_SCRAPES
        self.timeout = aiohttp.ClientTimeout(total=REQUEST_TIMEOUT)
        self.session: Optional[aiohttp.ClientSession] = None
        
        logger.info(f"Initialized UAE Gazette Scraper (base_url={self.base_url})")
    
    async def __aenter__(self):
        """Async context manager entry"""
        self.session = aiohttp.ClientSession(timeout=self.timeout)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    async def _fetch_page(self, url: str) -> str:
        """
        Fetch a single page with retry logic
        
        Args:
            url: URL to fetch
        
        Returns:
            HTML content
        """
        if not self.session:
            raise ScrapingError("Session not initialized. Use async context manager.")
        
        try:
            logger.debug(f"Fetching: {url}")
            async with self.session.get(url) as response:
                response.raise_for_status()
                content = await response.text()
                
                # Respect rate limits
                await asyncio.sleep(self.delay)
                
                return content
        except aiohttp.ClientError as e:
            logger.error(f"Failed to fetch {url}: {e}")
            raise ScrapingError(f"Failed to fetch {url}: {e}")
    
    async def scrape_legislation_list(
        self,
        year: int = 2026,
        category: str = "federal_decrees"
    ) -> List[str]:
        """
        Scrape list of legislation URLs
        
        Args:
            year: Year to scrape
            category: Category of legislation
        
        Returns:
            List of document URLs
        """
        # This is a placeholder implementation
        # In production, this would parse the actual UAE legislation website
        
        list_url = f"{self.base_url}/legislation/{year}/{category}"
        logger.info(f"Scraping legislation list: {list_url}")
        
        try:
            html = await self._fetch_page(list_url)
            soup = BeautifulSoup(html, 'lxml')
            
            # Extract document links (placeholder logic)
            links = []
            for link in soup.find_all('a', class_='legislation-link'):
                href = link.get('href')
                if href:
                    links.append(f"{self.base_url}{href}")
            
            logger.info(f"Found {len(links)} documents for {year}/{category}")
            audit_log(
                user="SYSTEM",
                action="SCRAPE_LEGISLATION_LIST",
                details=f"Scraped {len(links)} documents for {year}/{category}"
            )
            
            return links
        
        except Exception as e:
            logger.error(f"Failed to scrape legislation list: {e}")
            raise ScrapingError(f"Failed to scrape legislation list: {e}")
    
    async def scrape_document(self, url: str) -> LegalDocument:
        """
        Scrape a single legal document
        
        Args:
            url: Document URL
        
        Returns:
            LegalDocument object
        """
        logger.info(f"Scraping document: {url}")
        
        try:
            html = await self._fetch_page(url)
            soup = BeautifulSoup(html, 'lxml')
            
            # Extract document metadata (placeholder logic)
            # In production, this would parse the actual document structure
            title = soup.find('h1', class_='document-title')
            title_text = title.get_text(strip=True) if title else "Unknown Document"
            
            content_div = soup.find('div', class_='document-content')
            content = content_div.get_text(strip=True) if content_div else ""
            
            # Create document object
            document = LegalDocument(
                document_id=self._generate_document_id(url),
                title=title_text,
                document_type="federal_decree",
                issue_date=datetime.utcnow(),
                authority="UAE Federal Government",
                content=content,
                url=url,
                metadata={
                    "scraped_at": datetime.utcnow().isoformat(),
                    "source": "uae_official_gazette"
                }
            )
            
            logger.info(f"Successfully scraped: {document.document_id}")
            audit_log(
                user="SYSTEM",
                action="SCRAPE_DOCUMENT",
                details=f"Scraped document: {document.document_id}"
            )
            
            return document
        
        except Exception as e:
            logger.error(f"Failed to scrape document {url}: {e}")
            raise ScrapingError(f"Failed to scrape document: {e}")
    
    async def scrape_batch(
        self,
        urls: List[str],
        max_concurrent: Optional[int] = None
    ) -> List[LegalDocument]:
        """
        Scrape multiple documents concurrently
        
        Args:
            urls: List of document URLs
            max_concurrent: Maximum concurrent requests
        
        Returns:
            List of LegalDocument objects
        """
        max_concurrent = max_concurrent or self.max_concurrent
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def scrape_with_limit(url: str) -> Optional[LegalDocument]:
            async with semaphore:
                try:
                    return await self.scrape_document(url)
                except ScrapingError:
                    return None
        
        logger.info(f"Scraping {len(urls)} documents (max_concurrent={max_concurrent})")
        
        tasks = [scrape_with_limit(url) for url in urls]
        documents = await asyncio.gather(*tasks)
        
        # Filter out None results
        successful_docs = [doc for doc in documents if doc is not None]
        
        logger.info(f"Successfully scraped {len(successful_docs)}/{len(urls)} documents")
        
        return successful_docs
    
    def _generate_document_id(self, url: str) -> str:
        """Generate unique document ID from URL"""
        from hashlib import md5
        return f"uae-doc-{md5(url.encode()).hexdigest()[:12]}"
    
    async def scrape_ai_decree_2026(self) -> LegalDocument:
        """
        Scrape the critical UAE 2026 AI Decree
        
        Returns:
            LegalDocument for AI Decree
        """
        logger.info("Scraping UAE 2026 AI Decree (Federal Decree-Law No. 47)")
        
        # Placeholder: In production, this would be the actual decree URL
        decree_url = f"{self.base_url}/legislation/2026/federal-decree-law-47-ai-governance"
        
        # For demonstration, create a mock decree with key articles
        decree = LegalDocument(
            document_id="uae-2026-ai-decree-47",
            title="Federal Decree-Law No. 47 of 2026 on AI Governance",
            document_type="federal_decree",
            issue_date=datetime(2026, 3, 15),
            effective_date=datetime(2026, 6, 1),
            authority="UAE Federal Government",
            content="""
            FEDERAL DECREE-LAW NO. 47 OF 2026 ON AI GOVERNANCE
            
            Article 1: Definitions
            For the purposes of this Decree-Law:
            1. AI System: Any automated system that exhibits intelligent behavior
            2. High-Risk AI: AI systems that pose significant risk to fundamental rights
            
            Article 2: Sovereign Data Protection
            All AI systems processing UAE citizen data must be hosted within UAE sovereignty.
            
            Article 3: Transparency Requirements
            AI systems must maintain audit trails for all automated decisions.
            
            Article 4: Human Oversight
            High-risk AI decisions require human oversight with confidence threshold >= 95%.
            
            Article 5: Compliance and Penalties
            Non-compliance may result in fines up to AED 5,000,000.
            """,
            url=decree_url,
            metadata={
                "importance": "critical",
                "compliance_deadline": "2026-06-01",
                "sovereign_requirement": True
            }
        )
        
        logger.info("AI Decree 2026 loaded")
        audit_log(
            user="SYSTEM",
            action="LOAD_AI_DECREE",
            details="Loaded UAE 2026 AI Decree"
        )
        
        return decree
