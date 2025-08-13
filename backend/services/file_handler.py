"""
File Handler Service - Handle different file types and processing
"""

import logging
from typing import Dict, Any, List, Optional
from pathlib import Path
import asyncio
import pandas as pd
import json

logger = logging.getLogger(__name__)


class FileHandler:
    """Handles file processing and metadata extraction for various file types"""
    
    def __init__(self):
        self.processors = {
            '.csv': self._process_csv,
            '.xlsx': self._process_excel,
            '.xls': self._process_excel,
            '.json': self._process_json,
            '.py': self._process_python,
            '.sql': self._process_sql,
            '.md': self._process_markdown,
            '.txt': self._process_text,
            '.pdf': self._process_pdf
        }
    
    async def process_file(self, file_path: str, file_extension: str) -> Dict[str, Any]:
        """
        Process file and extract metadata based on file type
        
        Args:
            file_path: Path to the uploaded file
            file_extension: File extension (e.g., '.csv', '.xlsx')
            
        Returns:
            Dict containing file processing results and metadata
        """
        
        logger.info(f"Processing file: {file_path} with extension: {file_extension}")
        
        if file_extension not in self.processors:
            return {
                'status': 'error',
                'message': f'Unsupported file type: {file_extension}'
            }
        
        try:
            processor = self.processors[file_extension]
            result = await asyncio.to_thread(processor, file_path)
            
            # Add common metadata
            file_stats = Path(file_path).stat()
            result.update({
                'file_path': file_path,
                'file_extension': file_extension,
                'file_size': file_stats.st_size,
                'file_size_human': self._format_file_size(file_stats.st_size),
                'status': 'success'
            })
            
            return result
            
        except Exception as e:
            logger.error(f"Error processing file {file_path}: {str(e)}")
            return {
                'status': 'error',
                'message': f'Failed to process file: {str(e)}',
                'file_path': file_path
            }
    
    def _process_csv(self, file_path: str) -> Dict[str, Any]:
        """Process CSV files"""
        
        # Read a sample to get metadata without loading entire file
        sample_df = pd.read_csv(file_path, nrows=100)
        
        # Get full row count
        with open(file_path, 'r', encoding='utf-8') as f:
            row_count = sum(1 for line in f) - 1  # Subtract header
        
        return {
            'file_type': 'data',
            'format': 'csv',
            'shape': (row_count, len(sample_df.columns)),
            'columns': sample_df.columns.tolist(),
            'dtypes': sample_df.dtypes.astype(str).to_dict(),
            'preview': sample_df.head().to_dict(),
            'missing_values': sample_df.isnull().sum().to_dict(),
            'memory_estimate': f'{sample_df.memory_usage(deep=True).sum() * (row_count / 100):.0f} bytes'
        }
    
    def _process_excel(self, file_path: str) -> Dict[str, Any]:
        """Process Excel files"""
        
        # Read Excel file info
        excel_file = pd.ExcelFile(file_path)
        sheet_names = excel_file.sheet_names
        
        sheets_info = {}
        for sheet_name in sheet_names:
            sample_df = pd.read_excel(file_path, sheet_name=sheet_name, nrows=100)
            
            sheets_info[sheet_name] = {
                'columns': sample_df.columns.tolist(),
                'dtypes': sample_df.dtypes.astype(str).to_dict(),
                'shape_estimate': (len(sample_df), len(sample_df.columns)),
                'preview': sample_df.head().to_dict(),
                'missing_values': sample_df.isnull().sum().to_dict()
            }
        
        return {
            'file_type': 'data',
            'format': 'excel',
            'sheets': sheet_names,
            'sheets_info': sheets_info,
            'total_sheets': len(sheet_names)
        }
    
    def _process_json(self, file_path: str) -> Dict[str, Any]:
        """Process JSON files"""
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Analyze JSON structure
        data_type = type(data).__name__
        
        if isinstance(data, list):
            if data and isinstance(data[0], dict):
                # JSON array of objects - can be converted to DataFrame
                sample_df = pd.DataFrame(data[:100])  # Sample first 100 records
                
                return {
                    'file_type': 'data',
                    'format': 'json',
                    'structure': 'array_of_objects',
                    'total_records': len(data),
                    'columns': sample_df.columns.tolist(),
                    'dtypes': sample_df.dtypes.astype(str).to_dict(),
                    'preview': sample_df.head().to_dict(),
                    'missing_values': sample_df.isnull().sum().to_dict()
                }
            else:
                return {
                    'file_type': 'data',
                    'format': 'json',
                    'structure': 'array',
                    'total_records': len(data),
                    'data_types': [type(item).__name__ for item in data[:10]]
                }
        
        elif isinstance(data, dict):
            # Try to normalize nested JSON
            try:
                sample_df = pd.json_normalize(data)
                return {
                    'file_type': 'data',
                    'format': 'json',
                    'structure': 'nested_object',
                    'columns': sample_df.columns.tolist(),
                    'dtypes': sample_df.dtypes.astype(str).to_dict(),
                    'preview': sample_df.to_dict(),
                    'keys': list(data.keys())[:20]  # First 20 keys
                }
            except:
                return {
                    'file_type': 'data',
                    'format': 'json',
                    'structure': 'complex_object',
                    'keys': list(data.keys())[:20],
                    'data_type': data_type
                }
        
        else:
            return {
                'file_type': 'data',
                'format': 'json',
                'structure': 'simple_value',
                'data_type': data_type,
                'value': str(data)[:1000]  # First 1000 characters
            }
    
    def _process_python(self, file_path: str) -> Dict[str, Any]:
        """Process Python script files"""
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        lines = content.split('\n')
        
        # Basic analysis of Python file
        imports = [line.strip() for line in lines if line.strip().startswith(('import ', 'from '))]
        functions = [line.strip() for line in lines if line.strip().startswith('def ')]
        classes = [line.strip() for line in lines if line.strip().startswith('class ')]
        comments = [line.strip() for line in lines if line.strip().startswith('#')]
        
        return {
            'file_type': 'script',
            'format': 'python',
            'total_lines': len(lines),
            'imports': imports[:10],  # First 10 imports
            'functions': [func.split('(')[0].replace('def ', '') for func in functions],
            'classes': [cls.split('(')[0].replace('class ', '').rstrip(':') for cls in classes],
            'comment_lines': len(comments),
            'code_preview': content[:1000]  # First 1000 characters
        }
    
    def _process_sql(self, file_path: str) -> Dict[str, Any]:
        """Process SQL script files"""
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        lines = content.split('\n')
        
        # Basic SQL analysis
        sql_keywords = ['SELECT', 'INSERT', 'UPDATE', 'DELETE', 'CREATE', 'ALTER', 'DROP']
        statements = []
        
        for line in lines:
            line_upper = line.strip().upper()
            for keyword in sql_keywords:
                if line_upper.startswith(keyword):
                    statements.append(keyword)
                    break
        
        return {
            'file_type': 'script',
            'format': 'sql',
            'total_lines': len(lines),
            'statement_types': list(set(statements)),
            'statement_count': len(statements),
            'content_preview': content[:1000]
        }
    
    def _process_markdown(self, file_path: str) -> Dict[str, Any]:
        """Process Markdown files"""
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        lines = content.split('\n')
        
        # Analyze markdown structure
        headers = [line for line in lines if line.startswith('#')]
        code_blocks = content.count('```')
        links = content.count('[')
        images = content.count('![')
        
        return {
            'file_type': 'document',
            'format': 'markdown',
            'total_lines': len(lines),
            'headers': headers[:10],  # First 10 headers
            'code_blocks': code_blocks // 2,  # Pairs of ```
            'links_count': links,
            'images_count': images,
            'content_preview': content[:1000]
        }
    
    def _process_text(self, file_path: str) -> Dict[str, Any]:
        """Process plain text files"""
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        lines = content.split('\n')
        words = content.split()
        
        return {
            'file_type': 'document',
            'format': 'text',
            'total_lines': len(lines),
            'total_words': len(words),
            'total_characters': len(content),
            'content_preview': content[:1000]
        }
    
    def _process_pdf(self, file_path: str) -> Dict[str, Any]:
        """Process PDF files (basic metadata only for now)"""
        
        # For now, return basic file info
        # In a full implementation, you'd use libraries like PyPDF2 or pdfplumber
        
        return {
            'file_type': 'document',
            'format': 'pdf',
            'message': 'PDF processing requires additional libraries',
            'note': 'Consider extracting text or tables manually before analysis'
        }
    
    def _format_file_size(self, size_bytes: int) -> str:
        """Format file size in human readable format"""
        
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        elif size_bytes < 1024 * 1024 * 1024:
            return f"{size_bytes / (1024 * 1024):.1f} MB"
        else:
            return f"{size_bytes / (1024 * 1024 * 1024):.1f} GB"
