"""
NLP Processor - Natural Language Processing for query parsing
"""

import logging
from typing import Dict, Any, List, Optional
import re
import asyncio

logger = logging.getLogger(__name__)


class NLPProcessor:
    """Processes natural language queries and converts them to analysis parameters"""
    
    def __init__(self):
        self.analysis_keywords = {
            'descriptive': [
                'describe', 'summary', 'statistics', 'stats', 'overview',
                'mean', 'median', 'mode', 'distribution', 'basic'
            ],
            'correlation': [
                'correlation', 'corr', 'relationship', 'relate', 'association',
                'connected', 'linked', 'together'
            ],
            'regression': [
                'predict', 'prediction', 'regression', 'model', 'forecast',
                'linear', 'relationship between'
            ],
            'classification': [
                'classify', 'classification', 'categorize', 'predict category',
                'machine learning', 'ml model'
            ],
            'clustering': [
                'cluster', 'group', 'segment', 'similar', 'categorize',
                'k-means', 'unsupervised'
            ],
            'time_series': [
                'time series', 'trend', 'over time', 'temporal', 'seasonal',
                'forecast', 'time'
            ],
            'hypothesis_testing': [
                'test', 'hypothesis', 'significant', 'p-value', 'statistical test',
                'compare', 'difference'
            ]
        }
        
        self.visualization_keywords = [
            'plot', 'chart', 'graph', 'visualize', 'show', 'display',
            'histogram', 'scatter', 'bar chart', 'line plot'
        ]
    
    async def parse_query(self, query: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Parse natural language query into structured analysis parameters
        
        Args:
            query: Natural language query string
            context: Additional context (e.g., available columns)
            
        Returns:
            Dict containing parsed query parameters
        """
        if context is None:
            context = {}
        
        logger.info(f"Parsing query: {query}")
        
        # Clean and normalize query
        query_clean = query.lower().strip()
        
        # Identify analysis type
        analysis_type = self._identify_analysis_type(query_clean)
        
        # Extract column names from query
        columns = self._extract_columns(query_clean, context.get('available_columns', []))
        
        # Extract parameters
        parameters = self._extract_parameters(query_clean, analysis_type)
        
        # Add detected columns to parameters
        if columns:
            if analysis_type in ['regression', 'classification']:
                # Try to identify target and features
                target = self._identify_target_variable(query_clean, columns)
                if target:
                    parameters['target'] = target
                    features = [col for col in columns if col != target]
                    if features:
                        parameters['features'] = features
                else:
                    parameters['columns'] = columns
            else:
                parameters['columns'] = columns
        
        parsed_query = {
            'original_query': query,
            'analysis_type': analysis_type,
            'parameters': parameters,
            'detected_columns': columns,
            'confidence': self._calculate_confidence(query_clean, analysis_type)
        }
        
        logger.info(f"Parsed query as: {analysis_type} with parameters: {parameters}")
        
        return parsed_query
    
    def _identify_analysis_type(self, query: str) -> str:
        """Identify the type of analysis from the query"""
        
        # Count keyword matches for each analysis type
        type_scores = {}
        
        for analysis_type, keywords in self.analysis_keywords.items():
            score = sum(1 for keyword in keywords if keyword in query)
            if score > 0:
                type_scores[analysis_type] = score
        
        # Return the analysis type with highest score
        if type_scores:
            return max(type_scores, key=type_scores.get)
        else:
            return 'descriptive'  # Default fallback
    
    def _extract_columns(self, query: str, available_columns: List[str]) -> List[str]:
        """Extract column names mentioned in the query"""
        
        detected_columns = []
        
        if available_columns:
            for column in available_columns:
                # Check for exact matches and partial matches
                column_lower = column.lower()
                if column_lower in query or any(word in query for word in column_lower.split('_')):
                    detected_columns.append(column)
        
        # Also look for quoted column names
        quoted_matches = re.findall(r'"([^"]*)"', query)
        quoted_matches.extend(re.findall(r"'([^']*)'", query))
        
        for match in quoted_matches:
            if match not in detected_columns:
                detected_columns.append(match)
        
        return detected_columns
    
    def _extract_parameters(self, query: str, analysis_type: str) -> Dict[str, Any]:
        """Extract analysis-specific parameters from the query"""
        
        parameters = {}
        
        # Common parameters
        if 'plot' in query or 'chart' in query or 'visualize' in query:
            parameters['include_plots'] = True
        
        # Analysis-specific parameters
        if analysis_type == 'correlation':
            if 'pearson' in query:
                parameters['method'] = 'pearson'
            elif 'spearman' in query:
                parameters['method'] = 'spearman'
            elif 'kendall' in query:
                parameters['method'] = 'kendall'
            
            # Look for threshold values
            threshold_match = re.search(r'threshold\s*[><=]\s*(\d*\.?\d+)', query)
            if threshold_match:
                parameters['threshold'] = float(threshold_match.group(1))
        
        elif analysis_type == 'regression':
            if 'linear' in query:
                parameters['model_type'] = 'linear'
            elif 'random forest' in query or 'rf' in query:
                parameters['model_type'] = 'random_forest'
        
        elif analysis_type == 'classification':
            if 'logistic' in query:
                parameters['algorithm'] = 'logistic_regression'
            elif 'random forest' in query or 'rf' in query:
                parameters['algorithm'] = 'random_forest'
        
        elif analysis_type == 'clustering':
            # Look for number of clusters
            cluster_match = re.search(r'(\d+)\s*cluster', query)
            if cluster_match:
                parameters['n_clusters'] = int(cluster_match.group(1))
            
            if 'kmeans' in query or 'k-means' in query:
                parameters['algorithm'] = 'kmeans'
        
        elif analysis_type == 'hypothesis_testing':
            if 't-test' in query or 't test' in query:
                parameters['test_type'] = 't_test'
            
            # Look for confidence level
            conf_match = re.search(r'(\d+)%\s*confidence', query)
            if conf_match:
                parameters['confidence_level'] = float(conf_match.group(1)) / 100
        
        return parameters
    
    def _identify_target_variable(self, query: str, columns: List[str]) -> Optional[str]:
        """Try to identify the target variable for supervised learning"""
        
        # Look for patterns that suggest target variable
        target_patterns = [
            r'predict\s+(\w+)',
            r'target\s+(\w+)',
            r'outcome\s+(\w+)',
            r'dependent\s+variable\s+(\w+)',
            r'(\w+)\s+as\s+target'
        ]
        
        for pattern in target_patterns:
            match = re.search(pattern, query)
            if match:
                potential_target = match.group(1)
                # Check if it matches any available columns
                for col in columns:
                    if potential_target.lower() in col.lower() or col.lower() in potential_target.lower():
                        return col
        
        return None
    
    def _calculate_confidence(self, query: str, analysis_type: str) -> float:
        """Calculate confidence score for the parsed analysis type"""
        
        keywords = self.analysis_keywords.get(analysis_type, [])
        matches = sum(1 for keyword in keywords if keyword in query)
        
        # Base confidence on number of matching keywords
        if matches == 0:
            return 0.3  # Low confidence
        elif matches == 1:
            return 0.6  # Medium confidence
        elif matches == 2:
            return 0.8  # High confidence
        else:
            return 0.95  # Very high confidence
    
    async def suggest_analysis_types(self, query: str) -> List[Dict[str, Any]]:
        """Suggest possible analysis types for ambiguous queries"""
        
        query_clean = query.lower().strip()
        suggestions = []
        
        for analysis_type, keywords in self.analysis_keywords.items():
            score = sum(1 for keyword in keywords if keyword in query_clean)
            if score > 0:
                suggestions.append({
                    'analysis_type': analysis_type,
                    'confidence': min(score * 0.3, 1.0),
                    'matching_keywords': [kw for kw in keywords if kw in query_clean]
                })
        
        # Sort by confidence
        suggestions.sort(key=lambda x: x['confidence'], reverse=True)
        
        return suggestions[:3]  # Return top 3 suggestions
