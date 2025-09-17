import requests
import json
from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from config import Config

class MerchantIntegration(ABC):
    """Abstract base class for merchant integrations"""
    
    @abstractmethod
    def authenticate(self) -> bool:
        """Authenticate with the merchant API"""
        pass
    
    @abstractmethod
    def get_catalog(self) -> List[Dict]:
        """Fetch the merchant's item catalog"""
        pass
    
    @abstractmethod
    def search_items(self, query: str) -> List[Dict]:
        """Search for items in the catalog"""
        pass

class SquareIntegration(MerchantIntegration):
    """Square merchant integration"""
    
    def __init__(self):
        self.app_id = Config.SQUARE_APPLICATION_ID
        self.access_token = Config.SQUARE_ACCESS_TOKEN
        self.environment = Config.SQUARE_ENVIRONMENT
        self.base_url = f"https://connect.squareup{'sandbox' if self.environment == 'sandbox' else ''}.com/v2"
        self.headers = {
            'Authorization': f'Bearer {self.access_token}',
            'Content-Type': 'application/json',
            'Square-Version': '2023-10-18'
        }
    
    def authenticate(self) -> bool:
        """Authenticate with Square API"""
        try:
            response = requests.get(
                f"{self.base_url}/locations",
                headers=self.headers
            )
            return response.status_code == 200
        except Exception as e:
            print(f"Square authentication failed: {e}")
            return False
    
    def get_catalog(self) -> List[Dict]:
        """Fetch Square catalog items"""
        try:
            response = requests.get(
                f"{self.base_url}/catalog/list",
                headers=self.headers,
                params={'types': 'ITEM'}
            )
            
            if response.status_code == 200:
                data = response.json()
                items = []
                
                for obj in data.get('objects', []):
                    if obj.get('type') == 'ITEM':
                        item_data = obj.get('item_data', {})
                        variations = item_data.get('variations', [])
                        
                        for variation in variations:
                            variation_data = variation.get('item_variation_data', {})
                            price_money = variation_data.get('price_money', {})
                            
                            items.append({
                                'id': variation.get('id'),
                                'name': item_data.get('name', 'Unknown Item'),
                                'description': item_data.get('description', ''),
                                'price': price_money.get('amount', 0) / 100,  # Convert cents to dollars
                                'currency': price_money.get('currency', 'USD'),
                                'category': item_data.get('category_id'),
                                'available': variation_data.get('track_inventory', True)
                            })
                
                return items
            else:
                print(f"Failed to fetch Square catalog: {response.status_code}")
                return []
                
        except Exception as e:
            print(f"Error fetching Square catalog: {e}")
            return []
    
    def search_items(self, query: str) -> List[Dict]:
        """Search for items in Square catalog"""
        catalog = self.get_catalog()
        query_lower = query.lower()
        
        matching_items = []
        for item in catalog:
            if (query_lower in item['name'].lower() or 
                query_lower in item['description'].lower()):
                matching_items.append(item)
        
        return matching_items

class PayPalIntegration(MerchantIntegration):
    """PayPal merchant integration"""
    
    def __init__(self):
        self.client_id = Config.PAYPAL_CLIENT_ID
        self.client_secret = Config.PAYPAL_CLIENT_SECRET
        self.mode = Config.PAYPAL_MODE
        self.base_url = f"https://api-m.{'sandbox.' if self.mode == 'sandbox' else ''}paypal.com"
        self.access_token = None
    
    def authenticate(self) -> bool:
        """Authenticate with PayPal API"""
        try:
            auth_url = f"{self.base_url}/v1/oauth2/token"
            auth_data = {
                'grant_type': 'client_credentials'
            }
            auth_headers = {
                'Accept': 'application/json',
                'Accept-Language': 'en_US',
                'Content-Type': 'application/x-www-form-urlencoded'
            }
            
            response = requests.post(
                auth_url,
                data=auth_data,
                headers=auth_headers,
                auth=(self.client_id, self.client_secret)
            )
            
            if response.status_code == 200:
                data = response.json()
                self.access_token = data.get('access_token')
                return True
            else:
                print(f"PayPal authentication failed: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"PayPal authentication error: {e}")
            return False
    
    def get_catalog(self) -> List[Dict]:
        """Fetch PayPal catalog products"""
        if not self.access_token:
            if not self.authenticate():
                return []
        
        try:
            headers = {
                'Authorization': f'Bearer {self.access_token}',
                'Content-Type': 'application/json'
            }
            
            # Note: PayPal's catalog API is more complex and requires product creation
            # For demo purposes, we'll return a mock catalog
            # In production, you'd need to create products in PayPal first
            mock_catalog = [
                {
                    'id': 'burrito-001',
                    'name': 'Chicken Burrito',
                    'description': 'Delicious chicken burrito with rice, beans, and cheese',
                    'price': 8.99,
                    'currency': 'USD',
                    'category': 'food',
                    'available': True
                },
                {
                    'id': 'taco-001',
                    'name': 'Beef Taco',
                    'description': 'Traditional beef taco with lettuce and tomato',
                    'price': 3.99,
                    'currency': 'USD',
                    'category': 'food',
                    'available': True
                },
                {
                    'id': 'drink-001',
                    'name': 'Coca Cola',
                    'description': 'Refreshing Coca Cola soft drink',
                    'price': 2.49,
                    'currency': 'USD',
                    'category': 'beverage',
                    'available': True
                }
            ]
            
            return mock_catalog
            
        except Exception as e:
            print(f"Error fetching PayPal catalog: {e}")
            return []
    
    def search_items(self, query: str) -> List[Dict]:
        """Search for items in PayPal catalog"""
        catalog = self.get_catalog()
        query_lower = query.lower()
        
        matching_items = []
        for item in catalog:
            if (query_lower in item['name'].lower() or 
                query_lower in item['description'].lower()):
                matching_items.append(item)
        
        return matching_items

class MerchantFactory:
    """Factory class to create merchant integrations"""
    
    @staticmethod
    def create_merchant(merchant_type: str = None) -> MerchantIntegration:
        """Create a merchant integration instance"""
        if merchant_type is None:
            merchant_type = Config.DEFAULT_MERCHANT_TYPE
        
        if merchant_type.lower() == 'square':
            return SquareIntegration()
        elif merchant_type.lower() == 'paypal':
            return PayPalIntegration()
        else:
            raise ValueError(f"Unsupported merchant type: {merchant_type}")