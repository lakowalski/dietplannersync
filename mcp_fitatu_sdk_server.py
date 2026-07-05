#!/usr/bin/env python3
"""
MCP Server for Fitatu API using the official MCP SDK.
Install: pip install mcp
"""

import json
import os
import uuid
from typing import Any

import requests
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# Fitatu API configuration
API_HOST = 'pl-pl.fitatu.com'
ORIGIN_HEADER = 'https://www.fitatu.com/'
API_SECRET = 'PYRXtfs88UDJMuCCrNpLV'
API_KEY = 'FITATU-MOBILE-APP'


class FitatuClient:
    """Fitatu API client."""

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
        """Get current user profile."""
        if not self.authenticated:
            return {"error": "Not authenticated"}
        
        resp = self.session.get(f'https://{API_HOST}/api/profile')
        return resp.json() if resp.status_code == 200 else {"error": resp.text}

    def get_activity_plans(self) -> dict:
        """Get user's activity plans."""
        if not self.authenticated:
            return {"error": "Not authenticated"}
        
        resp = self.session.get(f'https://{API_HOST}/api/activity-plans')
        return resp.json() if resp.status_code == 200 else {"error": resp.text}

    def get_diet_plan(self, activity_plan_id: str, date: str) -> dict:
        """Get diet plan for a specific date."""
        if not self.authenticated:
            return {"error": "Not authenticated"}
        
        resp = self.session.get(
            f'https://{API_HOST}/api/diet-plan/{activity_plan_id}/days/{date}'
        )
        return resp.json() if resp.status_code == 200 else {"error": resp.text}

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
        """Insert a meal into the diet plan."""
        if not self.authenticated:
            return {"error": "Not authenticated"}
        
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
            return {"success": True, "message": f"Meal '{dish_name}' added"}
        return {"error": resp.text}

    def search_food(self, query: str, limit: int = 20) -> dict:
        """Search for food in Fitatu database."""
        if not self.authenticated:
            return {"error": "Not authenticated"}
        
        resp = self.session.get(
            f'https://{API_HOST}/api/food/search',
            params={"query": query, "limit": limit}
        )
        return resp.json() if resp.status_code == 200 else {"error": resp.text}

    def get_food_details(self, food_id: str) -> dict:
        """Get food item details."""
        if not self.authenticated:
            return {"error": "Not authenticated"}
        
        resp = self.session.get(f'https://{API_HOST}/api/food/{food_id}')
        return resp.json() if resp.status_code == 200 else {"error": resp.text}


# Create MCP server and Fitatu client
server = Server("fitatu-mcp-server")
fitatu_client = FitatuClient()


@server.list_tools()
async def list_tools() -> list[Tool]:
    """List available Fitatu tools."""
    return [
        Tool(
            name="fitatu_login",
            description="Authenticate with Fitatu API. Required before using other tools.",
            inputSchema={
                "type": "object",
                "properties": {
                    "username": {"type": "string", "description": "Fitatu email/username"},
                    "password": {"type": "string", "description": "Fitatu password"}
                },
                "required": ["username", "password"]
            }
        ),
        Tool(
            name="fitatu_get_profile",
            description="Get current user's Fitatu profile.",
            inputSchema={"type": "object", "properties": {}}
        ),
        Tool(
            name="fitatu_get_activity_plans",
            description="Get list of user's diet/activity plans.",
            inputSchema={"type": "object", "properties": {}}
        ),
        Tool(
            name="fitatu_get_diet_plan",
            description="Get meals for a specific date.",
            inputSchema={
                "type": "object",
                "properties": {
                    "activity_plan_id": {"type": "string", "description": "Activity plan ID"},
                    "date": {"type": "string", "description": "Date (YYYY-MM-DD)"}
                },
                "required": ["activity_plan_id", "date"]
            }
        ),
        Tool(
            name="fitatu_add_meal",
            description="Add a custom meal to the diet plan.",
            inputSchema={
                "type": "object",
                "properties": {
                    "activity_plan_id": {"type": "string", "description": "Activity plan ID"},
                    "date": {"type": "string", "description": "Date (YYYY-MM-DD)"},
                    "meal_type": {
                        "type": "string",
                        "enum": ["breakfast", "second_breakfast", "dinner", "snack", "supper"],
                        "description": "Meal type"
                    },
                    "dish_name": {"type": "string", "description": "Dish name"},
                    "calories": {"type": "number", "description": "Calories (kcal)"},
                    "protein": {"type": "number", "description": "Protein (g)"},
                    "fat": {"type": "number", "description": "Fat (g)"},
                    "carbohydrates": {"type": "number", "description": "Carbs (g)"}
                },
                "required": ["activity_plan_id", "date", "meal_type", "dish_name",
                           "calories", "protein", "fat", "carbohydrates"]
            }
        ),
        Tool(
            name="fitatu_search_food",
            description="Search Fitatu food database.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query"},
                    "limit": {"type": "integer", "description": "Max results", "default": 20}
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="fitatu_get_food_details",
            description="Get nutritional info for a food item.",
            inputSchema={
                "type": "object",
                "properties": {
                    "food_id": {"type": "string", "description": "Food item ID"}
                },
                "required": ["food_id"]
            }
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Execute a Fitatu tool."""
    result = None
    
    if name == "fitatu_login":
        result = fitatu_client.login(arguments["username"], arguments["password"])
    elif name == "fitatu_get_profile":
        result = fitatu_client.get_user_profile()
    elif name == "fitatu_get_activity_plans":
        result = fitatu_client.get_activity_plans()
    elif name == "fitatu_get_diet_plan":
        result = fitatu_client.get_diet_plan(
            arguments["activity_plan_id"],
            arguments["date"]
        )
    elif name == "fitatu_add_meal":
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
    elif name == "fitatu_search_food":
        result = fitatu_client.search_food(
            arguments["query"],
            arguments.get("limit", 20)
        )
    elif name == "fitatu_get_food_details":
        result = fitatu_client.get_food_details(arguments["food_id"])
    else:
        result = {"error": f"Unknown tool: {name}"}
    
    return [TextContent(type="text", text=json.dumps(result, indent=2, ensure_ascii=False))]


async def main():
    """Run the MCP server."""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
