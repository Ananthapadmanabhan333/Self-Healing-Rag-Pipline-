import io
import urllib.parse
import docx2txt
import httpx
from bs4 import BeautifulSoup
from PyPDF2 import PdfReader
from app.core.logging import logger

class DocumentParserService:
    @staticmethod
    def parse_pdf(file_bytes: bytes) -> str:
        """
        Extracts UTF-8 text from a raw PDF file byte stream.
        """
        try:
            pdf_file = io.BytesIO(file_bytes)
            reader = PdfReader(pdf_file)
            text_parts = []
            for i, page in enumerate(reader.pages):
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
            return "\n\n".join(text_parts)
        except Exception as e:
            logger.error("Failed to parse PDF document bytes.", exc_info=True)
            raise ValueError(f"Error parsing PDF: {str(e)}")

    @staticmethod
    def parse_docx(file_bytes: bytes) -> str:
        """
        Extracts plain text from a Microsoft DOCX file byte stream.
        """
        try:
            docx_file = io.BytesIO(file_bytes)
            text = docx2txt.process(docx_file)
            return text if text else ""
        except Exception as e:
            logger.error("Failed to parse DOCX document bytes.", exc_info=True)
            raise ValueError(f"Error parsing DOCX: {str(e)}")

    @staticmethod
    def parse_markdown(file_bytes: bytes) -> str:
        """
        Reads raw Markdown byte stream as standard UTF-8 string.
        """
        try:
            return file_bytes.decode("utf-8")
        except UnicodeDecodeError:
            try:
                return file_bytes.decode("latin-1")
            except Exception as e:
                logger.error("Failed to decode markdown stream content.", exc_info=True)
                raise ValueError(f"Error decoding Markdown: {str(e)}")

    @staticmethod
    async def scrape_webpage(url: str) -> str:
        """
        Asynchronously fetches and extracts semantic content from a webpage URL.
        """
        try:
            # Simple user-agent to avoid immediate blocking
            headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) EnterpriseRAG/1.0"}
            
            # Follow redirects and timeout within 8 seconds
            async with httpx.AsyncClient(follow_redirects=True, timeout=8.0) as client:
                response = await client.get(url, headers=headers)
                response.raise_for_status()
                
            soup = BeautifulSoup(response.text, "html.parser")
            
            # Strip non-content nodes
            for element in soup(["script", "style", "nav", "header", "footer", "aside"]):
                element.decompose()
                
            # Clean markup spacing
            text = soup.get_text(separator="\n")
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase for phrase in lines if phrase)
            cleaned_text = "\n\n".join(chunks)
            
            return cleaned_text
        except Exception as e:
            logger.error(f"Failed to scrape webpage URL: {url}", exc_info=True)
            raise ValueError(f"Error scraping webpage: {str(e)}")


# Global Document Parser Singleton
document_parser = DocumentParserService()
