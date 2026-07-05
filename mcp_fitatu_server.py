#!/usr/bin/env python3
"""
MCP Server for Fitatu API
Exposes Fitatu diet planner functionality as MCP tools.
"""

import json
import sys
import uuid
from datetime import datetime
from typing import Any

import requests

# Fitatu API configuration
API_HOST = 'pl-pl.fitatu.com'
ORIGIN_HEADER = 'https://www.fitatu.com/'
API_SECRET = 'PYRXtfs88UDJMuCCrNpLV'
API_KEY = 'FITATU-MOBILE-APP'


class FitatuClient:
    """Fitatu API client for MCP server."""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json;charset=utf-8',
            'API-Key': API_KEY,
            'API-Secret': API_SECRET,
            'Origin': ORIGIN_HEADER
        })
        self.authenticated = False

    def login(self, username: str, password: str) -> dict:
        """Authenticate with Fitatu API."""
        payload = json.dumps({
            "_username": username,
            "_password": password
        })
        
        resp = self.session.post(f'https://{API_HOST}/api/login', data=payload)
        
        if resp.status_code == 200:
            data = resp.json()
            auth_token = data.get('token')
            if auth_token:
                self.session.headers.update({"Authorization": f"Bearer {auth_token}"})
                self.authenticated = True
                return {"success": True, "message": "Successfully authenticated"}
        
        return {"success": False, "error": resp.text}

    def get_user_profile(self) -> dict:
        """Get current user profile information."""
        if not self.authenticated:
            return {"error": "Not authenticated. Please login first."}
        
        resp = self.session.get(f'https://{API_HOST}/api/profile')
        if resp.status_code == 200:
            return resp.json()
        return {"error": resp.text}

    def get_activity_plans(self) -> dict:
        """Get list of user's activity plans."""
        if not self.authenticated:
            return {"error": "Not authenticated. Please login first."}
        
        resp = self.session.get(f'https://{API_HOST}/api/activity-plans')
        if resp.status_code == 200:
            return resp.json()
        return {"error": resp.text}

    def get_diet_plan(self, activity_plan_id: str, date: str) -> dict:
        """Get diet plan for a specific date."""
        if not self.authenticated:
            return {"error": "Not authenticated. Please login first."}
        
        resp = self.session.get(
            f'https://{API_HOST}/api/diet-plan/{activity_plan_id}/days/{date}'
        )
        if resp.status_code == 200:
            return resp.json()
        return {"error": resp.text}

    def insert_meal(
        self,
        activity_plan_id: str,
        day: str,
        meal_name: str,
        dish_name: str,
        energy: float,
        protein: float,
        fat: float,
        carbohydrate: float
    ) -> dict:
        """
        Insert a meal into the diet plan.
        
        Args:
            activity_plan_id: ID of the activity plan
            day: Date in YYYY-MM-DD format
            meal_name: One of: breakfast, second_breakfast, dinner, snack, supper
            dish_name: Name of the dish
            energy: Calories (kcal)
            protein: Protein in grams
            fat: Fat in grams
            carbohydrate: Carbohydrates in grams
        """
        if not self.authenticated:
            return {"error": "Not authenticated. Please login first."}
        
        valid_meals = ['breakfast', 'second_breakfast', 'dinner', 'snack', 'supper']
        if meal_name not in valid_meals:
            return {"error": f"Invalid meal_name. Must be one of: {valid_meals}"}
        
        payload = {
            day: {
                "dietPlan": {
                    meal_name: {
                        "items": [
                            {
                                "carbohydrate": carbohydrate,
                                "eaten": False,
                                "energy": energy,
                                "fat": fat,
                                "foodType": "CUSTOM_ITEM",
                                "ingredientsServing": None,
                                "mealNumber": None,
                                "measureId": 39,
                                "measureQuantity": 1,
                                "name": dish_name,
                                "numberOfMeals": None,
                                "planDayDietItemId": str(uuid.uuid1()),
                                "protein": protein,
                                "source": "API"
                            }
                        ]
                    }
                }
            }
        }
        
        resp = self.session.post(
            f'https://{API_HOST}/api/diet-plan/{activity_plan_id}/days',
            data=json.dumps(payload)
        )
        
        if resp.status_code in [200, 201]:
            return {"success": True, "message": f"Meal '{dish_name}' added successfully"}
        return {"error": resp.text, "status_code": resp.status_code}

    def search_food(self, query: str, limit: int = 20) -> dict:
        """Search for food in Fitatu database."""
        if not self.authenticated:
            return {"error": "Not authenticated. Please login first."}
        
        resp = self.session.get(
            f'https://{API_HOST}/api/food/search',
            params={"query": query, "limit": limit}
        )
        if resp.status_code == 200:
            return resp.json()
        return {"error": resp.text}

    def get_food_details(self, food_id: str) -> dict:
        """Get detailed information about a food item."""
        if not self.authenticated:
            return {"error": "Not authenticated. Please login first."}
        
        resp = self.session.get(f'https://{API_HOST}/api/food/{food_id}')
        if resp.status_code == 200:
            return resp.json()
        return {"error": resp.text}


# Global client instance
fitatu_client = FitatuClient()


# MCP Server implementation
def read_message() -> dict | None:
    """Read a JSON-RPC message from stdin."""
    try:
        line = sys.stdin.readline()
        if not line:
            return None
        return json.loads(line)
    except json.JSONDecodeError:
        return None


def write_message(message: dict):
    """Write a JSON-RPC message to stdout."""
    sys.stdout.write(json.dumps(message) + '\n')
    sys.stdout.flush()


def handle_initialize(request_id: int) -> dict:
    """Handle the initialize request."""
    return {
        "jsonrpc": "2.0",
        "id": request_id,
        "result": {
            "protocolVersion": "2024-11-05",
            "capabilities": {
                "tools": {}
            },
            "serverInfo": {
                "name": "fitatu-mcp-server",
                "version": "1.0.0"
            }
        }
    }


def handle_tools_list(request_id: int) -> dict:
    """Handle tools/list request."""
    tools = [
        {
            "name": "fitatu_login",
            "description": "Authenticate with Fitatu API. Must be called before using other tools.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "username": {
                        "type": "string",
                        "description": "Fitatu account email/username"
                    },
                    "password": {
                        "type": "string",
                        "description": "Fitatu account password"
                    }
                },
                "required": ["username", "password"]
            }
        },
        {
            "name": "fitatu_get_profile",
            "description": "Get current user's profile information from Fitatu.",
            "inputSchema": {
                "type": "object",
                "properties": {}
            }
        },
        {
            "name": "fitatu_get_activity_plans",
            "description": "Get list of user's activity plans (diet plans).",
            "inputSchema": {
                "type": "object",
                "properties": {}
            }
        },
        {
            "name": "fitatu_get_diet_plan",
            "description": "Get diet plan (meals) for a specific date.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "activity_plan_id": {
                        "type": "string",
                        "description": "ID of the activity plan"
                    },
                    "date": {
                        "type": "string",
                        "description": "Date in YYYY-MM-DD format"
                    }
                },
                "required": ["activity_plan_id", "date"]
            }
        },
        {
            "name": "fitatu_add_meal",
            "description": "Add a custom meal/dish to the diet plan.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "activity_plan_id": {
                        "type": "string",
                        "description": "ID of the activity plan"
                    },
                    "date": {
                        "type": "string",
                        "description": "Date in YYYY-MM-DD format"
                    },
                    "meal_type": {
                        "type": "string",
                        "enum": ["breakfast", "second_breakfast", "dinner", "snack", "supper"],
                        "description": "Type of meal"
                    },
                    "dish_name": {
                        "type": "string",
                        "description": "Name of the dish"
                    },
                    "calories": {
                        "type": "number",
                        "description": "Energy in kcal"
                    },
                    "protein": {
                        "type": "number",
                        "description": "Protein in grams"
                    },
                    "fat": {
                        "type": "number",
                        "description": "Fat in grams"
                    },
                    "carbohydrates": {
                        "type": "number",
                        "description": "Carbohydrates in grams"
                    }
                },
                "required": ["activity_plan_id", "date", "meal_type", "dish_name", 
                           "calories", "protein", "fat", "carbohydrates"]
            }
        },
        {
            "name": "fitatu_search_food",
            "description": "Search for food items in Fitatu database.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query (e.g., 'chicken breast', 'apple')"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of results (default: 20)",
                        "default": 20
                    }
                },
                "required": ["query"]
            }
        },
        {
            "name": "fitatu_get_food_details",
            "description": "Get detailed nutritional information about a food item.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "food_id": {
                        "type": "string",
                        "description": "ID of the food item (from search results)"
                    }
                },
                "required": ["food_id"]
            }
        }
    ]
    
    return {
        "jsonrpc": "2.0",
        "id": request_id,
        "result": {"tools": tools}
    }


def handle_tool_call(request_id: int, params: dict) -> dict:
    """Handle tools/call request."""
    tool_name = params.get("name")
    arguments = params.get("arguments", {})
    
    result = None
    
    if tool_name == "fitatu_login":
        result = fitatu_client.login(
            arguments["username"],
            arguments["password"]
        )
    
    elif tool_name == "fitatu_get_profile":
        result = fitatu_client.get_user_profile()
    
    elif tool_name == "fitatu_get_activity_plans":
        result = fitatu_client.get_activity_plans()
    
    elif tool_name == "fitatu_get_diet_plan":
        result = fitatu_client.get_diet_plan(
            arguments["activity_plan_id"],
            arguments["date"]
        )
    
    elif tool_name == "fitatu_add_meal":
        result = fitatu_client.insert_meal(
            activity_plan_id=arguments["activity_plan_id"],
            day=arguments["date"],
            meal_name=arguments["meal_type"],
            dish_name=arguments["dish_name"],
            energy=arguments["calories"],
            protein=arguments["protein"],
            fat=arguments["fat"],
            carbohydrate=arguments["carbohydrates"]
        )
    
    elif tool_name == "fitatu_search_food":
        result = fitatu_client.search_food(
            arguments["query"],
            arguments.get("limit", 20)
        )
    
    elif tool_name == "fitatu_get_food_details":
        result = fitatu_client.get_food_details(arguments["food_id"])
    
    else:
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "error": {
                "code": -32601,
                "message": f"Unknown tool: {tool_name}"
            }
        }
    
    return {
        "jsonrpc": "2.0",
        "id": request_id,
        "result": {
            "content": [
                {
                    "type": "text",
                    "text": json.dumps(result, indent=2, ensure_ascii=False)
                }
            ]
        }
    }


def main():
    """Main MCP server loop."""
    while True:
        message = read_message()
        if message is None:
            break
        
        method = message.get("method")
        request_id = message.get("id")
        params = message.get("params", {})
        
        response = None
        
        if method == "initialize":
            response = handle_initialize(request_id)
        elif method == "notifications/initialized":
            continue
        elif method == "tools/list":
            response = handle_tools_list(request_id)
        elif method == "tools/call":
            response = handle_tool_call(request_id, params)
        else:
            response = {
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {
                    "code": -32601,
                    "message": f"Method not found: {method}"
                }
            }
        
        if response:
            write_message(response)


if __name__ == "__main__":
    main()
