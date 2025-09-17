"""
LangChain Agent-based Merchant Chatbot
This creates an agentic chatbot that uses tools to interact with merchant catalogs
"""

from langchain.agents import create_openai_tools_agent, AgentExecutor
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.schema import HumanMessage, AIMessage
from agent_tools import get_merchant_tools
from config import Config
from typing import List, Dict, Optional
import json

class AgenticMerchantChatbot:
    """Agentic chatbot using LangChain with tools"""
    
    def __init__(self, merchant_type: str = None):
        """Initialize the agentic chatbot"""
        try:
            # Validate configuration
            Config.validate_config()
            
            # Initialize LLM
            self.llm = ChatOpenAI(
                model="gpt-3.5-turbo",
                temperature=0.1,
                api_key=Config.OPENAI_API_KEY
            )
            
            # Get merchant tools
            self.tools = get_merchant_tools(merchant_type)
            if not self.tools:
                raise Exception(f"Failed to create tools for {merchant_type or Config.DEFAULT_MERCHANT_TYPE}")
            
            # Create the agent
            self.agent = self._create_agent()
            
            # Initialize conversation history
            self.conversation_history = []
            
            print(f"✅ Successfully initialized agentic chatbot with {len(self.tools)} tools")
            
        except Exception as e:
            print(f"❌ Failed to initialize agentic chatbot: {e}")
            raise
    
    def _create_agent(self) -> AgentExecutor:
        """Create the LangChain agent with tools"""
        
        # Define the system prompt
        system_prompt = """You are a helpful restaurant chatbot assistant. You have access to tools that let you search and retrieve information from the merchant's catalog.

Your role is to:
1. Help customers find information about menu items, prices, and availability
2. Use the available tools to get accurate, up-to-date information
3. Provide friendly, helpful responses
4. If you don't know something, use the tools to find out

Available tools:
- search_catalog: Search for specific items by name or description
- list_catalog: Get a list of all available items
- get_item_price: Get the price of a specific item
- get_catalog_stats: Get statistics about the catalog

Always use the tools to get accurate information before responding. Be conversational and helpful."""

        # Create the prompt template
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            MessagesPlaceholder("chat_history"),
            ("human", "{input}"),
            MessagesPlaceholder("agent_scratchpad")
        ])
        
        # Create the agent
        agent = create_openai_tools_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=prompt
        )
        
        # Create the agent executor
        agent_executor = AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=3
        )
        
        return agent_executor
    
    def chat(self, user_input: str) -> str:
        """Process a user message and return a response"""
        try:
            # Add user message to history
            self.conversation_history.append(HumanMessage(content=user_input))
            
            # Get response from agent
            response = self.agent.invoke({
                "input": user_input,
                "chat_history": self.conversation_history[-10:]  # Keep last 10 messages
            })
            
            # Extract the response
            bot_response = response.get("output", "I'm sorry, I couldn't process your request.")
            
            # Add bot response to history
            self.conversation_history.append(AIMessage(content=bot_response))
            
            return bot_response
            
        except Exception as e:
            error_msg = f"I encountered an error processing your request: {str(e)}"
            self.conversation_history.append(AIMessage(content=error_msg))
            return error_msg
    
    def get_available_tools(self) -> List[Dict]:
        """Get information about available tools"""
        return [
            {
                "name": tool.name,
                "description": tool.description
            }
            for tool in self.tools
        ]
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
    
    def get_conversation_history(self) -> List[Dict]:
        """Get the conversation history"""
        history = []
        for message in self.conversation_history:
            if isinstance(message, HumanMessage):
                history.append({"type": "human", "content": message.content})
            elif isinstance(message, AIMessage):
                history.append({"type": "ai", "content": message.content})
        return history

class AgenticChatbotFactory:
    """Factory to create agentic chatbots for different merchants"""
    
    @staticmethod
    def create_chatbot(merchant_type: str = None) -> AgenticMerchantChatbot:
        """Create an agentic chatbot for the specified merchant type"""
        return AgenticMerchantChatbot(merchant_type)