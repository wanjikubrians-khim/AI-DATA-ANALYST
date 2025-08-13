"""
AI Data Analyst - Desktop Application
Modern, User-Friendly Interface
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
    """Modern, user-friendly AI Data Analyst desktop application"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🚀 AI Data Analyst - Smart Analytics Made Simple")
        self.root.geometry("1400x900")
        self.root.configure(bg='#2c3e50')
        
        # Set modern theme
        self.setup_theme()
        
        # Initialize backend components
        self.data_processor = DataProcessor()
        self.analysis_engine = AnalysisEngine()
        self.nlp_processor = NLPProcessor()
        self.settings = Settings()
        
        # Data storage
        self.current_data = None
        self.current_file_path = None
        
        # UI state
        self.analysis_in_progress = False
        
        self.setup_ui()
    
    def setup_theme(self):
        """Setup modern theme and colors"""
        self.colors = {
            'primary': '#3498db',
            'secondary': '#2c3e50', 
            'success': '#27ae60',
            'warning': '#f39c12',
            'danger': '#e74c3c',
            'light': '#ecf0f1',
            'dark': '#34495e',
            'white': '#ffffff'
        }
        
        # Configure ttk styles
        style = ttk.Style()
        style.configure('Card.TFrame', background=self.colors['white'], relief='raised')
        style.configure('Primary.TButton', font=('Segoe UI', 11, 'bold'))
        style.configure('Large.TButton', font=('Segoe UI', 14, 'bold'))
    
    def setup_ui(self):
        """Set up the modern user interface"""
        self.create_welcome_screen()
    
    def create_welcome_screen(self):
        """Create a beautiful welcome screen to guide users"""
        # Clear any existing widgets
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Main container with gradient-like background
        main_container = tk.Frame(self.root, bg='#2c3e50')
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Header section
        header_frame = tk.Frame(main_container, bg='#3498db', height=100)
        header_frame.pack(fill=tk.X, pady=0)
        header_frame.pack_propagate(False)
        
        # Welcome title
        title_label = tk.Label(header_frame, 
                              text="🚀 Welcome to AI Data Analyst", 
                              font=('Segoe UI', 28, 'bold'),
                              fg='white', bg='#3498db')
        title_label.pack(pady=20)
        
        subtitle_label = tk.Label(header_frame, 
                                 text="Turn your data into insights with natural language", 
                                 font=('Segoe UI', 14),
                                 fg='white', bg='#3498db')
        subtitle_label.pack()
        
        # Main content area
        content_frame = tk.Frame(main_container, bg='#ecf0f1')
        content_frame.pack(fill=tk.BOTH, expand=True, padx=40, pady=40)
        
        # Step-by-step guide
        steps_frame = tk.Frame(content_frame, bg='#ecf0f1')
        steps_frame.pack(fill=tk.BOTH, expand=True)
        
        # Step 1: Load Data
        self.create_step_card(steps_frame, "1", "📁 Load Your Data", 
                             "Upload CSV, Excel, or JSON files", 
                             "Click here to select your data file",
                             self.open_file_with_guide, '#27ae60')
        
        # Step 2: Ask Questions (disabled until data is loaded)
        self.step2_card = self.create_step_card(steps_frame, "2", "🗣️ Ask Questions", 
                                                "Use natural language to analyze", 
                                                "Load data first to enable this step",
                                                None, '#bdc3c7', disabled=True)
        
        # Step 3: View Results (disabled until analysis is done)
        self.step3_card = self.create_step_card(steps_frame, "3", "📊 View Results", 
                                                "Get insights and visualizations", 
                                                "Complete previous steps first",
                                                None, '#bdc3c7', disabled=True)
        
        # Quick examples section
        examples_frame = tk.Frame(content_frame, bg='#ecf0f1')
        examples_frame.pack(fill=tk.X, pady=(20, 0))
        
        examples_title = tk.Label(examples_frame, 
                                 text="💡 Try these example questions:", 
                                 font=('Segoe UI', 16, 'bold'),
                                 fg='#2c3e50', bg='#ecf0f1')
        examples_title.pack(anchor=tk.W, pady=(0, 10))
        
        examples = [
            "Show me descriptive statistics for all columns",
            "What's the correlation between sales and customer age?",
            "Create a regression model to predict sales",
            "Analyze the distribution of data by region"
        ]
        
        for example in examples:
            example_label = tk.Label(examples_frame, 
                                   text=f"• {example}", 
                                   font=('Segoe UI', 11),
                                   fg='#34495e', bg='#ecf0f1',
                                   anchor=tk.W)
            example_label.pack(anchor=tk.W, pady=2, padx=20)
        
        # Load sample data button
        sample_data_frame = tk.Frame(content_frame, bg='#ecf0f1')
        sample_data_frame.pack(fill=tk.X, pady=(20, 0))
        
        sample_title = tk.Label(sample_data_frame, 
                               text="🎯 Want to try immediately?", 
                               font=('Segoe UI', 16, 'bold'),
                               fg='#2c3e50', bg='#ecf0f1')
        sample_title.pack(anchor=tk.W, pady=(0, 10))
        
        sample_button = tk.Button(sample_data_frame,
                                 text="📊 Load Sample Sales Data",
                                 font=('Segoe UI', 12, 'bold'),
                                 bg='#f39c12', fg='white',
                                 relief=tk.FLAT,
                                 padx=20, pady=10,
                                 command=self.load_sample_data)
        sample_button.pack(anchor=tk.W, padx=20)
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready - Load your data to get started!")
        
        status_bar = tk.Label(main_container, 
                             textvariable=self.status_var,
                             bg='#34495e', fg='white',
                             font=('Segoe UI', 10),
                             relief=tk.FLAT, anchor=tk.W,
                             padx=10, pady=5)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def create_step_card(self, parent, step_num, title, subtitle, description, command, color, disabled=False):
        """Create a beautiful step card"""
        # Card frame
        card_frame = tk.Frame(parent, bg='white', relief=tk.RAISED, bd=2)
        card_frame.pack(fill=tk.X, pady=10, padx=20)
        
        # Inner frame for padding
        inner_frame = tk.Frame(card_frame, bg='white')
        inner_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)
        
        # Step number circle
        step_circle = tk.Label(inner_frame, 
                              text=step_num, 
                              font=('Segoe UI', 20, 'bold'),
                              fg='white', bg=color,
                              width=3, height=1)
        step_circle.pack(side=tk.LEFT, padx=(0, 15))
        
        # Text content
        text_frame = tk.Frame(inner_frame, bg='white')
        text_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        title_label = tk.Label(text_frame, 
                              text=title, 
                              font=('Segoe UI', 16, 'bold'),
                              fg='#2c3e50', bg='white')
        title_label.pack(anchor=tk.W)
        
        subtitle_label = tk.Label(text_frame, 
                                 text=subtitle, 
                                 font=('Segoe UI', 12),
                                 fg='#7f8c8d', bg='white')
        subtitle_label.pack(anchor=tk.W, pady=(2, 8))
        
        # Action button
        if not disabled and command:
            action_button = tk.Button(text_frame,
                                     text=description,
                                     font=('Segoe UI', 11, 'bold'),
                                     bg=color, fg='white',
                                     relief=tk.FLAT,
                                     padx=15, pady=8,
                                     command=command)
            action_button.pack(anchor=tk.W)
        else:
            disabled_label = tk.Label(text_frame,
                                     text=description,
                                     font=('Segoe UI', 11),
                                     fg='#95a5a6', bg='white')
            disabled_label.pack(anchor=tk.W)
        
        return card_frame
    
    def open_file_with_guide(self):
        """Open file with user guidance"""
        file_types = [
            ("All Supported", "*.csv;*.xlsx;*.xls;*.json"),
            ("CSV files", "*.csv"),
            ("Excel files", "*.xlsx;*.xls"), 
            ("JSON files", "*.json"),
            ("All files", "*.*")
        ]
        
        file_path = filedialog.askopenfilename(
            title="Select Your Data File - CSV, Excel, or JSON",
            filetypes=file_types,
            initialdir=str(Path.home())
        )
        
        if file_path:
            self.load_data_file(file_path)
    
    def load_sample_data(self):
        """Load the sample data file"""
        sample_file = project_root / "data" / "samples" / "sample_sales_data.csv"
        if sample_file.exists():
            self.load_data_file(str(sample_file))
        else:
            messagebox.showwarning("Sample Data Not Found", 
                                   "The sample data file was not found. Please load your own data file.")
    
    def load_data_file(self, file_path):
        """Load data from file with progress indication"""
        self.status_var.set("Loading data file... Please wait.")
        
        # Show loading animation (simple text update)
        loading_dots = [".", "..", "..."]
        dot_index = [0]
        
        def update_loading():
            if self.analysis_in_progress:
                self.status_var.set(f"Loading data{loading_dots[dot_index[0] % 3]}")
                dot_index[0] += 1
                self.root.after(500, update_loading)
        
        self.analysis_in_progress = True
        update_loading()
        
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
                self.root.after(0, self.show_analysis_interface, data_info)
                
            except Exception as e:
                self.analysis_in_progress = False
                self.root.after(0, lambda: messagebox.showerror("Error Loading Data", 
                    f"Could not load the file. Please check if it's a valid data file.\n\nError: {str(e)}"))
                self.root.after(0, lambda: self.status_var.set("Ready - Please try another file"))
        
        threading.Thread(target=load_in_thread, daemon=True).start()
    
    def show_analysis_interface(self, data_info):
        """Show the main analysis interface after data is loaded"""
        self.analysis_in_progress = False
        
        # Clear welcome screen
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Create the analysis interface
        self.create_analysis_interface(data_info)
    
    def create_analysis_interface(self, data_info):
        """Create the user-friendly analysis interface"""
        # Main container
        main_container = tk.Frame(self.root, bg='#ecf0f1')
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Header with data info
        self.create_data_header(main_container, data_info)
        
        # Main content area with chat-like interface
        content_frame = tk.Frame(main_container, bg='#ecf0f1')
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Left side - Quick Actions
        left_panel = tk.Frame(content_frame, bg='white', relief=tk.RAISED, bd=1)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10), pady=0)
        left_panel.config(width=300)
        left_panel.pack_propagate(False)
        
        self.create_quick_actions(left_panel)
        
        # Right side - Chat Interface
        right_panel = tk.Frame(content_frame, bg='white', relief=tk.RAISED, bd=1)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0), pady=0)
        
        self.create_chat_interface(right_panel)
        
        # Status bar
        status_frame = tk.Frame(main_container, bg='#34495e', height=30)
        status_frame.pack(side=tk.BOTTOM, fill=tk.X)
        status_frame.pack_propagate(False)
        
        self.status_var = tk.StringVar()
        self.status_var.set(f"✅ Data loaded successfully: {Path(self.current_file_path).name}")
        
        status_label = tk.Label(status_frame, textvariable=self.status_var,
                               bg='#34495e', fg='white', font=('Segoe UI', 10),
                               anchor=tk.W, padx=10)
        status_label.pack(fill=tk.BOTH, expand=True)
    
    def create_data_header(self, parent, data_info):
        """Create a beautiful header showing data information"""
        header_frame = tk.Frame(parent, bg='#3498db', height=80)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        # Data info in a nice layout
        info_frame = tk.Frame(header_frame, bg='#3498db')
        info_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)
        
        # File name
        file_name = tk.Label(info_frame, 
                            text=f"📊 {Path(self.current_file_path).name}",
                            font=('Segoe UI', 18, 'bold'),
                            fg='white', bg='#3498db')
        file_name.pack(side=tk.LEFT)
        
        # Quick stats
        stats_frame = tk.Frame(info_frame, bg='#3498db')
        stats_frame.pack(side=tk.RIGHT)
        
        # Rows
        rows_label = tk.Label(stats_frame, 
                             text=f"{data_info['shape'][0]:,} rows",
                             font=('Segoe UI', 12, 'bold'),
                             fg='white', bg='#2980b9',
                             padx=10, pady=5)
        rows_label.pack(side=tk.LEFT, padx=5)
        
        # Columns  
        cols_label = tk.Label(stats_frame, 
                             text=f"{data_info['shape'][1]} columns",
                             font=('Segoe UI', 12, 'bold'),
                             fg='white', bg='#2980b9',
                             padx=10, pady=5)
        cols_label.pack(side=tk.LEFT, padx=5)
        
        # Load new file button
        new_file_btn = tk.Button(stats_frame,
                                text="📁 Load New File",
                                font=('Segoe UI', 10, 'bold'),
                                bg='#e74c3c', fg='white',
                                relief=tk.FLAT, padx=10, pady=5,
                                command=self.create_welcome_screen)
        new_file_btn.pack(side=tk.LEFT, padx=10)
    
    def create_quick_actions(self, parent):
        """Create quick action buttons"""
        # Title
        title_frame = tk.Frame(parent, bg='#2c3e50', height=50)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(title_frame, 
                              text="⚡ Quick Actions",
                              font=('Segoe UI', 14, 'bold'),
                              fg='white', bg='#2c3e50')
        title_label.pack(pady=15)
        
        # Actions container
        actions_frame = tk.Frame(parent, bg='white')
        actions_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Quick analysis buttons
        actions = [
            ("📊 Basic Statistics", "Get overview of your data", 'descriptive', '#27ae60'),
            ("🔗 Find Relationships", "Discover correlations", 'correlation', '#3498db'),
            ("📈 Predict Values", "Build regression models", 'regression', '#e74c3c'),
            ("🎯 Classify Data", "Create classification models", 'classification', '#f39c12'),
            ("👥 Group Similar Items", "Perform clustering analysis", 'clustering', '#9b59b6')
        ]
        
        for title, desc, analysis_type, color in actions:
            self.create_action_button(actions_frame, title, desc, analysis_type, color)
        
        # Data preview
        preview_frame = tk.LabelFrame(actions_frame, text="📋 Data Preview", 
                                     font=('Segoe UI', 12, 'bold'),
                                     bg='white', fg='#2c3e50')
        preview_frame.pack(fill=tk.X, pady=(20, 0))
        
        # Show first few rows
        if self.current_data is not None:
            preview_text = tk.Text(preview_frame, height=6, font=('Consolas', 9),
                                  bg='#f8f9fa', wrap=tk.NONE)
            preview_text.pack(fill=tk.X, padx=5, pady=5)
            
            # Insert sample data
            sample_data = self.current_data.head().to_string()
            preview_text.insert(1.0, sample_data)
            preview_text.config(state=tk.DISABLED)
    
    def create_action_button(self, parent, title, description, analysis_type, color):
        """Create a beautiful action button"""
        button_frame = tk.Frame(parent, bg='white', relief=tk.RAISED, bd=1)
        button_frame.pack(fill=tk.X, pady=5)
        
        def on_click():
            self.run_quick_analysis(analysis_type, title)
        
        # Make the whole frame clickable
        def on_enter(e):
            button_frame.config(bg='#f8f9fa')
            
        def on_leave(e):
            button_frame.config(bg='white')
            
        button_frame.bind("<Button-1>", lambda e: on_click())
        button_frame.bind("<Enter>", on_enter)
        button_frame.bind("<Leave>", on_leave)
        
        # Inner content
        inner_frame = tk.Frame(button_frame, bg='white')
        inner_frame.pack(fill=tk.X, padx=10, pady=10)
        
        title_label = tk.Label(inner_frame, text=title, 
                              font=('Segoe UI', 12, 'bold'),
                              fg=color, bg='white')
        title_label.pack(anchor=tk.W)
        
        desc_label = tk.Label(inner_frame, text=description,
                             font=('Segoe UI', 10),
                             fg='#7f8c8d', bg='white')
        desc_label.pack(anchor=tk.W, pady=(2, 0))
        
        # Bind clicks to all child widgets too
        for child in [inner_frame, title_label, desc_label]:
            child.bind("<Button-1>", lambda e: on_click())
            child.bind("<Enter>", on_enter)
            child.bind("<Leave>", on_leave)
    
    def create_chat_interface(self, parent):
        """Create a chat-like interface for queries"""
        # Title
        title_frame = tk.Frame(parent, bg='#2c3e50', height=50)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(title_frame, 
                              text="💬 Ask Questions About Your Data",
                              font=('Segoe UI', 14, 'bold'),
                              fg='white', bg='#2c3e50')
        title_label.pack(pady=15)
        
        # Chat area
        chat_frame = tk.Frame(parent, bg='white')
        chat_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Messages area (scrollable)
        self.messages_frame = tk.Frame(chat_frame, bg='#f8f9fa')
        self.messages_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Canvas and scrollbar for scrollable messages
        canvas = tk.Canvas(self.messages_frame, bg='#f8f9fa', highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.messages_frame, orient="vertical", command=canvas.yview)
        self.scrollable_frame = tk.Frame(canvas, bg='#f8f9fa')
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.canvas = canvas
        
        # Welcome message
        self.add_assistant_message("👋 Hello! I'm your AI Data Analyst assistant. Ask me anything about your data in plain English!\n\n" + 
                                  "Try questions like:\n" +
                                  "• What are the basic statistics?\n" +
                                  "• Show correlations between variables\n" + 
                                  "• Predict sales based on other factors")
        
        # Input area
        input_frame = tk.Frame(chat_frame, bg='white')
        input_frame.pack(fill=tk.X, pady=(10, 0))
        
        # Query input
        self.query_var = tk.StringVar()
        query_entry = tk.Entry(input_frame, textvariable=self.query_var,
                              font=('Segoe UI', 12), relief=tk.FLAT,
                              bg='#f8f9fa', fg='#2c3e50',
                              insertbackground='#3498db')
        query_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10), ipady=8)
        
        # Send button
        send_btn = tk.Button(input_frame, text="📤 Ask",
                            font=('Segoe UI', 11, 'bold'),
                            bg='#3498db', fg='white',
                            relief=tk.FLAT, padx=20,
                            command=self.process_chat_query)
        send_btn.pack(side=tk.RIGHT, ipady=5)
        
        # Bind Enter key
        query_entry.bind('<Return>', lambda e: self.process_chat_query())
        query_entry.focus_set()
        
        self.query_entry = query_entry
    
    def add_assistant_message(self, message):
        """Add an assistant message to the chat"""
        msg_frame = tk.Frame(self.scrollable_frame, bg='#f8f9fa')
        msg_frame.pack(fill=tk.X, padx=10, pady=5, anchor=tk.W)
        
        # Assistant bubble
        bubble_frame = tk.Frame(msg_frame, bg='#3498db', relief=tk.FLAT)
        bubble_frame.pack(anchor=tk.W, padx=(0, 50))
        
        msg_label = tk.Label(bubble_frame, text=message,
                            font=('Segoe UI', 11), fg='white', bg='#3498db',
                            wraplength=400, justify=tk.LEFT,
                            padx=15, pady=10)
        msg_label.pack()
        
        self.canvas.update_idletasks()
        self.canvas.yview_moveto(1.0)
    
    def add_user_message(self, message):
        """Add a user message to the chat"""
        msg_frame = tk.Frame(self.scrollable_frame, bg='#f8f9fa')
        msg_frame.pack(fill=tk.X, padx=10, pady=5, anchor=tk.E)
        
        # User bubble
        bubble_frame = tk.Frame(msg_frame, bg='#27ae60', relief=tk.FLAT)
        bubble_frame.pack(anchor=tk.E, padx=(50, 0))
        
        msg_label = tk.Label(bubble_frame, text=message,
                            font=('Segoe UI', 11), fg='white', bg='#27ae60',
                            wraplength=400, justify=tk.LEFT,
                            padx=15, pady=10)
        msg_label.pack()
        
        self.canvas.update_idletasks()
        self.canvas.yview_moveto(1.0)
    
    def run_quick_analysis(self, analysis_type, title):
        """Run quick analysis and show in chat"""
        self.add_user_message(f"Run {title.lower()}")
        self.add_assistant_message(f"🔄 Running {title.lower()}... Please wait.")
        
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
                self.root.after(0, self.show_chat_results, results, title)
                
            except Exception as e:
                self.root.after(0, lambda: self.add_assistant_message(f"❌ Sorry, analysis failed: {str(e)}"))
                self.root.after(0, lambda: self.status_var.set("Ready"))
        
        threading.Thread(target=analyze_in_thread, daemon=True).start()
    
    def process_chat_query(self):
        """Process natural language query in chat interface"""
        query = self.query_var.get().strip()
        if not query:
            return
        
        # Add user message
        self.add_user_message(query)
        self.query_var.set("")  # Clear input
        
        # Add processing message
        self.add_assistant_message("🤔 Let me analyze that for you...")
        self.status_var.set("Processing your question...")
        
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
                self.root.after(0, self.show_chat_results, results, query, parsed_query)
                
            except Exception as e:
                self.root.after(0, lambda: self.add_assistant_message(f"❌ Sorry, I couldn't process that: {str(e)}"))
                self.root.after(0, lambda: self.status_var.set("Ready"))
        
        threading.Thread(target=process_in_thread, daemon=True).start()
    
    def show_chat_results(self, results, title, parsed_query=None):
        """Show analysis results in chat format"""
        try:
            analysis_type = results.get('analysis_type', 'analysis')
            
            if analysis_type == 'descriptive':
                self.format_descriptive_results(results)
            elif analysis_type == 'correlation':
                self.format_correlation_results(results)
            elif analysis_type == 'regression':
                self.format_regression_results(results)
            else:
                # Generic results formatting
                summary = f"✅ {analysis_type.title()} Analysis Complete!\n\n"
                if 'summary' in results:
                    summary += f"📊 Data Shape: {results['summary']['shape'][0]} rows × {results['summary']['shape'][1]} columns\n"
                
                self.add_assistant_message(summary)
            
            self.status_var.set("Analysis completed")
            
        except Exception as e:
            self.add_assistant_message(f"❌ Error displaying results: {str(e)}")
            self.status_var.set("Ready")
    
    def format_descriptive_results(self, results):
        """Format descriptive statistics results for chat"""
        summary = results.get('summary', {})
        stats = results.get('statistics', {})
        
        message = "📊 **Descriptive Statistics Summary**\n\n"
        message += f"📋 Dataset: {summary.get('shape', ['?', '?'])[0]} rows × {summary.get('shape', ['?', '?'])[1]} columns\n\n"
        
        # Numerical stats
        if 'numerical' in stats:
            message += "🔢 **Numerical Columns:**\n"
            num_cols = list(stats['numerical'].keys())
            for col in num_cols[:3]:  # Show first 3 columns
                col_stats = stats['numerical'][col]
                message += f"• {col}: Mean={col_stats.get('mean', 0):.2f}, Std={col_stats.get('std', 0):.2f}\n"
            if len(num_cols) > 3:
                message += f"   ... and {len(num_cols) - 3} more columns\n"
        
        # Categorical stats  
        if 'categorical' in stats:
            message += "\n📝 **Categorical Columns:**\n"
            cat_cols = list(stats['categorical'].keys())
            for col in cat_cols[:2]:  # Show first 2 columns
                col_stats = stats['categorical'][col]
                message += f"• {col}: {col_stats.get('unique_values', 0)} unique values\n"
        
        self.add_assistant_message(message)
    
    def format_correlation_results(self, results):
        """Format correlation results for chat"""
        correlations = results.get('significant_correlations', [])
        
        message = "🔗 **Correlation Analysis Results**\n\n"
        
        if correlations:
            message += f"Found {len(correlations)} significant correlations:\n\n"
            for corr in correlations[:5]:  # Show top 5
                strength = corr['strength']
                value = corr['correlation']
                message += f"• {corr['variable1']} ↔ {corr['variable2']}\n"
                message += f"  Correlation: {value:.3f} ({strength})\n\n"
            
            if len(correlations) > 5:
                message += f"... and {len(correlations) - 5} more correlations"
        else:
            message += "No significant correlations found with current threshold."
        
        self.add_assistant_message(message)
    
    def format_regression_results(self, results):
        """Format regression results for chat"""
        message = "📈 **Regression Analysis Results**\n\n"
        
        model_type = results.get('model_type', 'Unknown')
        target = results.get('target_variable', 'target')
        
        message += f"🎯 Model: {model_type.replace('_', ' ').title()}\n"
        message += f"📊 Target: {target}\n\n"
        
        # Performance metrics
        if 'metrics' in results and 'test' in results['metrics']:
            test_metrics = results['metrics']['test']
            r2 = test_metrics.get('r2_score', 0)
            rmse = test_metrics.get('rmse', 0)
            
            message += f"📊 **Model Performance:**\n"
            message += f"• R² Score: {r2:.3f} ({r2*100:.1f}% variance explained)\n"
            message += f"• RMSE: {rmse:.3f}\n\n"
            
            # Performance interpretation
            if r2 > 0.8:
                message += "🎉 Excellent model performance!"
            elif r2 > 0.6:
                message += "✅ Good model performance!"
            elif r2 > 0.3:
                message += "⚠️ Moderate model performance."
            else:
                message += "❌ Poor model performance. Consider different features."
        
        self.add_assistant_message(message)
    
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
