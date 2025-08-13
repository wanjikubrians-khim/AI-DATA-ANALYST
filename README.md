# AI-Powered Data Analyst & Statistician System

A comprehensive AI-powered data analysis platform that operates both offline (desktop) and online (web application) to perform advanced data analysis, statistical modeling, and automated reporting through natural language commands.

## 🎯 Core Features

### Multi-Format Data Input
- **Supported Formats**: Excel (.xlsx, .xls, .csv), Python scripts (.py), Markdown (.md), PDF, JSON, SQL files, plain text
- **Auto-Detection**: Automatic file type detection and content loading
- **Drag-and-Drop Interface**: Simple file upload mechanism

### Universal Language Support
- **Languages**: Python (Pandas, NumPy, Scikit-learn, Matplotlib, Seaborn, Plotly), R, SQL, Julia, MATLAB
- **Natural Language Processing**: Convert plain English queries to executable code
- **Multi-Language Translation**: Automatic syntax translation between languages

### Automated Analysis Workflow
- **Data Preprocessing**: Automatic cleaning, missing value handling, duplicate removal, outlier detection
- **Statistical Analysis**: Descriptive statistics, hypothesis testing, regression, correlation, clustering, classification, forecasting
- **Visualization**: Advanced plots and interactive dashboards
- **Reporting**: Natural language insights with supporting code

### Project Mode
- **End-to-End Workflow**: Complete project execution from data loading to final report
- **Professional Reports**: PDF, Word, and Markdown reports with graphs and appendices
- **Code Documentation**: Full transparency of analysis methods

### Deployment Options
- **Desktop Application**: Offline standalone software
- **Web Application**: Cloud-based interface with account management
- **Downloadable Package**: Portable application distribution

## 🏗️ Architecture

```
AI-Data-Analyst/
├── backend/          # Core analysis engine and API
├── frontend/         # Web interface components
├── desktop/          # Desktop application
├── shared/           # Common utilities and configurations
├── plugins/          # Extensible analysis modules
├── data/            # Sample datasets and storage
├── docs/            # Documentation and guides
├── tests/           # Unit and integration tests
├── scripts/         # Utility and deployment scripts
└── reports/         # Generated analysis reports
```

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Node.js 16+ (for web interface)
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd AI-Data-Analyst
   ```

2. **Set up Python environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Install frontend dependencies**
   ```bash
   cd frontend
   npm install
   cd ..
   ```

4. **Run the application**
   ```bash
   # For web version
   python backend/api/main.py
   
   # For desktop version
   python desktop/main/app.py
   ```

## 📖 Usage Examples

### Natural Language Commands
```
"Analyze the correlation between income and education level"
"Create a machine learning model to predict customer churn"
"Generate a statistical summary of sales data by region"
"Plot the distribution of ages in the dataset"
```

### Supported File Operations
- Load Excel files with automatic sheet detection
- Execute Python scripts within the analysis environment
- Import SQL queries and execute against loaded datasets
- Parse PDF reports for data extraction

## 🔧 Development

### Backend Development
```bash
cd backend
python -m pytest tests/
```

### Frontend Development
```bash
cd frontend
npm run dev
```

### Desktop Application
```bash
cd desktop
python main/app.py
```

## 🧩 Extensibility

The system supports plugins for specialized analysis domains:
- **Biostatistics**: Medical and clinical data analysis
- **Econometrics**: Economic modeling and forecasting
- **Machine Learning**: Advanced ML algorithms and workflows
- **Social Sciences**: Survey analysis and behavioral statistics

## 📊 Supported Analysis Types

- Descriptive Statistics
- Inferential Statistics
- Regression Analysis (Linear, Logistic, Polynomial)
- Time Series Analysis
- Clustering (K-means, Hierarchical, DBSCAN)
- Classification (Random Forest, SVM, Neural Networks)
- Dimensionality Reduction (PCA, t-SNE, UMAP)
- A/B Testing and Experimental Design
- Survival Analysis
- Bayesian Statistics

## 🎨 Visualization Capabilities

- Statistical plots (histograms, box plots, scatter plots)
- Interactive dashboards
- Geographic mapping
- Time series visualization
- Correlation matrices and heatmaps
- 3D plotting and surface plots
- Custom themed reports

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🔮 Roadmap

- [ ] Natural Language Query Processing
- [ ] Multi-language Code Generation
- [ ] Real-time Collaborative Analysis
- [ ] Cloud Storage Integration
- [ ] Advanced ML AutoML Capabilities
- [ ] Mobile Application Support
- [ ] Enterprise Authentication & Security
- [ ] API Marketplace for Custom Plugins

## 📞 Support

For support, email support@aidataanalyst.com or join our community discussions.

---

**Built with ❤️ for data scientists, analysts, and researchers worldwide.**
