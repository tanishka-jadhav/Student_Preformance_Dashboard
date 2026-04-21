# Student Performance Report Card

A comprehensive Flask-based web dashboard that analyzes the Kaggle "Students Performance in Exams" dataset and presents insights through an interactive report card interface.

## 📋 Table of Contents
- [Features](#features)
- [Project Structure](#project-structure)
- [Concepts and Technologies Used](#concepts-and-technologies-used)
- [Project Workflow](#project-workflow)
- [Prerequisites](#prerequisites)
- [Installation and Setup](#installation-and-setup)
- [Running the Application](#running-the-application)
- [Usage](#usage)
- [API Endpoints](#api-endpoints)
- [Data Analysis Details](#data-analysis-details)
- [Uploading to GitHub](#uploading-to-github)
- [Contributing](#contributing)
- [License](#license)

## ✨ Features

- **📊 Statistical Summary**: Comprehensive statistics for math, reading, and writing scores including mean, median, standard deviation, min/max values
- **🎯 Factor Analysis**: Ranking and analysis of key factors affecting performance (lunch type, test preparation, parental education, gender)
- **📈 Data Visualizations**: Interactive pair plots and box plots showing score distributions and relationships
- **🧪 Hypothesis Testing**: Statistical tests to verify if test preparation improves scores across subjects
- **🔍 Interactive Insights**: Dynamic subject-specific views with factor breakdowns
- **📄 PDF Report Generation**: Downloadable PDF reports with formatted tables and insights
- **🔐 User Authentication**: Simple login system to protect the dashboard
- **📱 Responsive Design**: Clean HTML/CSS interface with JavaScript interactions

## 🏗️ Project Structure

```
Student Performance/
├── app.py                    # Main Flask application with routes and PDF generation
├── analysis.py               # Data processing, statistical analysis, and visualization logic
├── requirements.txt          # Python dependencies
├── data/
│   └── StudentsPerformance.csv  # Kaggle dataset (not included in repo)
├── templates/
│   ├── index.html           # Main dashboard template
│   └── login.html           # Login page template
├── static/
│   ├── css/
│   │   └── styles.css       # Dashboard styling
│   └── js/
│       └── report.js        # Client-side interactivity
└── README.md                # This file
```

## 🧠 Concepts and Technologies Used

### Backend Technologies
- **Flask**: Web framework for routing, templating, and session management
- **Pandas**: Data manipulation and analysis library for CSV processing
- **NumPy**: Numerical computing (used through pandas/scipy)
- **Matplotlib**: Plotting library for creating visualizations
- **Seaborn**: Statistical data visualization built on matplotlib
- **SciPy**: Scientific computing library for statistical tests (t-tests, effect sizes)
- **ReportLab**: PDF generation library for creating downloadable reports
- **Pillow**: Image processing library for PDF image handling

### Frontend Technologies
- **HTML5**: Semantic markup for dashboard structure
- **CSS3**: Responsive styling with custom color schemes
- **JavaScript (ES6+)**: DOM manipulation and AJAX calls for interactivity
- **Base64 Encoding**: Embedding matplotlib figures directly in HTML

### Data Science Concepts
- **Descriptive Statistics**: Mean, median, standard deviation, correlations
- **Statistical Testing**: Independent t-tests, Cohen's d effect sizes, p-values
- **Effect Size Analysis**: Eta-squared for variance explained by categorical factors
- **Data Visualization**: Pair plots, box plots, distribution analysis
- **Hypothesis Testing**: Testing the impact of test preparation on scores

### Software Engineering Concepts
- **MVC Pattern**: Separation of data (analysis.py), presentation (templates), and control (app.py)
- **Caching**: LRU cache for expensive data processing operations
- **Error Handling**: Graceful handling of missing data and file errors
- **Authentication**: Session-based login system
- **RESTful API**: JSON endpoints for dynamic content updates

## 🔄 Project Workflow

1. **Data Loading**: CSV file is loaded and preprocessed using pandas
2. **Statistical Analysis**: Comprehensive analysis including:
   - Summary statistics for each subject
   - Factor impact analysis using eta-squared
   - Correlation analysis between subjects
   - Hypothesis testing for test preparation effects
3. **Visualization Generation**: Matplotlib/Seaborn plots are created and encoded as base64
4. **Report Building**: All analysis results are compiled into a structured report dictionary
5. **Web Rendering**: Flask renders the report data in HTML templates
6. **User Interaction**: JavaScript handles subject switching and dynamic insights
7. **PDF Generation**: ReportLab creates formatted PDF reports on demand

## 📋 Prerequisites

- **Python 3.8+**: Required for running the Flask application
- **Git**: Version control system for cloning and managing the repository
- **Web Browser**: Modern browser with JavaScript enabled
- **Dataset**: StudentsPerformance.csv file (download from Kaggle)

## 🚀 Installation and Setup

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/student-performance-dashboard.git
cd student-performance-dashboard
```

### 2. Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Prepare Dataset
- Download the "Students Performance in Exams" dataset from Kaggle
- Place the `StudentsPerformance.csv` file in the `data/` directory
- Ensure the file structure matches the expected format

### 5. Configure Environment Variables (Optional)
Create a `.env` file in the root directory:
```env
FLASK_SECRET_KEY=your-secret-key-here
REPORT_USERNAME=admin
REPORT_PASSWORD=your-secure-password
```

## ▶️ Running the Application

### Development Mode
```bash
python app.py
```

### Production Mode
```bash
export FLASK_ENV=production
python app.py
```

The application will start on `http://127.0.0.1:5000`

### Default Login Credentials
- **Username**: admin
- **Password**: admin123

## 📖 Usage

1. **Login**: Use the default credentials to access the dashboard
2. **View Summary**: Review overall statistics and key insights on the main page
3. **Explore Subjects**: Use the subject selector to view math, reading, or writing specific analysis
4. **Analyze Factors**: Examine how different factors (lunch, test prep, etc.) affect performance
5. **View Visualizations**: Interact with pair plots and box plots for deeper insights
6. **Generate Reports**: Download PDF reports with comprehensive analysis
7. **Dynamic Insights**: Click on specific groups to get detailed performance insights

## 🔗 API Endpoints

- `GET /`: Main dashboard (requires login)
- `GET /login`: Login page
- `POST /login`: Process login
- `POST /logout`: Logout user
- `POST /api/insight`: Get dynamic insights for specific groups
- `GET /download-report`: Download PDF report

## 📊 Data Analysis Details

### Dataset Information
- **Source**: Kaggle "Students Performance in Exams"
- **Records**: ~1,000 student records
- **Features**: Gender, race/ethnicity, parental education, lunch type, test preparation, scores

### Statistical Methods
- **Correlation Analysis**: Pearson correlation between subject scores
- **Factor Analysis**: Eta-squared to measure variance explained by categorical variables
- **Hypothesis Testing**: Two-sample t-tests with unequal variance
- **Effect Sizes**: Cohen's d for practical significance of differences

### Key Insights Generated
- Performance gaps by socioeconomic factors
- Test preparation effectiveness
- Gender differences across subjects
- Parental education impact
- Score distributions and relationships

## 📤 Uploading to GitHub

### Step 1: Initialize Git Repository
```bash
# Initialize git in your project directory
git init

# Add all files to staging
git add .

# Make initial commit
git commit -m "Initial commit: Student Performance Dashboard"
```

### Step 2: Create GitHub Repository
1. Go to [GitHub.com](https://github.com) and sign in
2. Click the "+" icon in the top right corner
3. Select "New repository"
4. Name your repository (e.g., `student-performance-dashboard`)
5. Choose public or private
6. **Do NOT** initialize with README, .gitignore, or license (since you already have these)
7. Click "Create repository"

### Step 3: Connect Local Repository to GitHub
```bash
# Add the remote repository URL
git remote add origin https://github.com/yourusername/student-performance-dashboard.git

# Push your code to GitHub
git push -u origin main
```

### Step 4: Verify Upload
1. Refresh your GitHub repository page
2. Confirm all files are uploaded
3. Check that the README.md renders properly

### Additional GitHub Setup
- **Add .gitignore**: Create a `.gitignore` file to exclude `venv/`, `__pycache__/`, `.env`, etc.
- **Enable GitHub Pages**: Go to Settings → Pages → Source: main branch → Save
- **Add Topics**: Add relevant topics like `flask`, `data-analysis`, `education`, `dashboard`
- **Create Issues**: Set up issue templates for bug reports and feature requests

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Dataset from Kaggle "Students Performance in Exams"
- Flask framework for web development
- Pandas/NumPy/Scipy for data analysis
- Matplotlib/Seaborn for visualizations
- ReportLab for PDF generation

---

**Note**: The dataset file `StudentsPerformance.csv` is not included in this repository due to licensing. Please download it separately from Kaggle and place it in the `data/` directory to run the application.
# Student_Perfromance_Report
# Student_Perfromance_Report
# Arrows-Projects-2026
