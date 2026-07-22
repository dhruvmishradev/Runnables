import streamlit as st
import os
from dotenv import load_dotenv

# Load env variables (e.g. TAVILY_API_KEY, MISTRAL_API_KEY)
load_dotenv()

# Set page config
st.set_page_config(
    page_title="AI News Summarizer",
    page_icon="📰",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# Custom Styling (Minimalist Titanium & Carbon Tech Theme)
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&family=Outfit:wght@400;500;600;700;800&display=swap');
    
    /* Clean Streamlit defaults */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    div[data-testid="stHeader"] {visibility: hidden;}
    div[data-testid="stToolbar"] {visibility: hidden;}
    
    /* Main body background styling */
    .stApp {
        background: radial-gradient(circle at 50% 0%, #1c1917 0%, #0c0a09 100%) !important;
        color: #e7e5e4 !important;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }
    
    /* Center layout container */
    .block-container {
        padding-top: 4rem !important;
        padding-bottom: 4rem !important;
        max-width: 680px !important;
    }
    
    /* Form container border removal to preserve custom visual style */
    form[data-testid="stForm"] {
        border: none !important;
        padding: 0 !important;
        background-color: transparent !important;
    }
    
    /* Input customizations (Minimalist, dark gray with thin border) */
    div[data-baseweb="input"] {
        background-color: #18181b !important;
        border: 1px solid #27272a !important;
        border-radius: 10px !important;
        color: #f4f4f5 !important;
        transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
        box-shadow: none !important;
    }
    
    div[data-baseweb="input"]:focus-within {
        border-color: #e4e4e7 !important; /* Zinc 200 */
        background-color: #18181b !important;
    }
    
    div[data-baseweb="input"] input {
        color: #f4f4f5 !important;
        font-family: 'Inter', sans-serif !important;
        font-size: 0.95rem !important;
    }
    
    div[data-baseweb="input"] input::placeholder {
        color: #52525b !important; /* Zinc 600 */
    }
    
    label {
        font-family: 'Outfit', sans-serif !important;
        font-weight: 500 !important;
        color: #a1a1aa !important; /* Zinc 400 */
        margin-bottom: 6px !important;
        font-size: 0.9rem !important;
        letter-spacing: 0.3px !important;
    }
    
    /* Button customizations (Premium Minimalist White/Zinc Button) */
    .stButton>button, .stFormSubmitButton>button {
        background: #ffffff !important;
        color: #09090b !important; /* Charcoal black text */
        border: 1px solid #e4e4e7 !important;
        padding: 10px 24px !important;
        border-radius: 10px !important;
        font-family: 'Outfit', sans-serif !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
        letter-spacing: 0.3px !important;
        transition: all 0.2s ease !important;
        width: 100% !important;
        cursor: pointer !important;
        box-shadow: 0 1px 2px 0 rgba(0,0,0,0.05) !important;
    }
    
    .stButton>button:hover, .stFormSubmitButton>button:hover {
        background: #f4f4f5 !important; /* Zinc 100 */
        border-color: #ffffff !important;
        transform: translateY(-1px) !important;
        box-shadow: 0 4px 12px rgba(255, 255, 255, 0.08) !important;
    }
    
    .stButton>button:active, .stFormSubmitButton>button:active {
        transform: translateY(0px) !important;
    }
    
    /* Result section container styling (Clean Titanium Slate Card) */
    .summary-card {
        background: rgba(24, 24, 27, 0.4) !important; /* Zinc 900 */
        backdrop-filter: blur(20px) !important;
        -webkit-backdrop-filter: blur(20px) !important;
        border: 1px solid rgba(255, 255, 255, 0.05) !important;
        border-radius: 14px !important;
        padding: 24px 28px !important;
        margin-top: 10px !important;
        box-shadow: 0 10px 30px -10px rgba(0, 0, 0, 0.7) !important;
        animation: fadeInUp 0.5s cubic-bezier(0.16, 1, 0.3, 1) both;
    }
    
    /* Custom List styling inside Summary Card (Refined bullet points) */
    .summary-card ul {
        list-style-type: none !important;
        padding-left: 0 !important;
        margin-top: 16px !important;
        margin-bottom: 0 !important;
    }
    
    .summary-card li {
        position: relative !important;
        padding-left: 32px !important;
        margin-bottom: 14px !important;
        line-height: 1.6 !important;
        font-size: 0.98rem !important;
        color: #d4d4d8 !important; /* Zinc 300 */
    }
    
    /* Custom circular counting badge */
    .summary-card li .bullet-num {
        position: absolute !important;
        left: 0 !important;
        top: 3px !important;
        font-family: 'Outfit', sans-serif !important;
        font-weight: 700 !important;
        font-size: 0.75rem !important;
        color: #ffffff !important;
        background-color: rgba(255, 255, 255, 0.08) !important;
        border: 1px solid rgba(255, 255, 255, 0.15) !important;
        border-radius: 50% !important;
        width: 20px !important;
        height: 20px !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        box-shadow: 0 1px 3px rgba(0,0,0,0.3) !important;
    }
    
    /* Title styling (Minimalist Metallic Gradient) */
    .main-title {
        font-family: 'Outfit', sans-serif !important;
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #ffffff 0%, #a1a1aa 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 4px;
        text-align: center;
        padding-top: 10px;
        letter-spacing: -0.5px;
    }
    
    .subtitle {
        color: #71717a !important; /* Zinc 500 */
        font-family: 'Inter', sans-serif !important;
        font-size: 1rem;
        text-align: center;
        margin-bottom: 40px;
        font-weight: 400;
    }
    
    /* Animation fade in & slide up */
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(10px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .main-title, .subtitle, div[data-testid="stTextInput"], .stButton, .stFormSubmitButton {
        animation: fadeInUp 0.6s cubic-bezier(0.16, 1, 0.3, 1) both;
    }
    
    .main-title { animation-delay: 0.05s; }
    .subtitle { animation-delay: 0.15s; }
    div[data-testid="stTextInput"] { animation-delay: 0.25s; }
    .stButton, .stFormSubmitButton { animation-delay: 0.35s; }
    
    /* Alert details customization */
    div[data-testid="stNotification"] {
        background-color: rgba(24, 24, 27, 0.5) !important;
        border: 1px solid rgba(255, 255, 255, 0.05) !important;
        border-radius: 10px !important;
        backdrop-filter: blur(8px) !important;
        -webkit-backdrop-filter: blur(8px) !important;
    }
    
    /* Status container tweaks */
    div[data-testid="stStatusWidget"] {
        background-color: rgba(24, 24, 27, 0.5) !important;
        border: 1px solid rgba(255, 255, 255, 0.05) !important;
        border-radius: 10px !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# App Header
st.markdown('<h1 class="main-title">AI News Summarizer</h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Search and summarize the latest trends in seconds.</p>', unsafe_allow_html=True)

# Check API Keys
missing_keys = []
if not os.getenv("TAVILY_API_KEY"):
    missing_keys.append("TAVILY_API_KEY")
if not os.getenv("MISTRAL_API_KEY"):
    missing_keys.append("MISTRAL_API_KEY")

if missing_keys:
    st.warning(f"⚠️ Missing API Key(s) in environment: {', '.join(missing_keys)}. Please enter them below or add them to a `.env` file.")
    col1, col2 = st.columns(2)
    with col1:
        tavily_key = st.text_input("Tavily API Key", type="password", value=os.getenv("TAVILY_API_KEY", ""))
        if tavily_key:
            os.environ["TAVILY_API_KEY"] = tavily_key
    with col2:
        mistral_key = st.text_input("Mistral API Key", type="password", value=os.getenv("MISTRAL_API_KEY", ""))
        if mistral_key:
            os.environ["MISTRAL_API_KEY"] = mistral_key

# Search input & button wrapped in a borderless form
with st.form("search_form"):
    query = st.text_input(
        "What would you like to search for?", 
        value="", 
        placeholder="Search for latest AI news, tech trends, or market updates..."
    )
    submit_button = st.form_submit_button("Fetch & Summarize")

# Action trigger
if submit_button:
    if not query.strip():
        st.error("Please enter a search query.")
    elif not os.getenv("TAVILY_API_KEY") or not os.getenv("MISTRAL_API_KEY"):
        st.error("Please provide both Tavily and Mistral API keys to continue.")
    else:
        # Import packages here to avoid slow startup load
        from langchain_community.tools.tavily_search import TavilySearchResults
        from langchain_mistralai import ChatMistralAI
        from langchain_core.prompts import ChatPromptTemplate
        from langchain_core.output_parsers import StrOutputParser

        # Using st.status to show currently what's going on clearly and beautifully
        with st.status("Initializing tools and models...", expanded=True) as status:
            try:
                status.update(label="Searching the web for latest updates...", state="running")
                search_tool = TavilySearchResults(max_results=5)
                news_result = search_tool.run(query)
                
                status.update(label="Analyzing search results and generating summary...", state="running")
                llm = ChatMistralAI(model="mistral-small-2506")
                prompt = ChatPromptTemplate.from_template(
                    """
                    You are a helpful assistant.
                    
                    Summarize the following news into clear, insightful bullet points.
                    
                    IMPORTANT: Output ONLY the plain text bullet points. Do NOT wrap your output in markdown code blocks, backticks, or any HTML tags.
                    
                    {news}
                    """
                )
                chain = prompt | llm | StrOutputParser()
                result = chain.invoke({"news": news_result})
                
                # Strip any potential markdown code blocks/fences (e.g. ```markdown ... ```)
                cleaned_result = result.strip()
                if cleaned_result.startswith("```"):
                    # Remove leading backticks and language keyword
                    lines = cleaned_result.split("\n")
                    if lines[0].startswith("```"):
                        lines = lines[1:]
                    if lines and lines[-1].startswith("```"):
                        lines = lines[:-1]
                    cleaned_result = "\n".join(lines).strip()

                # Convert markdown bullet points to HTML numbered lists safely
                html_bullets = ""
                count = 1
                for line in cleaned_result.split("\n"):
                    line = line.strip()
                    if not line:
                        continue
                    
                    bullet_text = ""
                    is_bullet = False
                    if line.startswith("- ") or line.startswith("* ") or line.startswith("• ") or line.startswith("✦ "):
                        bullet_text = line[2:].strip()
                        is_bullet = True
                    elif line.startswith("1. ") or line.startswith("2. ") or line.startswith("3. ") or line.startswith("4. ") or line.startswith("5. ") or line.startswith("6. ") or line.startswith("7. ") or line.startswith("8. ") or line.startswith("9. "):
                        parts = line.split(". ", 1)
                        bullet_text = parts[1].strip() if len(parts) > 1 else line
                        is_bullet = True
                    
                    if is_bullet:
                        html_bullets += f"<li><span class='bullet-num'>{count}</span>{bullet_text}</li>\n"
                        count += 1
                    else:
                        html_bullets += f"<p style='margin-top: 10px; margin-bottom: 5px; color: #a1a1aa;'>{line}</p>\n"

                if html_bullets:
                    cleaned_result_html = f"<ul>{html_bullets}</ul>"
                else:
                    cleaned_result_html = f"<p>{cleaned_result}</p>"

                # Show results in a single st.markdown block inside st.status
                card_content = f"""
                <div class="summary-card">
                    <h3 style='font-family:"Outfit", sans-serif; color:#ffffff; margin-top:0; font-weight:600; font-size:1.25rem; letter-spacing:0.3px;'>Executive Summary</h3>
                    {cleaned_result_html}
                </div>
                """
                st.markdown(card_content, unsafe_allow_html=True)
                
                # Keep status block expanded on completion so the user sees results immediately
                status.update(label="Summary generated successfully!", state="complete", expanded=True)
                
            except Exception as e:
                status.update(label="An error occurred during execution", state="error")
                st.error(f"Error details: {e}")