"""
Application Settings and Configuration
"""

import os
from pydantic_settings import BaseSettings
from pydantic import validator
from typing import Optional, List, Dict, Any
from pathlib import Path


class Settings(BaseSettings):
    """Application settings and configuration"""
    
    # Application
    APP_NAME: str = "AI Data Analyst"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # API Configuration
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_PREFIX: str = "/api"
    
    # Database Configuration
    DATABASE_URL: Optional[str] = None
    REDIS_URL: str = "redis://localhost:6379"
    
    # File Storage
    UPLOAD_DIR: str = "data/uploads"
    REPORTS_DIR: str = "reports/generated"
    TEMP_DIR: str = "data/temp"
    MAX_FILE_SIZE: int = 100 * 1024 * 1024  # 100MB
    
    # AI/ML Configuration
    OPENAI_API_KEY: Optional[str] = None
    HUGGINGFACE_API_KEY: Optional[str] = None
    DEFAULT_MODEL: str = "gpt-3.5-turbo"
    MAX_TOKENS: int = 4096
    TEMPERATURE: float = 0.7
    
    # Analysis Settings
    MAX_ROWS_PREVIEW: int = 1000
    MAX_COLUMNS_PREVIEW: int = 50
    DEFAULT_CONFIDENCE_LEVEL: float = 0.95
    
    # Visualization Settings
    PLOT_DPI: int = 300
    PLOT_WIDTH: int = 12
    PLOT_HEIGHT: int = 8
    DEFAULT_COLORMAP: str = "viridis"
    
    # Report Generation
    REPORT_TIMEOUT: int = 300  # 5 minutes
    REPORT_TEMPLATE_DIR: str = "shared/templates"
    
    # Security
    SECRET_KEY: str = "your-secret-key-here"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Plugin System
    PLUGINS_DIR: str = "plugins"
    ENABLED_PLUGINS: str = "statistics,ml,visualization"
    
    # Performance
    MAX_WORKERS: int = 4
    MEMORY_LIMIT_GB: float = 8.0
    PROCESSING_TIMEOUT: int = 600  # 10 minutes
    
    class Config:
        env_file = ".env"
        case_sensitive = True
    
    @validator("UPLOAD_DIR", "REPORTS_DIR", "TEMP_DIR", pre=True)
    def create_directories(cls, v):
        """Create directories if they don't exist"""
        Path(v).mkdir(parents=True, exist_ok=True)
        return v
    
    @validator("MAX_FILE_SIZE", pre=True)
    def validate_file_size(cls, v):
        """Validate file size is reasonable"""
        if isinstance(v, str):
            v = int(v)
        if v > 1024 * 1024 * 1024:  # 1GB
            raise ValueError("Maximum file size cannot exceed 1GB")
        return v
    
    @validator("TEMPERATURE", pre=True)
    def validate_temperature(cls, v):
        """Validate temperature is between 0 and 2"""
        if not 0 <= float(v) <= 2:
            raise ValueError("Temperature must be between 0 and 2")
        return float(v)
    
    @validator("DEFAULT_CONFIDENCE_LEVEL", pre=True)
    def validate_confidence_level(cls, v):
        """Validate confidence level is between 0 and 1"""
        if not 0 < float(v) < 1:
            raise ValueError("Confidence level must be between 0 and 1")
        return float(v)
    
    def get_supported_file_types(self) -> Dict[str, List[str]]:
        """Get supported file types categorized"""
        return {
            "data_files": [".csv", ".xlsx", ".xls", ".json", ".parquet", ".feather"],
            "script_files": [".py", ".sql", ".r", ".jl"],  # Julia files
            "document_files": [".md", ".txt", ".pdf", ".docx"],
            "image_files": [".png", ".jpg", ".jpeg", ".svg", ".pdf"]
        }
    
    def get_analysis_types(self) -> Dict[str, Dict[str, Any]]:
        """Get available analysis types and their configurations"""
        return {
            "descriptive": {
                "name": "Descriptive Statistics",
                "description": "Basic statistical summaries and distributions",
                "parameters": ["columns", "include_plots"]
            },
            "correlation": {
                "name": "Correlation Analysis",
                "description": "Correlation matrices and relationships",
                "parameters": ["method", "columns", "threshold"]
            },
            "regression": {
                "name": "Regression Analysis",
                "description": "Linear and non-linear regression modeling",
                "parameters": ["target", "features", "model_type"]
            },
            "classification": {
                "name": "Classification",
                "description": "Classification modeling and prediction",
                "parameters": ["target", "features", "algorithm", "test_size"]
            },
            "clustering": {
                "name": "Clustering",
                "description": "Unsupervised clustering analysis",
                "parameters": ["features", "algorithm", "n_clusters"]
            },
            "time_series": {
                "name": "Time Series Analysis",
                "description": "Time series analysis and forecasting",
                "parameters": ["date_column", "value_column", "forecast_periods"]
            },
            "hypothesis_testing": {
                "name": "Hypothesis Testing",
                "description": "Statistical hypothesis tests",
                "parameters": ["test_type", "columns", "confidence_level"]
            }
        }
    
    def get_visualization_types(self) -> Dict[str, Dict[str, Any]]:
        """Get available visualization types"""
        return {
            "histogram": {
                "name": "Histogram",
                "description": "Distribution of numerical data",
                "parameters": ["column", "bins", "density"]
            },
            "boxplot": {
                "name": "Box Plot",
                "description": "Distribution and outliers",
                "parameters": ["columns", "groupby"]
            },
            "scatterplot": {
                "name": "Scatter Plot",
                "description": "Relationship between two variables",
                "parameters": ["x_column", "y_column", "color_by"]
            },
            "lineplot": {
                "name": "Line Plot",
                "description": "Trends over time or sequence",
                "parameters": ["x_column", "y_column", "groupby"]
            },
            "heatmap": {
                "name": "Heatmap",
                "description": "Correlation or value matrices",
                "parameters": ["columns", "annot", "colormap"]
            },
            "barplot": {
                "name": "Bar Plot",
                "description": "Categorical data comparison",
                "parameters": ["x_column", "y_column", "aggregation"]
            }
        }


# Global settings instance
settings = Settings()
