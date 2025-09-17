"""
LangChain Tools for Merchant Chatbot
These tools allow the agent to interact with merchant catalogs
"""

from langchain.tools import BaseTool
from langchain.pydantic_v1 import BaseModel, Field
from typing import List, Dict, Optional, Type
from merchant_integrations import MerchantIntegration, MerchantFactory
from config import Config
import json

class CatalogSearchInput(BaseModel):
    """Input for catalog search tool"""
    query: str = Field(description="Search term to find items in the catalog")

class CatalogListInput(BaseModel):
    """Input for catalog list tool"""
    limit: Optional[int] = Field(default=10, description="Maximum number of items to return")

class ItemPriceInput(BaseModel):
    """Input for item price tool"""
    item_name: str = Field(description="Name of the item to get price for")

class CatalogSearchTool(BaseTool):
    """Tool to search for items in the merchant catalog"""
    name = "search_catalog"
    description = "Search for items in the merchant catalog by name or description. Use this when user asks about specific items, prices, or availability."
    args_schema: Type[BaseModel] = CatalogSearchInput
    
    merchant: MerchantIntegration = Field(exclude=True)

    def __init__(self, merchant: MerchantIntegration, **kwargs):
        super().__init__(merchant=merchant, **kwargs)

    def _run(self, query: str) -> str:
        """Execute the catalog search"""
        try:
            items = self.merchant.search_items(query)
            if not items:
                return f"No items found matching '{query}' in the catalog."
            
            result = f"Found {len(items)} item(s) matching '{query}':\n"
            for item in items:
                result += f"• {item['name']} - ${item['price']:.2f}\n"
                if item.get('description'):
                    result += f"  Description: {item['description']}\n"
                result += "\n"
            
            return result
        except Exception as e:
            return f"Error searching catalog: {str(e)}"

class CatalogListTool(BaseTool):
    """Tool to list all items in the merchant catalog"""
    name = "list_catalog"
    description = "Get a list of all available items in the merchant catalog. Use this when user asks to see the menu, what's available, or wants to browse items."
    args_schema: Type[BaseModel] = CatalogListInput
    
    merchant: MerchantIntegration = Field(exclude=True)

    def __init__(self, merchant: MerchantIntegration, **kwargs):
        super().__init__(merchant=merchant, **kwargs)

    def _run(self, limit: int = 10) -> str:
        """Execute the catalog listing"""
        try:
            catalog = self.merchant.get_catalog()
            if not catalog:
                return "No items available in the catalog."
            
            # Limit results
            items = catalog[:limit]
            
            result = f"Here are the available items ({len(items)} of {len(catalog)} total):\n\n"
            for item in items:
                result += f"• {item['name']} - ${item['price']:.2f}\n"
                if item.get('description'):
                    result += f"  Description: {item['description']}\n"
                result += "\n"
            
            if len(catalog) > limit:
                result += f"... and {len(catalog) - limit} more items."
            
            return result
        except Exception as e:
            return f"Error listing catalog: {str(e)}"

class ItemPriceTool(BaseTool):
    """Tool to get the price of a specific item"""
    name = "get_item_price"
    description = "Get the price of a specific item. Use this when user asks about the price of a particular item."
    args_schema: Type[BaseModel] = ItemPriceInput
    
    merchant: MerchantIntegration = Field(exclude=True)

    def __init__(self, merchant: MerchantIntegration, **kwargs):
        super().__init__(merchant=merchant, **kwargs)

    def _run(self, item_name: str) -> str:
        """Execute the price lookup"""
        try:
            items = self.merchant.search_items(item_name)
            if not items:
                return f"Item '{item_name}' not found in the catalog."
            
            if len(items) == 1:
                item = items[0]
                return f"{item['name']} costs ${item['price']:.2f}. {item.get('description', '')}"
            else:
                result = f"Found multiple items matching '{item_name}':\n"
                for item in items:
                    result += f"• {item['name']} - ${item['price']:.2f}\n"
                return result
        except Exception as e:
            return f"Error getting price for '{item_name}': {str(e)}"

class CatalogStatsTool(BaseTool):
    """Tool to get catalog statistics"""
    name = "get_catalog_stats"
    description = "Get statistics about the catalog (total items, price range, etc.). Use this when user asks about catalog overview or statistics."
    args_schema: Type[BaseModel] = BaseModel
    
    merchant: MerchantIntegration = Field(exclude=True)

    def __init__(self, merchant: MerchantIntegration, **kwargs):
        super().__init__(merchant=merchant, **kwargs)

    def _run(self) -> str:
        """Execute the catalog stats"""
        try:
            catalog = self.merchant.get_catalog()
            if not catalog:
                return "No items in the catalog."
            
            prices = [item['price'] for item in catalog if item.get('price')]
            categories = {}
            for item in catalog:
                category = item.get('category', 'Uncategorized')
                categories[category] = categories.get(category, 0) + 1
            
            result = f"Catalog Statistics:\n"
            result += f"• Total items: {len(catalog)}\n"
            result += f"• Price range: ${min(prices):.2f} - ${max(prices):.2f}\n"
            result += f"• Average price: ${sum(prices)/len(prices):.2f}\n"
            result += f"• Categories: {len(categories)}\n"
            
            if categories:
                result += "\nItems by category:\n"
                for category, count in categories.items():
                    result += f"  • {category}: {count} items\n"
            
            return result
        except Exception as e:
            return f"Error getting catalog stats: {str(e)}"

def get_merchant_tools(merchant_type: str = None) -> List[BaseTool]:
    """Get all tools for a specific merchant type"""
    try:
        merchant = MerchantFactory.create_merchant(merchant_type)
        if not merchant.authenticate():
            raise Exception(f"Failed to authenticate with {merchant_type or Config.DEFAULT_MERCHANT_TYPE}")
        
        tools = [
            CatalogSearchTool(merchant),
            CatalogListTool(merchant),
            ItemPriceTool(merchant),
            CatalogStatsTool(merchant)
        ]
        
        return tools
    except Exception as e:
        print(f"Error creating tools: {e}")
        return []