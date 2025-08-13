"""
Data Processor - Core data loading and preprocessing functionality
"""

import pandas as pd
import numpy as np
import json
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional, Union
import asyncio

logger = logging.getLogger(__name__)


class DataProcessor:
    """Handles data loading, cleaning, and preprocessing operations"""
    
    def __init__(self):
        self.supported_formats = {
            '.csv': self._load_csv,
            '.xlsx': self._load_excel,
            '.xls': self._load_excel,
            '.json': self._load_json,
            '.parquet': self._load_parquet,
            '.feather': self._load_feather,
            '.pickle': self._load_pickle,
            '.pkl': self._load_pickle,
        }
        
    async def load_data(self, file_path: str, **kwargs) -> pd.DataFrame:
        """
        Load data from various file formats
        
        Args:
            file_path: Path to the data file
            **kwargs: Additional parameters for specific loaders
            
        Returns:
            pandas.DataFrame: Loaded data
        """
        try:
            file_path = Path(file_path)
            file_extension = file_path.suffix.lower()
            
            if file_extension not in self.supported_formats:
                raise ValueError(f"Unsupported file format: {file_extension}")
            
            logger.info(f"Loading data from {file_path}")
            
            # Load data using appropriate loader
            loader_func = self.supported_formats[file_extension]
            data = await asyncio.to_thread(loader_func, file_path, **kwargs)
            
            logger.info(f"Loaded data with shape: {data.shape}")
            return data
            
        except Exception as e:
            logger.error(f"Error loading data from {file_path}: {str(e)}")
            raise
    
    def _load_csv(self, file_path: Path, **kwargs) -> pd.DataFrame:
        """Load CSV file"""
        default_params = {
            'encoding': 'utf-8',
            'low_memory': False,
            'na_values': ['', 'NA', 'N/A', 'NULL', 'null', 'None', 'none']
        }
        default_params.update(kwargs)
        
        try:
            return pd.read_csv(file_path, **default_params)
        except UnicodeDecodeError:
            # Try with different encodings
            for encoding in ['latin-1', 'cp1252', 'iso-8859-1']:
                try:
                    default_params['encoding'] = encoding
                    return pd.read_csv(file_path, **default_params)
                except UnicodeDecodeError:
                    continue
            raise ValueError(f"Could not decode file with any common encoding")
    
    def _load_excel(self, file_path: Path, **kwargs) -> pd.DataFrame:
        """Load Excel file"""
        default_params = {
            'na_values': ['', 'NA', 'N/A', 'NULL', 'null', 'None', 'none']
        }
        default_params.update(kwargs)
        
        # If no sheet specified, try to load all sheets and combine
        if 'sheet_name' not in kwargs:
            excel_file = pd.ExcelFile(file_path)
            if len(excel_file.sheet_names) == 1:
                return pd.read_excel(file_path, sheet_name=0, **default_params)
            else:
                # Multiple sheets - load first one by default
                logger.warning(f"Multiple sheets found: {excel_file.sheet_names}. Loading first sheet.")
                return pd.read_excel(file_path, sheet_name=0, **default_params)
        
        return pd.read_excel(file_path, **default_params)
    
    def _load_json(self, file_path: Path, **kwargs) -> pd.DataFrame:
        """Load JSON file"""
        try:
            # Try to load as pandas DataFrame directly
            return pd.read_json(file_path, **kwargs)
        except ValueError:
            # If that fails, load as dict and try to normalize
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if isinstance(data, list):
                return pd.DataFrame(data)
            elif isinstance(data, dict):
                return pd.json_normalize(data)
            else:
                raise ValueError("Cannot convert JSON data to DataFrame")
    
    def _load_parquet(self, file_path: Path, **kwargs) -> pd.DataFrame:
        """Load Parquet file"""
        return pd.read_parquet(file_path, **kwargs)
    
    def _load_feather(self, file_path: Path, **kwargs) -> pd.DataFrame:
        """Load Feather file"""
        return pd.read_feather(file_path, **kwargs)
    
    def _load_pickle(self, file_path: Path, **kwargs) -> pd.DataFrame:
        """Load Pickle file"""
        return pd.read_pickle(file_path, **kwargs)
    
    async def clean_data(self, data: pd.DataFrame, options: Dict[str, Any] = None) -> pd.DataFrame:
        """
        Clean and preprocess data based on specified options
        
        Args:
            data: Input DataFrame
            options: Cleaning options dictionary
            
        Returns:
            pandas.DataFrame: Cleaned data
        """
        if options is None:
            options = {}
        
        logger.info(f"Starting data cleaning for dataset with shape: {data.shape}")
        
        # Make a copy to avoid modifying original data
        cleaned_data = data.copy()
        
        # Remove duplicates
        if options.get('remove_duplicates', True):
            initial_shape = cleaned_data.shape
            cleaned_data = cleaned_data.drop_duplicates()
            logger.info(f"Removed {initial_shape[0] - cleaned_data.shape[0]} duplicate rows")
        
        # Handle missing values
        missing_strategy = options.get('missing_strategy', 'auto')
        if missing_strategy != 'ignore':
            cleaned_data = await self._handle_missing_values(cleaned_data, missing_strategy)
        
        # Remove outliers
        if options.get('remove_outliers', False):
            outlier_method = options.get('outlier_method', 'iqr')
            cleaned_data = await self._remove_outliers(cleaned_data, outlier_method)
        
        # Convert data types
        if options.get('auto_convert_types', True):
            cleaned_data = await self._optimize_data_types(cleaned_data)
        
        # Standardize column names
        if options.get('standardize_columns', True):
            cleaned_data = self._standardize_column_names(cleaned_data)
        
        logger.info(f"Data cleaning completed. Final shape: {cleaned_data.shape}")
        return cleaned_data
    
    async def _handle_missing_values(self, data: pd.DataFrame, strategy: str) -> pd.DataFrame:
        """Handle missing values based on strategy"""
        
        if strategy == 'auto':
            # Automatically choose strategy based on data type and missing percentage
            for column in data.columns:
                missing_pct = data[column].isnull().sum() / len(data)
                
                if missing_pct > 0.7:  # Too many missing values
                    logger.warning(f"Column '{column}' has {missing_pct:.1%} missing values. Consider dropping.")
                    continue
                
                if data[column].dtype in ['int64', 'float64']:
                    # Numerical columns - use median for robustness
                    data[column].fillna(data[column].median(), inplace=True)
                elif data[column].dtype == 'object':
                    # Categorical columns - use mode
                    mode_value = data[column].mode()
                    if len(mode_value) > 0:
                        data[column].fillna(mode_value[0], inplace=True)
                elif data[column].dtype == 'datetime64[ns]':
                    # Date columns - forward fill
                    data[column].fillna(method='ffill', inplace=True)
        
        elif strategy == 'drop':
            data = data.dropna()
        elif strategy == 'forward_fill':
            data = data.fillna(method='ffill')
        elif strategy == 'backward_fill':
            data = data.fillna(method='bfill')
        elif strategy == 'mean':
            numerical_columns = data.select_dtypes(include=[np.number]).columns
            data[numerical_columns] = data[numerical_columns].fillna(data[numerical_columns].mean())
        elif strategy == 'median':
            numerical_columns = data.select_dtypes(include=[np.number]).columns
            data[numerical_columns] = data[numerical_columns].fillna(data[numerical_columns].median())
        
        return data
    
    async def _remove_outliers(self, data: pd.DataFrame, method: str) -> pd.DataFrame:
        """Remove outliers using specified method"""
        
        numerical_columns = data.select_dtypes(include=[np.number]).columns
        
        if method == 'iqr':
            for column in numerical_columns:
                Q1 = data[column].quantile(0.25)
                Q3 = data[column].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                
                outliers_mask = (data[column] < lower_bound) | (data[column] > upper_bound)
                data = data[~outliers_mask]
        
        elif method == 'zscore':
            from scipy import stats
            z_scores = np.abs(stats.zscore(data[numerical_columns]))
            data = data[(z_scores < 3).all(axis=1)]
        
        return data
    
    async def _optimize_data_types(self, data: pd.DataFrame) -> pd.DataFrame:
        """Optimize data types for memory efficiency"""
        
        for column in data.columns:
            col_type = data[column].dtype
            
            if col_type == 'object':
                # Try to convert to numeric
                try:
                    data[column] = pd.to_numeric(data[column], downcast='integer')
                except (ValueError, TypeError):
                    # Try to convert to datetime
                    try:
                        data[column] = pd.to_datetime(data[column])
                    except (ValueError, TypeError):
                        # Try to convert to category if unique values are limited
                        unique_ratio = data[column].nunique() / len(data)
                        if unique_ratio < 0.5:  # Less than 50% unique values
                            data[column] = data[column].astype('category')
            
            elif col_type in ['int64', 'float64']:
                # Downcast numeric types
                data[column] = pd.to_numeric(data[column], downcast='integer' if 'int' in str(col_type) else 'float')
        
        return data
    
    def _standardize_column_names(self, data: pd.DataFrame) -> pd.DataFrame:
        """Standardize column names"""
        # Convert to lowercase, replace spaces and special characters
        new_columns = {}
        for col in data.columns:
            new_col = str(col).lower().strip()
            new_col = new_col.replace(' ', '_').replace('-', '_')
            # Remove special characters except underscores
            new_col = ''.join(c for c in new_col if c.isalnum() or c == '_')
            new_columns[col] = new_col
        
        return data.rename(columns=new_columns)
    
    async def get_data_info(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Get comprehensive information about the dataset"""
        
        info = {
            'shape': data.shape,
            'columns': list(data.columns),
            'dtypes': data.dtypes.astype(str).to_dict(),
            'missing_values': data.isnull().sum().to_dict(),
            'memory_usage': data.memory_usage(deep=True).to_dict(),
            'duplicate_rows': data.duplicated().sum()
        }
        
        # Basic statistics for numerical columns
        numerical_columns = data.select_dtypes(include=[np.number]).columns
        if len(numerical_columns) > 0:
            info['numerical_summary'] = data[numerical_columns].describe().to_dict()
        
        # Value counts for categorical columns
        categorical_columns = data.select_dtypes(include=['object', 'category']).columns
        categorical_info = {}
        for col in categorical_columns:
            if data[col].nunique() <= 20:  # Only for columns with reasonable number of unique values
                categorical_info[col] = data[col].value_counts().head(10).to_dict()
        
        if categorical_info:
            info['categorical_summary'] = categorical_info
        
        return info
