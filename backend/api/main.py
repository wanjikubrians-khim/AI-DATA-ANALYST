"""
AI Data Analyst - Main API Application
"""

from fastapi import FastAPI, HTTPException, UploadFile, File, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
import uvicorn
import os
from pathlib import Path
import logging

from backend.core.data_processor import DataProcessor
from backend.core.analysis_engine import AnalysisEngine
from backend.core.nlp_processor import NLPProcessor
from backend.core.report_generator import ReportGenerator
from backend.services.file_handler import FileHandler
from shared.config.settings import Settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="AI Data Analyst API",
    description="Advanced AI-powered data analysis and statistics platform",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize core services
settings = Settings()
data_processor = DataProcessor()
analysis_engine = AnalysisEngine()
nlp_processor = NLPProcessor()
report_generator = ReportGenerator()
file_handler = FileHandler()


@app.on_event("startup")
async def startup_event():
    """Initialize application on startup"""
    logger.info("Starting AI Data Analyst API...")
    
    # Create necessary directories
    os.makedirs("data/uploads", exist_ok=True)
    os.makedirs("reports/generated", exist_ok=True)
    
    logger.info("API startup complete")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on application shutdown"""
    logger.info("Shutting down AI Data Analyst API...")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "AI Data Analyst API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "docs": "/api/docs",
            "health": "/health",
            "upload": "/api/upload",
            "analyze": "/api/analyze",
            "query": "/api/query"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "services": {
            "data_processor": "active",
            "analysis_engine": "active",
            "nlp_processor": "active",
            "report_generator": "active"
        }
    }


@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    """Upload and process data files"""
    try:
        # Validate file type
        allowed_types = ['.csv', '.xlsx', '.xls', '.json', '.py', '.sql', '.md', '.txt', '.pdf']
        file_extension = Path(file.filename).suffix.lower()
        
        if file_extension not in allowed_types:
            raise HTTPException(
                status_code=400,
                detail=f"File type {file_extension} not supported. Allowed types: {allowed_types}"
            )
        
        # Save uploaded file
        upload_path = f"data/uploads/{file.filename}"
        content = await file.read()
        
        with open(upload_path, "wb") as f:
            f.write(content)
        
        # Process file based on type
        file_info = await file_handler.process_file(upload_path, file_extension)
        
        return {
            "message": "File uploaded successfully",
            "filename": file.filename,
            "file_type": file_extension,
            "file_info": file_info,
            "upload_path": upload_path
        }
    
    except Exception as e:
        logger.error(f"File upload error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"File upload failed: {str(e)}")


@app.post("/api/analyze")
async def analyze_data(request: dict):
    """Perform data analysis based on request parameters"""
    try:
        file_path = request.get("file_path")
        analysis_type = request.get("analysis_type", "descriptive")
        parameters = request.get("parameters", {})
        
        if not file_path:
            raise HTTPException(status_code=400, detail="file_path is required")
        
        # Load and preprocess data
        data = await data_processor.load_data(file_path)
        cleaned_data = await data_processor.clean_data(data, parameters.get("cleaning_options", {}))
        
        # Perform analysis
        analysis_results = await analysis_engine.analyze(
            data=cleaned_data,
            analysis_type=analysis_type,
            parameters=parameters
        )
        
        return {
            "status": "success",
            "analysis_type": analysis_type,
            "results": analysis_results,
            "data_info": {
                "shape": cleaned_data.shape if hasattr(cleaned_data, 'shape') else None,
                "columns": list(cleaned_data.columns) if hasattr(cleaned_data, 'columns') else None
            }
        }
    
    except Exception as e:
        logger.error(f"Analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@app.post("/api/query")
async def natural_language_query(request: dict):
    """Process natural language queries and execute analysis"""
    try:
        query = request.get("query")
        file_path = request.get("file_path")
        context = request.get("context", {})
        
        if not query:
            raise HTTPException(status_code=400, detail="query is required")
        
        # Process natural language query
        parsed_query = await nlp_processor.parse_query(query, context)
        
        # Load data if file path provided
        data = None
        if file_path:
            data = await data_processor.load_data(file_path)
        
        # Execute the parsed query
        results = await analysis_engine.execute_query(
            parsed_query=parsed_query,
            data=data,
            context=context
        )
        
        return {
            "status": "success",
            "original_query": query,
            "parsed_query": parsed_query,
            "results": results
        }
    
    except Exception as e:
        logger.error(f"Query processing error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Query processing failed: {str(e)}")


@app.post("/api/generate-report")
async def generate_report(background_tasks: BackgroundTasks, request: dict):
    """Generate comprehensive analysis report"""
    try:
        file_path = request.get("file_path")
        report_type = request.get("report_type", "full")
        format_type = request.get("format", "pdf")
        parameters = request.get("parameters", {})
        
        if not file_path:
            raise HTTPException(status_code=400, detail="file_path is required")
        
        # Generate report in background
        report_id = f"report_{hash(file_path)}_{format_type}"
        
        background_tasks.add_task(
            report_generator.generate_report,
            file_path=file_path,
            report_type=report_type,
            format_type=format_type,
            parameters=parameters,
            report_id=report_id
        )
        
        return {
            "status": "accepted",
            "message": "Report generation started",
            "report_id": report_id,
            "estimated_time": "2-5 minutes"
        }
    
    except Exception as e:
        logger.error(f"Report generation error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Report generation failed: {str(e)}")


@app.get("/api/report/{report_id}")
async def get_report_status(report_id: str):
    """Get report generation status and download link"""
    try:
        status = await report_generator.get_report_status(report_id)
        return status
    
    except Exception as e:
        logger.error(f"Report status error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get report status: {str(e)}")


@app.get("/api/supported-formats")
async def get_supported_formats():
    """Get list of supported file formats and analysis types"""
    return {
        "file_formats": {
            "data_files": [".csv", ".xlsx", ".xls", ".json"],
            "script_files": [".py", ".sql", ".r"],
            "document_files": [".md", ".txt", ".pdf"],
        },
        "analysis_types": [
            "descriptive",
            "correlation",
            "regression",
            "classification",
            "clustering",
            "time_series",
            "hypothesis_testing",
            "custom"
        ],
        "output_formats": ["json", "csv", "pdf", "html", "markdown"]
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
