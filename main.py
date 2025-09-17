#!/usr/bin/env python3
"""
Agentic Merchant Chatbot - Command Line Interface
A modern agentic chatbot using LangChain with tools
"""

import sys
import argparse
from chatbot import AgenticChatbotFactory
from config import Config

def print_banner():
    """Print the application banner"""
    print("=" * 60)
    print("🤖 AGENTIC MERCHANT CHATBOT")
    print("=" * 60)
    print("Powered by LangChain with intelligent tools!")
    print("Type 'help' for commands, 'quit' to exit")
    print("=" * 60)

def print_welcome():
    """Print welcome message"""
    print("\n🎉 Welcome to the Agentic Merchant Chatbot!")
    print("I can help you find information about our menu items using intelligent tools.")
    print("Try asking: 'How much is the burrito?' or 'What do you have?'\n")

def interactive_mode(merchant_type: str = None):
    """Run the agentic chatbot in interactive mode"""
    try:
        # Initialize chatbot
        print("🔄 Initializing agentic chatbot...")
        chatbot = AgenticChatbotFactory.create_chatbot(merchant_type)
        
        print_welcome()
        
        while True:
            try:
                # Get user input
                user_input = input("You: ").strip()
                
                # Check for exit commands
                if user_input.lower() in ['quit', 'exit', 'bye', 'goodbye']:
                    print("\n👋 Thanks for using the Agentic Merchant Chatbot! Goodbye!")
                    break
                
                if not user_input:
                    continue
                
                # Process the query
                print("🤖 Bot: ", end="")
                response = chatbot.chat(user_input)
                print(response)
                print()  # Add spacing
                
            except KeyboardInterrupt:
                print("\n\n👋 Thanks for using the Agentic Merchant Chatbot! Goodbye!")
                break
            except Exception as e:
                print(f"\n❌ Error: {e}")
                print("Please try again or type 'quit' to exit.\n")
                
    except Exception as e:
        print(f"❌ Failed to start agentic chatbot: {e}")
        print("\nPlease check your configuration and try again.")
        sys.exit(1)

def single_query_mode(query: str, merchant_type: str = None):
    """Process a single query and exit"""
    try:
        print("🔄 Initializing agentic chatbot...")
        chatbot = AgenticChatbotFactory.create_chatbot(merchant_type)
        
        print(f"Query: {query}")
        print("🤖 Bot:", chatbot.chat(query))
        
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

def show_tools(merchant_type: str = None):
    """Show available tools"""
    try:
        print("🔄 Initializing agentic chatbot...")
        chatbot = AgenticChatbotFactory.create_chatbot(merchant_type)
        
        tools = chatbot.get_available_tools()
        print(f"\n🛠️ Available Tools ({len(tools)}):")
        print("-" * 40)
        for tool in tools:
            print(f"• {tool['name']}")
            print(f"  {tool['description']}")
            print()
        
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Agentic Merchant Chatbot - Powered by LangChain with tools",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python agent_main.py                                    # Interactive mode
  python agent_main.py --merchant square                  # Use Square integration
  python agent_main.py --merchant paypal                  # Use PayPal integration
  python agent_main.py --query "How much is the burrito?" # Single query mode
  python agent_main.py --query "Show me the menu"         # Get menu summary
  python agent_main.py --tools                            # Show available tools
        """
    )
    
    parser.add_argument(
        '--merchant', 
        choices=['square', 'paypal'],
        help='Merchant integration to use (default: from config)'
    )
    
    parser.add_argument(
        '--query', '-q',
        help='Process a single query and exit'
    )
    
    parser.add_argument(
        '--tools',
        action='store_true',
        help='Show available tools and exit'
    )
    
    parser.add_argument(
        '--config-check',
        action='store_true',
        help='Check configuration and exit'
    )
    
    args = parser.parse_args()
    
    # Print banner
    print_banner()
    
    # Configuration check
    if args.config_check:
        try:
            Config.validate_config()
            print("✅ Configuration is valid!")
            
            # Show current config (without sensitive data)
            print(f"Default merchant: {Config.DEFAULT_MERCHANT_TYPE}")
            print(f"Square environment: {Config.SQUARE_ENVIRONMENT}")
            print(f"PayPal mode: {Config.PAYPAL_MODE}")
            
        except Exception as e:
            print(f"❌ Configuration error: {e}")
            print("\nPlease check your .env file and ensure all required variables are set.")
            sys.exit(1)
        
        return
    
    # Show tools
    if args.tools:
        show_tools(args.merchant)
        return
    
    # Validate configuration before starting
    try:
        Config.validate_config()
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        print("\nPlease check your .env file and ensure all required variables are set.")
        print("Run 'python agent_main.py --config-check' for more details.")
        sys.exit(1)
    
    # Run in appropriate mode
    if args.query:
        single_query_mode(args.query, args.merchant)
    else:
        interactive_mode(args.merchant)

if __name__ == "__main__":
    main()