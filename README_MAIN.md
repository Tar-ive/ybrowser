# YBrowser - Automated YC Job Application System 🚀

An intelligent, orchestrated workflow system for automatically applying to Y Combinator startup jobs. Features AI-powered job scraping, application tailoring, human-in-the-loop review, and automated submission using Browser Use Cloud.

## ✨ Features

- **🔍 Smart Job Scraping**: Uses Firecrawl with structured JSON extraction for precise job data
- **🎨 AI Application Tailoring**: Claude-powered personalized cover letters and application messages  
- **👁️ Human-in-the-Loop Review**: Edit and approve applications before submission
- **🤖 Automated Submission**: Browser Use Cloud handles YC portal navigation and form submission
- **📊 Real-time Monitoring**: Track application status with live workflow updates
- **⚡ Multiple Interfaces**: Both orchestrated workflow and standalone agent modes

## 🏗️ Architecture

```mermaid
graph TD
    A[Job URL Input] --> B[Job Scraper Agent]
    B --> C[Application Tailor Agent]  
    C --> D[Human Review & Approval]
    D --> E[Application Submission Agent]
    E --> F[YC Portal Submission]
    
    B --> G[Firecrawl API]
    C --> H[Claude API]
    E --> I[Browser Use Cloud]
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Required API keys:
  - Browser Use Cloud API key
  - Anthropic Claude API key  
  - Firecrawl API key
  - YC account credentials

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/[username]/ybrowser.git
cd ybrowser
```

2. **Set up virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install flask browser-use-sdk anthropic firecrawl-py python-dotenv
```

4. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your API keys and credentials
```

### Environment Variables

Create a `.env` file with:

```bash
# YC Account (for automated submission)
YC_USERNAME=your_yc_email@example.com
YC_PASSWORD=your_yc_password

# API Keys
BROWSER_USE_API_KEY=bu_your_browser_use_key
ANTHROPIC_API_KEY=sk-ant-your_claude_key
FIRECRAWL_API_KEY=fc-your_firecrawl_key
```

## 🎯 Usage

### Orchestrated Workflow (Recommended)

1. **Start the web interface**
```bash
python orchestrated_app.py
```

2. **Access the application**
   - Open http://localhost:5002
   - Enter YC job URL and your resume/background
   - Review and approve tailored application
   - Monitor automated submission

### Standalone Agents

Run individual agents for testing or custom workflows:

```bash
# Job scraping only
python job_scraper_agent.py

# Application tailoring only  
python application_tailor_agent.py

# Full demo workflow
python demo.py
```

## 📁 Project Structure

```
ybrowser/
├── README.md                          # This file
├── orchestrated_app.py                # Main orchestrated web interface
├── app.py                            # Standalone web interface
├── job_scraper_agent.py              # Firecrawl-based job extraction
├── application_tailor_agent.py       # Claude-powered application tailoring
├── application_submission_agent.py   # Browser Use automated submission
├── demo.py                          # Demo workflow
├── templates/
│   ├── index.html                   # Standalone interface
│   └── orchestrated_index.html     # Orchestrated workflow interface
├── workflow_orchestrator.py        # Workflow coordination logic
├── .env.example                    # Environment template
└── docs/
    ├── CUSTOMIZATION_GUIDE.md     # Customization instructions
    ├── README_ORCHESTRATED.md     # Orchestrated workflow details
    └── browser_use.txt            # Browser Use documentation
```

## 🔧 Key Components

### Job Scraper Agent
- **Technology**: Firecrawl Python SDK with Pydantic models
- **Features**: Structured JSON extraction, fallback to markdown parsing
- **Output**: Standardized job details (company, position, requirements, etc.)

### Application Tailor Agent  
- **Technology**: Claude 3.5 Sonnet for content generation
- **Features**: Personalized cover letters, achievement matching, company research
- **Output**: Tailored application content with confidence scoring

### Application Submission Agent
- **Technology**: Browser Use Cloud for web automation
- **Features**: 4-strategy modal text input, error handling, progress monitoring
- **Output**: Automated YC portal form submission

## 🎨 Web Interface Features

### Orchestrated Workflow
- **Real-time status updates**: Live progress tracking
- **Editable content**: Modify applications before submission  
- **Character counting**: Optimize for YC form limits
- **Auto-save**: Preserve edits during review
- **Pre-filled credentials**: Streamlined setup

### Responsive Design
- **Mobile-friendly**: Works on all device sizes
- **Dark/Light themes**: Automatic theme detection
- **Progress indicators**: Visual workflow status
- **Error handling**: User-friendly error messages

## ⚙️ Configuration

### Model Selection
The system attempts to use Claude Sonnet 4 but may fall back to other models based on Browser Use Cloud availability:

```python
claude_model_names = [
    "claude-sonnet-4-20250514",     # Primary choice
    "claude-sonnet-4-0",            # Alternative format
    "claude-3.5-sonnet",            # Fallback option
    # Additional fallbacks...
]
```

### Browser Use Settings
- **4-Strategy Text Input**: Multiple approaches for reliable form filling
- **Enhanced Error Handling**: Automatic retries and fallback methods
- **Session Management**: Proper cleanup and monitoring

## 🚨 Known Issues & Limitations

### Browser Use Cloud Model Selection
- **Issue**: Browser Use Cloud may default to O3 model despite Claude specifications
- **Impact**: Affects task reliability for complex web automation
- **Workaround**: System provides clear warnings and error context
- **Status**: Documented limitation, consider local Browser Use for model control

### Rate Limits
- **Browser Use**: Concurrent session limits on free tier
- **Claude API**: Standard rate limits apply
- **Firecrawl**: Monthly crawl limits

## 🛠️ Development

### Adding New Features

1. **New Agents**: Extend base agent classes in respective files
2. **Frontend Updates**: Modify HTML templates in `templates/` directory
3. **Workflow Changes**: Update `workflow_orchestrator.py`

### Testing

```bash
# Test individual components
python job_scraper_agent.py
python application_tailor_agent.py

# Test full workflow  
python demo.py

# Test web interface
python orchestrated_app.py
```

### Debugging

- **Verbose Logging**: Set debug mode in Flask apps
- **Browser Use Sessions**: Monitor at https://cloud.browser-use.com
- **API Responses**: Check logs for API error details

## 📚 Documentation

- **[Orchestrated Workflow Guide](README_ORCHESTRATED.md)**: Detailed workflow documentation
- **[Customization Guide](CUSTOMIZATION_GUIDE.md)**: Customization and extension instructions
- **[Browser Use Documentation](browser_use.txt)**: Complete Browser Use API reference

## 🔒 Security & Privacy

- **Environment Variables**: All sensitive data stored in `.env` (gitignored)
- **Local Processing**: Application content processed locally before submission
- **API Security**: Uses official SDKs with secure authentication
- **No Data Storage**: No persistent storage of personal information

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚠️ Disclaimer

This tool is for educational and personal use only. Users are responsible for:
- Complying with YC terms of service
- Ensuring accuracy of submitted applications
- Following ethical job application practices
- Respecting rate limits and API terms

## 🆘 Support

- **Issues**: Report bugs and feature requests via GitHub Issues
- **Documentation**: Check the docs/ directory for detailed guides
- **Community**: Join discussions in GitHub Discussions

---

**Made with ❤️ for the YC startup community**

*Streamline your job applications with AI-powered automation while maintaining human oversight and quality control.*