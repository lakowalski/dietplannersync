# DietPlannerSync

DietPlannerSync is a simple tool designed to synchronize your diet plans from caterers APIs to the Fitatu diet planner application. 

## Features

- Automatic authorization with both Fitatu and caterers platforms.
- Fetches dish data from the caterer's API.
- Applies fetched dish data to Fitatu for a specific time period.
- Supports custom date ranges for applying the diet.

## Supported caterrers
- Minuta Osiem
- Dietly.pl

## Getting Started

These instructions will get you a copy of the project up and running on your local machine for development and testing purposes.

### Prerequisites

- Python 3.x
- Fitatu account
- Minuta Osiem or Dietly.pl account

### Environment Variables

The application uses the following environment variables:

```env
START_DATE = "<START_DATE>"
END_DATE = "<END_DATE>"
FITATU_USERNAME = "<YOUR_FITATU_USERNAME>"
FITATU_PASSWORD = "<YOUR_FITATU_PASSWORD>"
FITATU_ACTIVITY_PLAN_ID = "<YOUR_FITATU_ACTIVITY_PLAN_ID>"
```

Minuta Osiem parameters:
```env
CATERER = "MINUTAOSIEM"
MINUTAOSIEM_USERNAME = "<YOUR_MINUTAOSIEM_USERNAME>"
MINUTAOSIEM_PASSWORD = "<YOUR_MINUTAOSIEM_PASSWORD>"
MINUTAOSIEM_DIET_ID = "<DIET_ID>"
```

Dietly.pl parameters:
```env
CATERER = "DIETLY"
DIETLY_USERNAME = "<YOUR_MINUTAOSIEM_USERNAME>"
DIETLY_PASSWORD = "<YOUR_MINUTAOSIEM_PASSWORD>"
DIETLY_COMPANY = "<YOUR_DIETLY_COMPANY_ID>"
DIETLY_ORDER_ID = "<YOUR_DIETLY_ORDER_ID>"
```

### Running DietPlannerSync

To execute the application, run the main.py script with Python:

```bash
python main.py
```

The script will authenticate with both the Fitatu and Carerer's APIs, fetch data about dishes, and apply the data to the specified Fitatu activity plan within the provided date range.

Please remember to replace placeholders such as `<START_DATE>`, `<END_DATE>`, etc. with your actual data.

## MCP Server for Fitatu

This project also includes an MCP (Model Context Protocol) server that exposes Fitatu API as tools for AI assistants like Claude.

### Available MCP Tools

| Tool | Description |
|------|-------------|
| `fitatu_login` | Authenticate with Fitatu API |
| `fitatu_get_profile` | Get user profile information |
| `fitatu_get_activity_plans` | List diet/activity plans |
| `fitatu_get_diet_plan` | Get meals for a specific date |
| `fitatu_add_meal` | Add a custom meal to the plan |
| `fitatu_search_food` | Search Fitatu food database |
| `fitatu_get_food_details` | Get nutritional info for a food item |

### Running MCP Server

**Option 1: Standalone server (no dependencies)**
```bash
python mcp_fitatu_server.py
```

**Option 2: Using MCP SDK (recommended)**
```bash
pip install mcp
python mcp_fitatu_sdk_server.py
```

### MCP Configuration

Add to your MCP client configuration (e.g., Claude Desktop):

```json
{
  "mcpServers": {
    "fitatu": {
      "command": "python",
      "args": ["path/to/mcp_fitatu_server.py"]
    }
  }
}
```

### Example Usage with AI

Once configured, you can ask Claude to:
- "Log me into Fitatu and show my diet plans"
- "Add a breakfast meal: scrambled eggs, 300 kcal, 20g protein, 22g fat, 2g carbs"
- "Search for 'chicken breast' in Fitatu database"
- "Show my meals for today"