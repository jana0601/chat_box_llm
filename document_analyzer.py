import os
import re
from typing import Dict, List, Optional
import PyPDF2
from docx import Document

class DocumentAnalyzer:
    """Analyzes uploaded documents and provides summaries and insights"""
    
    def __init__(self):
        self.supported_formats = {
            '.pdf': self._extract_pdf_text,
            '.docx': self._extract_docx_text,
            '.doc': self._extract_doc_text,
            '.txt': self._extract_txt_text,
            '.rtf': self._extract_rtf_text
        }
    
    def analyze_document(self, file_path: str, filename: str) -> Dict:
        """Analyze a document and return summary and insights"""
        try:
            # Extract text content
            text_content = self._extract_text(file_path, filename)
            if not text_content:
                return {
                    'success': False,
                    'error': 'Could not extract text from document'
                }
            
            # Generate analysis
            analysis = self._generate_analysis(text_content, filename)
            
            return {
                'success': True,
                'filename': filename,
                'text_content': text_content,
                'analysis': analysis
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Error analyzing document: {str(e)}'
            }
    
    def _extract_text(self, file_path: str, filename: str) -> Optional[str]:
        """Extract text from document based on file extension"""
        file_ext = os.path.splitext(filename)[1].lower()
        
        if file_ext in self.supported_formats:
            return self.supported_formats[file_ext](file_path)
        else:
            # Try basic text reading as fallback
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
                    return file.read()
            except:
                return None
    
    def _extract_pdf_text(self, file_path: str) -> str:
        """Extract text from PDF file"""
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            print(f"Error extracting PDF text: {e}")
        return text.strip()
    
    def _extract_docx_text(self, file_path: str) -> str:
        """Extract text from DOCX file"""
        text = ""
        try:
            doc = Document(file_path)
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
        except Exception as e:
            print(f"Error extracting DOCX text: {e}")
        return text.strip()
    
    def _extract_doc_text(self, file_path: str) -> str:
        """Extract text from DOC file (fallback to basic reading)"""
        try:
            # For now, try to read as text file
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
                return file.read()
        except Exception as e:
            print(f"Error extracting DOC text: {e}")
            return ""
    
    def _extract_txt_text(self, file_path: str) -> str:
        """Extract text from TXT file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except Exception as e:
            print(f"Error extracting TXT text: {e}")
            return ""
    
    def _extract_rtf_text(self, file_path: str) -> str:
        """Extract text from RTF file (fallback to basic reading)"""
        try:
            # For now, try to read as text file
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
                return file.read()
        except Exception as e:
            print(f"Error extracting RTF text: {e}")
            return ""
    
    def _generate_analysis(self, text: str, filename: str) -> Dict:
        """Generate document analysis including summary and insights"""
        if not text:
            return {
                'summary': 'No text content found in document',
                'word_count': 0,
                'page_estimate': 0,
                'key_topics': [],
                'sentiment': 'neutral',
                'readability': 'unknown'
            }
        
        # Basic statistics
        word_count = len(text.split())
        char_count = len(text)
        line_count = len(text.split('\n'))
        
        # Estimate pages (assuming ~250 words per page)
        page_estimate = max(1, word_count // 250)
        
        # Extract key topics (simple keyword extraction)
        key_topics = self._extract_key_topics(text)
        
        # Simple sentiment analysis
        sentiment = self._analyze_sentiment(text)
        
        # Readability assessment
        readability = self._assess_readability(text)
        
        # Generate summary
        summary = self._generate_summary(text)
        
        return {
            'summary': summary,
            'word_count': word_count,
            'character_count': char_count,
            'line_count': line_count,
            'page_estimate': page_estimate,
            'key_topics': key_topics,
            'sentiment': sentiment,
            'readability': readability,
            'file_type': os.path.splitext(filename)[1].lower()
        }
    
    def _extract_key_topics(self, text: str) -> List[str]:
        """Extract key topics from text using simple frequency analysis"""
        # Convert to lowercase and remove punctuation
        clean_text = re.sub(r'[^\w\s]', '', text.lower())
        words = clean_text.split()
        
        # Filter out common stop words
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with',
            'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does',
            'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can', 'this', 'that',
            'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her',
            'us', 'them', 'my', 'your', 'his', 'her', 'its', 'our', 'their'
        }
        
        # Count word frequencies
        word_freq = {}
        for word in words:
            if len(word) > 3 and word not in stop_words:
                word_freq[word] = word_freq.get(word, 0) + 1
        
        # Return top 10 most frequent words
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [word for word, freq in sorted_words[:10]]
    
    def _analyze_sentiment(self, text: str) -> str:
        """Simple sentiment analysis"""
        positive_words = {
            'good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic', 'awesome',
            'positive', 'happy', 'joy', 'love', 'best', 'perfect', 'outstanding', 'brilliant'
        }
        
        negative_words = {
            'bad', 'terrible', 'awful', 'horrible', 'worst', 'negative', 'sad', 'angry',
            'hate', 'disappointed', 'frustrated', 'problem', 'issue', 'error', 'fail'
        }
        
        words = text.lower().split()
        positive_count = sum(1 for word in words if word in positive_words)
        negative_count = sum(1 for word in words if word in negative_words)
        
        if positive_count > negative_count:
            return 'positive'
        elif negative_count > positive_count:
            return 'negative'
        else:
            return 'neutral'
    
    def _assess_readability(self, text: str) -> str:
        """Simple readability assessment"""
        sentences = re.split(r'[.!?]+', text)
        words = text.split()
        
        if len(sentences) == 0 or len(words) == 0:
            return 'unknown'
        
        avg_words_per_sentence = len(words) / len(sentences)
        avg_chars_per_word = sum(len(word) for word in words) / len(words)
        
        if avg_words_per_sentence < 10 and avg_chars_per_word < 5:
            return 'easy'
        elif avg_words_per_sentence < 15 and avg_chars_per_word < 6:
            return 'moderate'
        else:
            return 'difficult'
    
    def _generate_summary(self, text: str) -> str:
        """Generate a simple summary of the document"""
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        if len(sentences) <= 3:
            return text[:200] + "..." if len(text) > 200 else text
        
        # Simple extractive summarization - take first few sentences
        summary_sentences = sentences[:3]
        summary = '. '.join(summary_sentences)
        
        if len(summary) > 300:
            summary = summary[:300] + "..."
        
        return summary
