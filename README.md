# 🤖 Agentic Merchant Chatbot

A modern, intelligent chatbot that integrates with Square and PayPal merchant accounts using LangChain agents with tools. The chatbot uses OpenAI GPT to intelligently select and execute tools based on user queries, providing a truly agentic experience.

## ✨ Features

- **🤖 Agentic Architecture**: Uses LangChain agents with intelligent tool selection
- **🛠️ Specialized Tools**: 4 powerful tools for catalog operations
- **🔐 OAuth Integration**: Secure authentication with Square and PayPal merchant accounts
- **📦 Real-time Catalog Access**: Live data from merchant APIs
- **🧠 Intelligent Reasoning**: OpenAI GPT decides which tools to use
- **💬 Multiple Interfaces**: Command-line and modern web interfaces
- **🔄 Reactive Responses**: Agent automatically chooses the right action
- **📱 Modern UI**: Beautiful, responsive web interface with tool indicators

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- OpenAI API key
- Square or PayPal merchant account credentials

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd HostBuddy
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp env_example.txt .env
   ```
   
   Edit `.env` file with your credentials:
   ```env
   # OpenAI Configuration (Required)
   OPENAI_API_KEY=your_openai_api_key_here
   
   # Square Configuration
   SQUARE_APPLICATION_ID=your_square_app_id
   SQUARE_ACCESS_TOKEN=your_square_access_token
   SQUARE_ENVIRONMENT=sandbox
   
   # PayPal Configuration
   PAYPAL_CLIENT_ID=your_paypal_client_id
   PAYPAL_CLIENT_SECRET=your_paypal_client_secret
   PAYPAL_MODE=sandbox
   
   # Chatbot Configuration
   DEFAULT_MERCHANT_TYPE=square
   ```

4. **Verify configuration**
   ```bash
   python main.py --config-check
   ```

## 🎯 Usage

### Command Line Interface

**Interactive Mode:**
```bash
python main.py
```

**Single Query Mode:**
```bash
python main.py --query "How much is the burrito?"
python main.py --query "Show me the menu"
```

**Specify Merchant:**
```bash
python main.py --merchant square
python main.py --merchant paypal
```

**Show Available Tools:**
```bash
python main.py --tools
```

### Web Interface

**Start the web server:**
```bash
python web_app.py
```

Then open your browser to: `http://localhost:5002`

## 💬 Example Queries

The chatbot can handle various types of natural language queries:

### Pricing Queries
- "How much is the burrito?"
- "What's the price of tacos?"
- "How expensive is the pizza?"

### Availability Queries
- "Do you have pizza?"
- "Is coffee available?"
- "Do you sell burgers?"

### Menu Browsing
- "Show me the menu"
- "What do you have?"
- "What's available?"

### Item Search
- "Search for chicken"
- "Find vegetarian options"
- "Do you have anything with beef?"

### Descriptions
- "What's in the burger?"
- "Tell me about the salad"
- "What ingredients are in the burrito?"

## 🏗️ Architecture

### Core Components

1. **`config.py`** - Configuration management and validation
2. **`merchant_integrations.py`** - Square and PayPal API integrations
3. **`nlp_processor.py`** - OpenAI GPT integration for natural language processing
4. **`chatbot.py`** - Main chatbot logic and orchestration
5. **`main.py`** - Command-line interface
6. **`web_app.py`** - Flask web application

### Integration Flow

```
User Query → NLP Processing → Merchant API → Response Generation → User
```

1. **Query Processing**: User input is analyzed using OpenAI GPT to extract intent and product information
2. **Merchant Integration**: The system authenticates and fetches catalog data from Square/PayPal
3. **Item Matching**: Products are matched against the user's query
4. **Response Generation**: A natural language response is generated using GPT
5. **User Response**: The final answer is presented to the user

## 🔧 Configuration

### Required Environment Variables

- `OPENAI_API_KEY`: Your OpenAI API key (required)

### Square Configuration

- `SQUARE_APPLICATION_ID`: Your Square application ID
- `SQUARE_ACCESS_TOKEN`: Your Square access token
- `SQUARE_ENVIRONMENT`: `sandbox` or `production`

### PayPal Configuration

- `PAYPAL_CLIENT_ID`: Your PayPal client ID
- `PAYPAL_CLIENT_SECRET`: Your PayPal client secret
- `PAYPAL_MODE`: `sandbox` or `live`

### Optional Configuration

- `DEFAULT_MERCHANT_TYPE`: Default merchant to use (`square` or `paypal`)

## 🔐 Security

- All API keys and credentials are stored in environment variables
- OAuth authentication is used for merchant account access
- No sensitive data is logged or stored in the application
- HTTPS is recommended for production deployments

## 🧪 Testing

### Test Configuration
```bash
python main.py --config-check
```

### Test Single Query
```bash
python main.py --query "How much is the burrito?"
```

### Test Web Interface
```bash
python web_app.py
# Open http://localhost:5000 in your browser
```

## 📊 API Endpoints (Web Interface)

- `GET /` - Main web interface
- `POST /api/chat` - Send chat message
- `GET /api/menu` - Get menu summary
- `GET /api/health` - Health check

## 🚨 Troubleshooting

### Common Issues

1. **Configuration Errors**
   - Ensure all required environment variables are set
   - Run `python main.py --config-check` to validate

2. **Authentication Failures**
   - Verify your Square/PayPal credentials
   - Check if you're using the correct environment (sandbox vs production)

3. **OpenAI API Errors**
   - Verify your OpenAI API key is valid
   - Check your OpenAI account has sufficient credits

4. **No Catalog Data**
   - Ensure your merchant account has products/catalog items
   - For Square: Check your catalog in the Square Dashboard
   - For PayPal: Note that PayPal requires products to be created first

### Debug Mode

Run with debug information:
```bash
python main.py --query "test" --merchant square
```

## 🔄 Development

### Adding New Merchant Integrations

1. Create a new class inheriting from `MerchantIntegration`
2. Implement required methods: `authenticate()`, `get_catalog()`, `search_items()`
3. Add the new integration to `MerchantFactory`

### Extending NLP Capabilities

1. Modify `NLPProcessor` class in `nlp_processor.py`
2. Add new query types and response patterns
3. Update the prompt templates for better accuracy

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📞 Support

For support and questions:
- Create an issue in the repository
- Check the troubleshooting section
- Review the configuration requirements

---

**Built with ❤️ using Python, OpenAI GPT, Flask, and modern web technologies.**