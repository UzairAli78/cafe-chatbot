# ☕ The Cozy Corner Cafe - AI Chatbot Assistant

An elegant, AI-powered cafe chatbot built with Streamlit and Groq's Llama 3.3 model. This application provides customers with instant answers about menu items, hours, location, and cafe amenities.

## ✨ Features

### 🎨 Enhanced UI Design
- **Animated cafe logo** with floating coffee steam effects
- **Gradient text effects** with shimmer animations
- **Custom chat bubbles** with smooth slide-in animations
- **Professional color scheme** inspired by coffee and warmth
- **Responsive sidebar** with hover effects and transitions
- **Custom scrollbar** styling matching the cafe theme

### 🔒 Security
- **Hidden API key** - No user input required, completely secure
- API key loaded from `.env` file (not exposed to users)
- Clean, professional interface without technical elements

### 💬 Chat Features
- Real-time responses powered by Llama 3.3 (70B)
- Context-aware conversations about:
  - Menu items and prices (hot drinks, cold drinks, food)
  - Opening hours and holidays
  - Location and parking information
  - WiFi network and password
  - Loyalty programs and policies
  - Facilities and amenities
- Chat history with clear button
- Friendly, emoji-enhanced responses

### 📱 User Experience
- Quick info cards in sidebar
- Suggested conversation starters
- Professional typography (Playfair Display + Lato)
- Smooth animations and transitions
- Mobile-responsive design

## 🚀 Setup Instructions

### Prerequisites
- Python 3.8 or higher
- Groq API key (free at [console.groq.com](https://console.groq.com))

### Installation

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Configure environment:**
- Ensure your `.env` file contains:
```
GROQ_API_KEY=your_api_key_here
```

3. **Run the application:**
```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## 📁 Project Structure

```
cafe-chatbot/
├── app.py                 # Main application file
├── cafe_data.json        # Cafe information and menu data
├── logo.svg              # Animated cafe logo
├── .env                  # Environment variables (API key)
├── requirements.txt      # Python dependencies
├── config.toml           # Streamlit theme configuration
└── README.md            # This file
```

## 🎨 Customization

### Modify Cafe Information
Edit `cafe_data.json` to update:
- Cafe name and tagline
- Menu items and prices
- Contact information
- Hours of operation
- Facilities and policies

### Adjust Theme Colors
Edit `.streamlit/config.toml` or `config.toml`:
```toml
[theme]
primaryColor = "#c8860a"      # Gold accent color
backgroundColor = "#0a0604"    # Dark background
secondaryBackgroundColor = "#1e1005"  # Card backgrounds
textColor = "#f5e6c8"         # Cream text
```

### Modify Logo
Replace `logo.svg` with your own cafe logo or design

## 🔧 Technical Details

### Technologies Used
- **Frontend:** Streamlit
- **AI Model:** Llama 3.3 70B (via Groq API)
- **Styling:** Custom CSS with animations
- **Data Format:** JSON for cafe information

### API Configuration
- Model: `llama-3.3-70b-versatile`
- Max tokens: 512
- Temperature: 0.7
- System prompt with full cafe context

### Security Features
- API key never exposed in UI
- Environment variable isolation
- No user authentication required
- Stateless conversation (can clear anytime)

## 📊 Features Breakdown

### What Users Can Ask
✅ Menu items and prices  
✅ Opening hours (weekdays, weekends, holidays)  
✅ Location and parking details  
✅ WiFi credentials  
✅ Payment methods  
✅ Loyalty program information  
✅ Facilities (seating, pet-friendly areas)  
✅ Specialty drinks and food  
✅ Reservations policy  

### AI Assistant Capabilities
- Friendly, conversational tone
- Emoji-enhanced responses
- Context-aware answers
- Polite handling of unknown queries
- Concise and helpful explanations

## 🎯 Deployment

### Streamlit Cloud
1. Push your code to GitHub
2. Connect to Streamlit Cloud
3. Add `GROQ_API_KEY` as a secret in settings
4. Deploy!

### Local Production
```bash
streamlit run app.py --server.port 8501 --server.headless true
```

## 🐛 Troubleshooting

**Issue: "API key not found"**
- Check that `.env` file exists in the project root
- Verify the API key is correctly formatted in `.env`
- Ensure `python-dotenv` is installed

**Issue: "Module not found"**
- Run `pip install -r requirements.txt`
- Check Python version (3.8+ required)

**Issue: Styling not loading**
- Clear browser cache
- Check that `config.toml` is in `.streamlit/` folder or root
- Restart the Streamlit server

## 📝 License

This project is open source and available for customization.

## 🙏 Credits

- **AI Model:** Groq (Llama 3.3 70B)
- **Framework:** Streamlit
- **Design:** Custom CSS with coffee-inspired theme
- **Fonts:** Google Fonts (Playfair Display, Lato)

---

Made with ☕ and 🤖 by The Cozy Corner Cafe Team
