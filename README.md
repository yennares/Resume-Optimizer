# Resume Optimizer 🧐📊

AI-powered web app that optimizes resumes for specific job descriptions to pass Applicant Tracking Systems (ATS). Upload your resume, paste a job description, and get an ATS-optimized version instantly.

## ✨ Key Features

- **Multi-format Support** - PDF, TXT, HTML
- **Dual AI Providers** - Groq (primary) + OpenAI (fallback)
- **Smart Validation** - Ensures quality inputs
- **Live Preview** - See results in real-time
- **One-Click Download** - Export as HTML
- **ATS-Optimized** - Keywords integration & formatting

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- API key from [Groq](https://console.groq.com/) (free) or [OpenAI](https://platform.openai.com/api-keys)

### Installation

1. **Clone repository**
   ```bash
   git clone https://github.com/yennares/Resume-Optimizer.git
   cd Resume-Optimizer
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Setup environment**
   ```bash
   # Windows
   copy .env.example .env

   # macOS/Linux
   cp .env.example .env
   ```

4. **Add API keys** (edit `.env` file)
   ```env
   GROQ_API_KEY=your_key_here
   OPENAI_API_KEY=your_key_here  # Optional
   ```

5. **Run the app**
   ```bash
   streamlit run app.py
   ```

   Open `http://localhost:8501` in your browser

## 📁 Project Structure

```
Resume-Optimizer/
├── app.py              # Main application
├── utils/llm_utils.py  # AI & file processing
├── prompts/            # AI prompt templates
├── style.css           # Resume styling
└── requirements.txt    # Dependencies
```

## ⚙️ Configuration

### AI Models
- **Groq**: `llama-3.1-8b-instant` (default, free)
- **OpenAI**: `gpt-4o-mini` (fallback)
- Change models in `utils/llm_utils.py` for better quality

### Customize
- Edit `prompts/system.txt` and `prompts/user.txt` for AI behavior
- Modify `style.css` for resume appearance
- Use sidebar in app to switch between AI providers

## 💡 Usage Tips

- Use well-formatted original resumes
- Provide complete job descriptions
- Always review AI output before sending
- Create multiple versions for different roles

## 🚧 Roadmap

- PDF export
- Word/DOCX support
- Resume scoring
- Batch processing
- Cover letter generation

## 📄 License

MIT License - Open source and free to use

## 🤝 Contributing

PRs welcome! Fork → Branch → Commit → Push → PR

---

Made with ❤️ for job seekers | Powered by [Groq](https://groq.com/) & [OpenAI](https://openai.com/)
