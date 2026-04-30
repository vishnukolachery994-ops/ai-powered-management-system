

# AI-Powered Task & Knowledge Management System
An MVP platform designed for organizational efficiency. Administrators build a central knowledge base and delegate work, while Users utilize an AI-powered semantic search engine to retrieve information and manage their assigned tasks.

## 🚀 Tech Stack
### **Backend (Python)**
*   **FastAPI**: High-performance web framework for building the REST API.
*   **SQLAlchemy**: ORM for managing the MySQL relational schema and persistence.
*   **PyJWT**: For secure, stateless JWT authentication.
*   **LangChain & Google Gemini**: For advanced reasoning, summarization, and RAG orchestration.
*   **FAISS**: High-performance local vector database for document embeddings.
*   **Tavily AI**: External search engine for real-time web-grounded fallbacks.

### **Frontend (React.js)**
*   **React**: Component-based UI structure for Admin and User dashboards.
*   **Axios**: For handling asynchronous API requests and JWT token interception.
*   **Tailwind/CSS-in-JS**: For clean, responsive styling.

### **Database**
*   **MySQL**: Storing structured data for users, roles, tasks, and activity logs.

## 🛠️ Setup & Installation

### **1. Database Setup**
Ensure you have a MySQL server running (e.g., via XAMPP or a local MySQL instance). Create the database:
```sql
CREATE DATABASE adaptive_rag_db;
```

### **2. Environment Configuration (.env)**
Create a `.env` file in the project root. Do not share this file publicly.

**Google AI Studio** - [https://aistudio.google.com/](https://aistudio.google.com/)
```ini
GOOGLE_API_KEY=your_gemini_api_key_here
```

**MySQL Connection (Async support via aiomysql)**
```ini
DATABASE_URL=mysql+aiomysql://root:password@127.0.0.1:3306/adaptive_rag_db
```

**External Search Tool (Real-time web fallback)**
```ini
TAVILY_API_KEY=your_tavily_key_here
```

### **3. Backend Installation**
```bash
# Navigate to root
python -m venv venv
source venv/bin/activate # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Run the application
uvicorn src.main:app --reload
```

### **4. Frontend Installation**
```bash
cd frontend
npm install
npm start
```

## 📖 Feature Implementation & Explanations

### **Authentication & RBAC**
The system uses JWT for role-aware access. Upon login, the server issues a token containing the `role_id`. Both the React frontend and FastAPI backend verify if a user is an Admin or a User before granting access to sensitive actions.

### **Hybrid AI Search (Adaptive RAG)**
Implemented a pipeline that combines local knowledge with real-time web search:
*   **Local Knowledge**: Files are chunked and stored in a FAISS vector store using local embeddings (`all-MiniLM-L6-v2`).
*   **Tavily Search**: Triggered as a fallback if information is missing from the local knowledge base.
*   **Synthesis**: Gemini processes retrieved context to generate grounded answers.

### **Relational Task Management**
*   Admins create and assign tasks via a dynamic user dropdown.
*   Logic prevents Admins from assigning tasks to themselves.
*   Users can update statuses between **Pending** and **Completed**.

### **Dynamic Filtering & Analytics**
*   **API Filtering**: The `/tasks` endpoint supports query parameters (e.g., `?status=Completed`).
*   **Dashboard**: Shows task completion ratios and "Top Search Insights" to identify common organizational queries.

## 📂 Folder Structure
```plaintext
📁 root/
├── 📄 .env                # Private Environment Variables
├── 📄 .env.example        # Template for environment setup
├── 📄 .gitignore          # Prevents uploading venv/node_modules
├── 📄 requirements.txt    # Backend dependencies
├── 📁 frontend/           # React application (UI)
└── 📁 src/                # Backend Source (9 Core Modules)
    ├── 📄 main.py         # Entry Point & API Routing
    ├── 📁 api/            # Endpoint Logic (Auth, Tasks, Analytics)
    ├── 📁 config/         # App Settings & LLM Prompts
    ├── 📁 core/           # Security, JWT, & Base Middlewares
    ├── 📁 db/             # MySQL Connection & Engine Setup
    ├── 📁 llms/           # Google Gemini Config & Rate Limiting
    ├── 📁 memory/         # MySQL-backed Chat History Persistence
    ├── 📁 models/         # Database (SQLAlchemy) & API (Pydantic) Schemas
    ├── 📁 rag/            # AI Engine (FAISS, Chunking, Graph logic)
    └── 📁 tools/          # Utility functions (LLM-Descriptions, Web Search)
```
