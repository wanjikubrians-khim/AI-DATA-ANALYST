"""
AI Data Analyst - Desktop Application
Main entry point for the desktop version
"""

import sys
import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import json
import threading
import requests
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent.parent.parent
sys.path.append(str(project_root))

from backend.core.data_processor import DataProcessor
from backend.core.analysis_engine import AnalysisEngine
from backend.core.nlp_processor import NLPProcessor
from shared.config.settings import Settings


class AIDataAnalystApp:
    """Desktop application for AI Data Analyst"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("AI Data Analyst - Desktop Application")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')
        
        # Initialize backend components
        self.data_processor = DataProcessor()
        self.analysis_engine = AnalysisEngine()
        self.nlp_processor = NLPProcessor()
        self.settings = Settings()
        
        # Data storage
        self.current_data = None
        self.current_file_path = None
        
        self.setup_ui()
    
    def setup_ui(self):
        """Set up the user interface"""
        
        # Create main frames
        self.create_menu_bar()
        self.create_toolbar()
        self.create_main_content()
        self.create_status_bar()
    
    def create_menu_bar(self):
        """Create the menu bar"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Open Data File...", command=self.open_file, accelerator="Ctrl+O")
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit, accelerator="Ctrl+Q")
        
        # Analysis menu
        analysis_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Analysis", menu=analysis_menu)
        analysis_menu.add_command(label="Descriptive Statistics", command=lambda: self.run_analysis('descriptive'))
        analysis_menu.add_command(label="Correlation Analysis", command=lambda: self.run_analysis('correlation'))
        analysis_menu.add_command(label="Regression Analysis", command=lambda: self.run_analysis('regression'))
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)
    
    def create_toolbar(self):
        """Create the toolbar"""
        toolbar = ttk.Frame(self.root, style="Toolbar.TFrame")
        toolbar.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)
        
        # File operations
        ttk.Button(toolbar, text="📁 Open File", command=self.open_file).pack(side=tk.LEFT, padx=2)
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, padx=10, fill=tk.Y)
        
        # Analysis buttons
        ttk.Button(toolbar, text="📊 Descriptive", command=lambda: self.run_analysis('descriptive')).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="🔗 Correlation", command=lambda: self.run_analysis('correlation')).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="📈 Regression", command=lambda: self.run_analysis('regression')).pack(side=tk.LEFT, padx=2)
    
    def create_main_content(self):
        """Create the main content area"""
        
        # Create paned window for resizable sections
        main_paned = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_paned.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Left panel - Data and Query input
        left_frame = ttk.LabelFrame(main_paned, text="Data & Query", padding=10)
        main_paned.add(left_frame, weight=1)
        
        # Data info section
        data_info_frame = ttk.LabelFrame(left_frame, text="Current Dataset", padding=5)
        data_info_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.data_info_text = tk.Text(data_info_frame, height=8, wrap=tk.WORD, 
                                     bg='#f8f8f8', state=tk.DISABLED)
        scrollbar1 = ttk.Scrollbar(data_info_frame, orient="vertical", command=self.data_info_text.yview)
        self.data_info_text.configure(yscrollcommand=scrollbar1.set)
        
        self.data_info_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar1.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Natural language query section
        query_frame = ttk.LabelFrame(left_frame, text="Natural Language Query", padding=5)
        query_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(query_frame, text="Enter your analysis request in plain English:").pack(anchor=tk.W)
        
        self.query_entry = scrolledtext.ScrolledText(query_frame, height=4, wrap=tk.WORD)
        self.query_entry.pack(fill=tk.BOTH, expand=True, pady=5)
        
        query_buttons = ttk.Frame(query_frame)
        query_buttons.pack(fill=tk.X)
        
        ttk.Button(query_buttons, text="🔍 Analyze Query", 
                  command=self.process_natural_language_query).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(query_buttons, text="🗑️ Clear", 
                  command=lambda: self.query_entry.delete(1.0, tk.END)).pack(side=tk.LEFT)
        
        # Right panel - Results
        right_frame = ttk.LabelFrame(main_paned, text="Analysis Results", padding=10)
        main_paned.add(right_frame, weight=2)
        
        # Results notebook for different views
        self.results_notebook = ttk.Notebook(right_frame)
        self.results_notebook.pack(fill=tk.BOTH, expand=True)
        
        # Results tab
        results_frame = ttk.Frame(self.results_notebook)
        self.results_notebook.add(results_frame, text="Results")
        
        self.results_text = scrolledtext.ScrolledText(results_frame, wrap=tk.WORD, 
                                                     bg='#ffffff', font=('Consolas', 10))
        self.results_text.pack(fill=tk.BOTH, expand=True)
        
        # Code tab
        code_frame = ttk.Frame(self.results_notebook)
        self.results_notebook.add(code_frame, text="Generated Code")
        
        self.code_text = scrolledtext.ScrolledText(code_frame, wrap=tk.WORD, 
                                                  bg='#f8f8f8', font=('Consolas', 9))
        self.code_text.pack(fill=tk.BOTH, expand=True)
    
    def create_status_bar(self):
        """Create the status bar"""
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        
        status_bar = ttk.Label(self.root, textvariable=self.status_var, 
                              relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def open_file(self):
        """Open a data file"""
        file_types = [
            ("All Supported", "*.csv;*.xlsx;*.xls;*.json"),
            ("CSV files", "*.csv"),
            ("Excel files", "*.xlsx;*.xls"), 
            ("JSON files", "*.json"),
            ("All files", "*.*")
        ]
        
        file_path = filedialog.askopenfilename(
            title="Select Data File",
            filetypes=file_types
        )
        
        if file_path:
            self.load_data_file(file_path)
    
    def load_data_file(self, file_path):
        """Load data from file"""
        self.status_var.set("Loading data file...")
        
        def load_in_thread():
            try:
                # Load data using data processor
                import asyncio
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                
                self.current_data = loop.run_until_complete(
                    self.data_processor.load_data(file_path)
                )
                self.current_file_path = file_path
                
                # Get data info
                data_info = loop.run_until_complete(
                    self.data_processor.get_data_info(self.current_data)
                )
                
                loop.close()
                
                # Update UI in main thread
                self.root.after(0, self.update_data_info, data_info)
                
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", f"Failed to load file: {str(e)}"))
                self.root.after(0, lambda: self.status_var.set("Ready"))
        
        threading.Thread(target=load_in_thread, daemon=True).start()
    
    def update_data_info(self, data_info):
        """Update the data info display"""
        self.data_info_text.config(state=tk.NORMAL)
        self.data_info_text.delete(1.0, tk.END)
        
        info_text = f"""File: {Path(self.current_file_path).name}
Shape: {data_info['shape'][0]} rows × {data_info['shape'][1]} columns
Memory Usage: {sum(data_info['memory_usage'].values()):,} bytes
Duplicate Rows: {data_info['duplicate_rows']}

Columns: {', '.join(data_info['columns'])}

Missing Values:
"""
        
        for col, missing in data_info['missing_values'].items():
            if missing > 0:
                info_text += f"  {col}: {missing}\n"
        
        self.data_info_text.insert(1.0, info_text)
        self.data_info_text.config(state=tk.DISABLED)
        self.status_var.set(f"Loaded: {Path(self.current_file_path).name}")
    
    def run_analysis(self, analysis_type):
        """Run a specific type of analysis"""
        if self.current_data is None:
            messagebox.showwarning("No Data", "Please load a data file first.")
            return
        
        self.status_var.set(f"Running {analysis_type} analysis...")
        
        def analyze_in_thread():
            try:
                import asyncio
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                
                results = loop.run_until_complete(
                    self.analysis_engine.analyze(self.current_data, analysis_type)
                )
                
                loop.close()
                
                # Update UI in main thread
                self.root.after(0, self.display_results, results)
                
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Analysis Error", f"Analysis failed: {str(e)}"))
                self.root.after(0, lambda: self.status_var.set("Ready"))
        
        threading.Thread(target=analyze_in_thread, daemon=True).start()
    
    def process_natural_language_query(self):
        """Process natural language query"""
        query = self.query_entry.get(1.0, tk.END).strip()
        
        if not query:
            messagebox.showwarning("No Query", "Please enter a query first.")
            return
        
        if self.current_data is None:
            messagebox.showwarning("No Data", "Please load a data file first.")
            return
        
        self.status_var.set("Processing natural language query...")
        
        def process_in_thread():
            try:
                import asyncio
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                
                # Parse the query
                context = {'available_columns': list(self.current_data.columns)}
                parsed_query = loop.run_until_complete(
                    self.nlp_processor.parse_query(query, context)
                )
                
                # Execute the analysis
                results = loop.run_until_complete(
                    self.analysis_engine.execute_query(parsed_query, self.current_data, context)
                )
                
                loop.close()
                
                # Update UI in main thread
                self.root.after(0, self.display_results, results, parsed_query)
                
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Query Error", f"Query processing failed: {str(e)}"))
                self.root.after(0, lambda: self.status_var.set("Ready"))
        
        threading.Thread(target=process_in_thread, daemon=True).start()
    
    def display_results(self, results, parsed_query=None):
        """Display analysis results"""
        # Update results tab
        self.results_text.delete(1.0, tk.END)
        
        if parsed_query:
            result_text = f"Query: {parsed_query['original_query']}\n"
            result_text += f"Interpreted as: {parsed_query['analysis_type']} analysis\n"
            result_text += f"Confidence: {parsed_query['confidence']:.2%}\n\n"
        else:
            result_text = f"Analysis Type: {results.get('analysis_type', 'Unknown')}\n\n"
        
        result_text += "RESULTS:\n"
        result_text += "=" * 50 + "\n"
        result_text += json.dumps(results, indent=2, default=str)
        
        self.results_text.insert(1.0, result_text)
        
        # Generate sample code (placeholder)
        self.code_text.delete(1.0, tk.END)
        code_text = f"""# Python code for {results.get('analysis_type', 'analysis')}
import pandas as pd
import numpy as np

# Load data
df = pd.read_csv('{self.current_file_path}')

# Perform analysis
# (Generated code would go here based on the analysis type)
"""
        self.code_text.insert(1.0, code_text)
        
        # Switch to results tab
        self.results_notebook.select(0)
        self.status_var.set("Analysis completed")
    
    def show_about(self):
        """Show about dialog"""
        about_text = """AI Data Analyst - Desktop Application

Version: 1.0.0
A comprehensive AI-powered data analysis platform.

Features:
• Multi-format data loading (CSV, Excel, JSON)
• Natural language query processing
• Advanced statistical analysis
• Machine learning capabilities
• Automated report generation

Built with Python, Tkinter, pandas, scikit-learn, and more.
"""
        messagebox.showinfo("About", about_text)
    
    def run(self):
        """Run the application"""
        # Bind keyboard shortcuts
        self.root.bind('<Control-o>', lambda e: self.open_file())
        self.root.bind('<Control-q>', lambda e: self.root.quit())
        
        # Start the main loop
        self.root.mainloop()


def main():
    """Main entry point"""
    app = AIDataAnalystApp()
    app.run()


if __name__ == "__main__":
    main()
