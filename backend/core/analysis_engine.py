"""
Analysis Engine - Core statistical analysis and machine learning functionality
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, Any, List, Optional, Union
import asyncio
from scipy import stats
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import classification_report, regression_metrics
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.cluster import KMeans
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

logger = logging.getLogger(__name__)


class AnalysisEngine:
    """Core analysis engine for statistical analysis and machine learning"""
    
    def __init__(self):
        self.analysis_methods = {
            'descriptive': self._descriptive_analysis,
            'correlation': self._correlation_analysis,
            'regression': self._regression_analysis,
            'classification': self._classification_analysis,
            'clustering': self._clustering_analysis,
            'time_series': self._time_series_analysis,
            'hypothesis_testing': self._hypothesis_testing,
            'custom': self._custom_analysis
        }
    
    async def analyze(self, data: pd.DataFrame, analysis_type: str, parameters: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Perform analysis based on type and parameters
        
        Args:
            data: Input DataFrame
            analysis_type: Type of analysis to perform
            parameters: Analysis parameters
            
        Returns:
            Dict containing analysis results
        """
        if parameters is None:
            parameters = {}
        
        if analysis_type not in self.analysis_methods:
            raise ValueError(f"Unsupported analysis type: {analysis_type}")
        
        logger.info(f"Starting {analysis_type} analysis")
        
        try:
            # Execute analysis method
            analysis_method = self.analysis_methods[analysis_type]
            results = await asyncio.to_thread(analysis_method, data, parameters)
            
            logger.info(f"Completed {analysis_type} analysis")
            return results
            
        except Exception as e:
            logger.error(f"Error in {analysis_type} analysis: {str(e)}")
            raise
    
    async def execute_query(self, parsed_query: Dict[str, Any], data: pd.DataFrame = None, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Execute a parsed natural language query
        
        Args:
            parsed_query: Parsed query from NLP processor
            data: Data to analyze
            context: Additional context
            
        Returns:
            Dict containing query results
        """
        if context is None:
            context = {}
        
        # Extract analysis type and parameters from parsed query
        analysis_type = parsed_query.get('analysis_type', 'descriptive')
        parameters = parsed_query.get('parameters', {})
        
        # If data is provided, use it for analysis
        if data is not None:
            return await self.analyze(data, analysis_type, parameters)
        else:
            return {
                'status': 'success',
                'message': 'Query parsed successfully but no data provided for analysis',
                'parsed_query': parsed_query
            }
    
    def _descriptive_analysis(self, data: pd.DataFrame, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Perform descriptive statistical analysis"""
        
        results = {
            'analysis_type': 'descriptive',
            'summary': {},
            'statistics': {},
            'visualizations': []
        }
        
        # Basic info
        results['summary'] = {
            'shape': data.shape,
            'columns': list(data.columns),
            'dtypes': data.dtypes.astype(str).to_dict(),
            'missing_values': data.isnull().sum().to_dict()
        }
        
        # Numerical statistics
        numerical_columns = data.select_dtypes(include=[np.number]).columns.tolist()
        if numerical_columns:
            results['statistics']['numerical'] = data[numerical_columns].describe().to_dict()
            
            # Additional statistics
            for col in numerical_columns:
                col_data = data[col].dropna()
                results['statistics']['numerical'][col].update({
                    'skewness': float(col_data.skew()),
                    'kurtosis': float(col_data.kurtosis()),
                    'variance': float(col_data.var())
                })
        
        # Categorical statistics
        categorical_columns = data.select_dtypes(include=['object', 'category']).columns.tolist()
        if categorical_columns:
            categorical_stats = {}
            for col in categorical_columns:
                value_counts = data[col].value_counts()
                categorical_stats[col] = {
                    'unique_values': int(data[col].nunique()),
                    'most_frequent': str(value_counts.index[0]) if len(value_counts) > 0 else None,
                    'frequency': int(value_counts.iloc[0]) if len(value_counts) > 0 else 0,
                    'value_counts': value_counts.head(10).to_dict()
                }
            results['statistics']['categorical'] = categorical_stats
        
        # Generate visualizations if requested
        if parameters.get('include_plots', True):
            results['visualizations'] = self._generate_descriptive_plots(data, numerical_columns, categorical_columns)
        
        return results
    
    def _correlation_analysis(self, data: pd.DataFrame, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Perform correlation analysis"""
        
        results = {
            'analysis_type': 'correlation',
            'correlation_matrix': {},
            'significant_correlations': [],
            'visualizations': []
        }
        
        # Select numerical columns
        numerical_data = data.select_dtypes(include=[np.number])
        
        if numerical_data.empty:
            return {
                'analysis_type': 'correlation',
                'error': 'No numerical columns found for correlation analysis'
            }
        
        # Calculate correlation matrix
        method = parameters.get('method', 'pearson')
        correlation_matrix = numerical_data.corr(method=method)
        results['correlation_matrix'] = correlation_matrix.to_dict()
        
        # Find significant correlations
        threshold = parameters.get('threshold', 0.5)
        significant_correlations = []
        
        for i in range(len(correlation_matrix.columns)):
            for j in range(i + 1, len(correlation_matrix.columns)):
                col1 = correlation_matrix.columns[i]
                col2 = correlation_matrix.columns[j]
                corr_value = correlation_matrix.iloc[i, j]
                
                if abs(corr_value) >= threshold:
                    significant_correlations.append({
                        'variable1': col1,
                        'variable2': col2,
                        'correlation': float(corr_value),
                        'strength': self._interpret_correlation_strength(abs(corr_value))
                    })
        
        results['significant_correlations'] = sorted(
            significant_correlations, 
            key=lambda x: abs(x['correlation']), 
            reverse=True
        )
        
        # Generate correlation heatmap
        results['visualizations'].append({
            'type': 'heatmap',
            'title': f'{method.capitalize()} Correlation Matrix',
            'data': correlation_matrix.to_dict(),
            'description': f'Correlation matrix using {method} method'
        })
        
        return results
    
    def _regression_analysis(self, data: pd.DataFrame, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Perform regression analysis"""
        
        target_column = parameters.get('target')
        feature_columns = parameters.get('features', [])
        model_type = parameters.get('model_type', 'linear')
        
        if not target_column:
            return {
                'analysis_type': 'regression',
                'error': 'Target column not specified'
            }
        
        # Prepare data
        if not feature_columns:
            # Use all numerical columns except target
            feature_columns = data.select_dtypes(include=[np.number]).columns.tolist()
            if target_column in feature_columns:
                feature_columns.remove(target_column)
        
        # Clean data
        analysis_data = data[[target_column] + feature_columns].dropna()
        X = analysis_data[feature_columns]
        y = analysis_data[target_column]
        
        # Split data
        test_size = parameters.get('test_size', 0.2)
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size, random_state=42)
        
        # Scale features
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        # Train model
        if model_type == 'linear':
            model = LinearRegression()
        elif model_type == 'random_forest':
            model = RandomForestRegressor(random_state=42)
        else:
            model = LinearRegression()
        
        model.fit(X_train_scaled, y_train)
        
        # Make predictions
        y_pred_train = model.predict(X_train_scaled)
        y_pred_test = model.predict(X_test_scaled)
        
        # Calculate metrics
        from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
        
        results = {
            'analysis_type': 'regression',
            'model_type': model_type,
            'target_variable': target_column,
            'feature_variables': feature_columns,
            'metrics': {
                'train': {
                    'r2_score': float(r2_score(y_train, y_pred_train)),
                    'mse': float(mean_squared_error(y_train, y_pred_train)),
                    'mae': float(mean_absolute_error(y_train, y_pred_train)),
                    'rmse': float(np.sqrt(mean_squared_error(y_train, y_pred_train)))
                },
                'test': {
                    'r2_score': float(r2_score(y_test, y_pred_test)),
                    'mse': float(mean_squared_error(y_test, y_pred_test)),
                    'mae': float(mean_absolute_error(y_test, y_pred_test)),
                    'rmse': float(np.sqrt(mean_squared_error(y_test, y_pred_test)))
                }
            }
        }
        
        # Feature importance for tree-based models
        if hasattr(model, 'feature_importances_'):
            feature_importance = dict(zip(feature_columns, model.feature_importances_))
            results['feature_importance'] = {k: float(v) for k, v in feature_importance.items()}
        
        # Coefficients for linear models
        if hasattr(model, 'coef_'):
            coefficients = dict(zip(feature_columns, model.coef_))
            results['coefficients'] = {k: float(v) for k, v in coefficients.items()}
            if hasattr(model, 'intercept_'):
                results['intercept'] = float(model.intercept_)
        
        return results
    
    def _classification_analysis(self, data: pd.DataFrame, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Perform classification analysis"""
        
        target_column = parameters.get('target')
        feature_columns = parameters.get('features', [])
        algorithm = parameters.get('algorithm', 'random_forest')
        
        if not target_column:
            return {
                'analysis_type': 'classification',
                'error': 'Target column not specified'
            }
        
        # Prepare features
        if not feature_columns:
            feature_columns = data.select_dtypes(include=[np.number]).columns.tolist()
            if target_column in feature_columns:
                feature_columns.remove(target_column)
        
        # Clean data
        analysis_data = data[[target_column] + feature_columns].dropna()
        X = analysis_data[feature_columns]
        y = analysis_data[target_column]
        
        # Encode target if necessary
        label_encoder = LabelEncoder()
        y_encoded = label_encoder.fit_transform(y)
        
        # Split data
        test_size = parameters.get('test_size', 0.2)
        X_train, X_test, y_train, y_test = train_test_split(X, y_encoded, test_size=test_size, random_state=42)
        
        # Scale features
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        # Train model
        if algorithm == 'logistic_regression':
            model = LogisticRegression(random_state=42, max_iter=1000)
        elif algorithm == 'random_forest':
            model = RandomForestClassifier(random_state=42)
        else:
            model = RandomForestClassifier(random_state=42)
        
        model.fit(X_train_scaled, y_train)
        
        # Make predictions
        y_pred_test = model.predict(X_test_scaled)
        
        # Calculate metrics
        from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
        
        results = {
            'analysis_type': 'classification',
            'algorithm': algorithm,
            'target_variable': target_column,
            'feature_variables': feature_columns,
            'classes': label_encoder.classes_.tolist(),
            'metrics': {
                'accuracy': float(accuracy_score(y_test, y_pred_test)),
                'precision': float(precision_score(y_test, y_pred_test, average='weighted')),
                'recall': float(recall_score(y_test, y_pred_test, average='weighted')),
                'f1_score': float(f1_score(y_test, y_pred_test, average='weighted'))
            }
        }
        
        # Classification report
        report = classification_report(y_test, y_pred_test, target_names=label_encoder.classes_, output_dict=True)
        results['classification_report'] = report
        
        # Feature importance
        if hasattr(model, 'feature_importances_'):
            feature_importance = dict(zip(feature_columns, model.feature_importances_))
            results['feature_importance'] = {k: float(v) for k, v in feature_importance.items()}
        
        return results
    
    def _clustering_analysis(self, data: pd.DataFrame, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Perform clustering analysis"""
        
        feature_columns = parameters.get('features', [])
        algorithm = parameters.get('algorithm', 'kmeans')
        n_clusters = parameters.get('n_clusters', 3)
        
        # Prepare features
        if not feature_columns:
            feature_columns = data.select_dtypes(include=[np.number]).columns.tolist()
        
        # Clean data
        analysis_data = data[feature_columns].dropna()
        
        # Scale features
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(analysis_data)
        
        # Perform clustering
        if algorithm == 'kmeans':
            model = KMeans(n_clusters=n_clusters, random_state=42)
            clusters = model.fit_predict(X_scaled)
            
            results = {
                'analysis_type': 'clustering',
                'algorithm': algorithm,
                'n_clusters': n_clusters,
                'feature_variables': feature_columns,
                'cluster_centers': model.cluster_centers_.tolist(),
                'inertia': float(model.inertia_),
                'clusters': clusters.tolist()
            }
            
            # Calculate silhouette score
            from sklearn.metrics import silhouette_score
            silhouette_avg = silhouette_score(X_scaled, clusters)
            results['silhouette_score'] = float(silhouette_avg)
        
        return results
    
    def _time_series_analysis(self, data: pd.DataFrame, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Perform time series analysis"""
        
        date_column = parameters.get('date_column')
        value_column = parameters.get('value_column')
        
        if not date_column or not value_column:
            return {
                'analysis_type': 'time_series',
                'error': 'Date and value columns must be specified'
            }
        
        # Prepare time series data
        ts_data = data[[date_column, value_column]].copy()
        ts_data[date_column] = pd.to_datetime(ts_data[date_column])
        ts_data = ts_data.sort_values(date_column).dropna()
        
        # Basic time series statistics
        series = ts_data[value_column]
        
        results = {
            'analysis_type': 'time_series',
            'date_column': date_column,
            'value_column': value_column,
            'period_range': {
                'start': str(ts_data[date_column].min()),
                'end': str(ts_data[date_column].max()),
                'periods': len(ts_data)
            },
            'statistics': {
                'mean': float(series.mean()),
                'std': float(series.std()),
                'min': float(series.min()),
                'max': float(series.max()),
                'trend': self._calculate_trend(series)
            }
        }
        
        return results
    
    def _hypothesis_testing(self, data: pd.DataFrame, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Perform statistical hypothesis testing"""
        
        test_type = parameters.get('test_type', 't_test')
        columns = parameters.get('columns', [])
        confidence_level = parameters.get('confidence_level', 0.95)
        
        results = {
            'analysis_type': 'hypothesis_testing',
            'test_type': test_type,
            'confidence_level': confidence_level,
            'alpha': 1 - confidence_level
        }
        
        if test_type == 't_test' and len(columns) >= 1:
            # One-sample t-test
            column = columns[0]
            sample_data = data[column].dropna()
            
            # Test against population mean (default: 0)
            population_mean = parameters.get('population_mean', 0)
            
            t_statistic, p_value = stats.ttest_1samp(sample_data, population_mean)
            
            results['test_results'] = {
                'column': column,
                'sample_mean': float(sample_data.mean()),
                'sample_size': len(sample_data),
                'population_mean': population_mean,
                't_statistic': float(t_statistic),
                'p_value': float(p_value),
                'reject_null': p_value < (1 - confidence_level),
                'interpretation': f"{'Reject' if p_value < (1 - confidence_level) else 'Fail to reject'} null hypothesis"
            }
        
        return results
    
    def _custom_analysis(self, data: pd.DataFrame, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Handle custom analysis requests"""
        
        return {
            'analysis_type': 'custom',
            'message': 'Custom analysis functionality to be implemented based on specific requirements',
            'parameters': parameters
        }
    
    def _generate_descriptive_plots(self, data: pd.DataFrame, numerical_columns: List[str], categorical_columns: List[str]) -> List[Dict[str, Any]]:
        """Generate descriptive visualizations"""
        
        plots = []
        
        # Histograms for numerical columns
        for col in numerical_columns[:5]:  # Limit to first 5 columns
            plots.append({
                'type': 'histogram',
                'title': f'Distribution of {col}',
                'column': col,
                'description': f'Histogram showing the distribution of {col}'
            })
        
        # Bar plots for categorical columns
        for col in categorical_columns[:3]:  # Limit to first 3 columns
            value_counts = data[col].value_counts().head(10)
            plots.append({
                'type': 'bar_plot',
                'title': f'Frequency of {col}',
                'column': col,
                'data': value_counts.to_dict(),
                'description': f'Bar plot showing frequency of categories in {col}'
            })
        
        return plots
    
    def _interpret_correlation_strength(self, correlation: float) -> str:
        """Interpret correlation strength"""
        abs_corr = abs(correlation)
        if abs_corr >= 0.8:
            return 'Very Strong'
        elif abs_corr >= 0.6:
            return 'Strong'
        elif abs_corr >= 0.4:
            return 'Moderate'
        elif abs_corr >= 0.2:
            return 'Weak'
        else:
            return 'Very Weak'
    
    def _calculate_trend(self, series: pd.Series) -> str:
        """Calculate trend in time series"""
        x = np.arange(len(series))
        slope, _, _, p_value, _ = stats.linregress(x, series.values)
        
        if p_value < 0.05:  # Significant trend
            if slope > 0:
                return 'Increasing'
            else:
                return 'Decreasing'
        else:
            return 'No significant trend'
