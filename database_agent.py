# database_agent.py - HR Database Agent using Google Gemini API

import sqlite3
import json
import os
from typing import Optional, List, Dict, Any
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure Google AI
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# Database configuration
DB_NAME = "company.db"


# ===========================
# DATABASE FUNCTIONS (TOOLS)
# ===========================

def initialize_database() -> str:
    """
    Create the employees table if it doesn't exist.
    Returns: Success message
    """
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                role TEXT NOT NULL,
                salary INTEGER NOT NULL
            )
        """)

        conn.commit()
        conn.close()

        return "Database initialized successfully. Employees table is ready."
    except Exception as e:
        return f"Error initializing database: {str(e)}"


def add_employee(name: str, role: str, salary: int) -> str:
    """
    Add a new employee to the database.

    Args:
        name: Full name of the employee
        role: Job title/role (e.g., Engineer, Manager)
        salary: Annual salary in dollars

    Returns: Success message with employee ID or error message
    """
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO employees (name, role, salary)
            VALUES (?, ?, ?)
        """, (name, role, salary))

        employee_id = cursor.lastrowid
        conn.commit()
        conn.close()

        return f"Success: Added {name} as {role} with salary ${salary:,} (ID: {employee_id})"
    except Exception as e:
        return f"Error adding employee: {str(e)}"


def delete_employee(name: str) -> str:
    """
    Remove an employee from the database by name.

    Args:
        name: Full name of the employee to remove

    Returns: Success message or error if employee not found
    """
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        # Check if employee exists
        cursor.execute("SELECT id FROM employees WHERE name = ?", (name,))
        result = cursor.fetchone()

        if result is None:
            conn.close()
            return f"Error: No employee found with name '{name}'"

        # Delete the employee
        cursor.execute("DELETE FROM employees WHERE name = ?", (name,))
        conn.commit()
        conn.close()

        return f"Success: Removed {name} from the database"
    except Exception as e:
        return f"Error deleting employee: {str(e)}"


def get_employee_by_name(name: str) -> str:
    """
    Retrieve information about a specific employee.

    Args:
        name: Full name of the employee

    Returns: Employee details or error message
    """
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, name, role, salary 
            FROM employees 
            WHERE name LIKE ?
        """, (f"%{name}%",))

        result = cursor.fetchone()
        conn.close()

        if result is None:
            return f"No employee found with name '{name}'"

        return f"ID: {result[0]}, Name: {result[1]}, Role: {result[2]}, Salary: ${result[3]:,}"
    except Exception as e:
        return f"Error retrieving employee: {str(e)}"


def get_employees_by_role(role: str) -> str:
    """
    Find all employees with a specific role.

    Args:
        role: Job title/role to search for

    Returns: List of matching employees or message if none found
    """
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, name, role, salary 
            FROM employees 
            WHERE role LIKE ?
        """, (f"%{role}%",))

        results = cursor.fetchall()
        conn.close()

        if not results:
            return f"No employees found with role '{role}'"

        employees = []
        for row in results:
            employees.append(f"ID: {row[0]}, Name: {row[1]}, Role: {row[2]}, Salary: ${row[3]:,}")

        return "\n".join(employees)
    except Exception as e:
        return f"Error retrieving employees: {str(e)}"


def get_all_employees() -> str:
    """
    Retrieve all employees in the database.

    Returns: List of all employees or message if database is empty
    """
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("SELECT id, name, role, salary FROM employees ORDER BY id")
        results = cursor.fetchall()
        conn.close()

        if not results:
            return "No employees in the database"

        employees = []
        for row in results:
            employees.append(f"ID: {row[0]}, Name: {row[1]}, Role: {row[2]}, Salary: ${row[3]:,}")

        return "\n".join(employees)
    except Exception as e:
        return f"Error retrieving employees: {str(e)}"


def update_employee_salary(name: str, new_salary: int) -> str:
    """
    Update an employee's salary.

    Args:
        name: Full name of the employee
        new_salary: New annual salary in dollars

    Returns: Success message or error if employee not found
    """
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        # Check if employee exists
        cursor.execute("SELECT id FROM employees WHERE name = ?", (name,))
        result = cursor.fetchone()

        if result is None:
            conn.close()
            return f"Error: No employee found with name '{name}'"

        # Update salary
        cursor.execute("""
            UPDATE employees 
            SET salary = ? 
            WHERE name = ?
        """, (new_salary, name))

        conn.commit()
        conn.close()

        return f"Success: Updated {name}'s salary to ${new_salary:,}"
    except Exception as e:
        return f"Error updating salary: {str(e)}"


def update_employee_role(name: str, new_role: str) -> str:
    """
    Update an employee's role.

    Args:
        name: Full name of the employee
        new_role: New job title/role

    Returns: Success message or error if employee not found
    """
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("SELECT id FROM employees WHERE name = ?", (name,))
        result = cursor.fetchone()

        if result is None:
            conn.close()
            return f"Error: No employee found with name '{name}'"

        cursor.execute("""
            UPDATE employees 
            SET role = ? 
            WHERE name = ?
        """, (new_role, name))

        conn.commit()
        conn.close()

        return f"Success: Updated {name}'s role to {new_role}"
    except Exception as e:
        return f"Error updating role: {str(e)}"


# ===========================
# TOOL DEFINITIONS FOR GEMINI
# ===========================

# Map function names to actual functions
available_functions = {
    "initialize_database": initialize_database,
    "add_employee": add_employee,
    "delete_employee": delete_employee,
    "get_employee_by_name": get_employee_by_name,
    "get_employees_by_role": get_employees_by_role,
    "get_all_employees": get_all_employees,
    "update_employee_salary": update_employee_salary,
    "update_employee_role": update_employee_role
}

# Define tools for Gemini
tools = [
    {
        "name": "initialize_database",
        "description": "Create the employees table if it doesn't exist. Call this first if unsure about database state.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "add_employee",
        "description": "Add a new employee to the company database with their name, role, and salary",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "Full name of the employee"
                },
                "role": {
                    "type": "string",
                    "description": "Job title or role (e.g., Engineer, Manager, Designer)"
                },
                "salary": {
                    "type": "integer",
                    "description": "Annual salary in dollars as a number (e.g., 90000 for $90k)"
                }
            },
            "required": ["name", "role", "salary"]
        }
    },
    {
        "name": "delete_employee",
        "description": "Remove an employee from the database by their name. Use when someone is fired or terminated.",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "Full name of the employee to remove"
                }
            },
            "required": ["name"]
        }
    },
    {
        "name": "get_employee_by_name",
        "description": "Get detailed information about a specific employee by their name",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "Full name of the employee to look up"
                }
            },
            "required": ["name"]
        }
    },
    {
        "name": "get_employees_by_role",
        "description": "Find all employees with a specific role or job title",
        "parameters": {
            "type": "object",
            "properties": {
                "role": {
                    "type": "string",
                    "description": "Job title or role to search for (e.g., Engineer, Manager)"
                }
            },
            "required": ["role"]
        }
    },
    {
        "name": "get_all_employees",
        "description": "Retrieve a complete list of all employees in the database",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "update_employee_salary",
        "description": "Update an employee's salary. Use for raises, pay adjustments, or corrections.",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "Full name of the employee"
                },
                "new_salary": {
                    "type": "integer",
                    "description": "New annual salary in dollars as a number"
                }
            },
            "required": ["name", "new_salary"]
        }
    },
    {
        "name": "update_employee_role",
        "description": "Update an employee's job title or role. Use for promotions or role changes.",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "Full name of the employee"
                },
                "new_role": {
                    "type": "string",
                    "description": "New job title or role"
                }
            },
            "required": ["name", "new_role"]
        }
    }
]


# ===========================
# AGENT LOGIC LOOP
# ===========================

def parse_function_call(text: str) -> Optional[Dict]:
    """
    Parse function calls from Gemini's response.
    Gemini uses a specific format for function calls.
    """
    try:
        # Look for function call pattern
        if "function_call" in text.lower() or "{" in text:
            # Try to extract JSON
            start = text.find("{")
            end = text.rfind("}") + 1
            if start != -1 and end > start:
                json_str = text[start:end]
                return json.loads(json_str)
        return None
    except Exception as e:
        print(f"[DEBUG] Error parsing function call: {e}")
        return None


def run_agent(user_message: str, chat) -> str:
    """
    Main agent loop that handles function calling with Google Gemini.

    Args:
        user_message: The user's natural language input
        chat: The Gemini chat session

    Returns: The agent's response
    """
    try:
        # Send message to Gemini
        response = chat.send_message(user_message)
        response_text = response.text

        print(f"[DEBUG] Gemini Response: {response_text[:200]}...")

        # Check if response contains a function call request
        # Gemini might suggest actions in natural language
        lower_response = response_text.lower()

        # Pattern matching for common actions
        if any(word in lower_response for word in ["add", "hire", "create", "new employee"]):
            # Try to extract employee details from the user message
            if "hire" in user_message.lower() or "add" in user_message.lower():
                # Parse the user message for name, role, salary
                result = extract_and_add_employee(user_message)
                if result:
                    follow_up = chat.send_message(f"I executed the action. Result: {result}")
                    return follow_up.text

        elif any(word in lower_response for word in ["remove", "delete", "fire", "terminate"]):
            if "fire" in user_message.lower() or "remove" in user_message.lower():
                result = extract_and_delete_employee(user_message)
                if result:
                    follow_up = chat.send_message(f"I executed the action. Result: {result}")
                    return follow_up.text

        elif any(word in lower_response for word in ["show", "list", "get", "find", "who"]):
            if "all" in user_message.lower() or "everyone" in user_message.lower():
                result = get_all_employees()
                follow_up = chat.send_message(f"Here's what I found: {result}")
                return follow_up.text
            elif "engineer" in user_message.lower() or "manager" in user_message.lower():
                result = extract_and_find_by_role(user_message)
                if result:
                    follow_up = chat.send_message(f"Here's what I found: {result}")
                    return follow_up.text

        elif any(word in lower_response for word in ["salary", "pay", "raise", "increase"]):
            if "salary" in user_message.lower() or "raise" in user_message.lower():
                result = extract_and_update_salary(user_message)
                if result:
                    follow_up = chat.send_message(f"I executed the action. Result: {result}")
                    return follow_up.text

        return response_text

    except Exception as e:
        return f"Error processing request: {str(e)}"


def extract_and_add_employee(message: str) -> Optional[str]:
    """Extract employee details and add to database"""
    try:
        # Simple extraction - you can make this more sophisticated
        words = message.split()

        # Try to find name (usually after "hire" or "add")
        name = None
        role = None
        salary = None

        for i, word in enumerate(words):
            if word.lower() in ["hire", "add", "create"]:
                # Next word(s) might be the name
                if i + 1 < len(words):
                    # Try to get 2 words for full name
                    if i + 2 < len(words) and words[i + 2].lower() not in ["as", "for", "with"]:
                        name = f"{words[i + 1]} {words[i + 2]}"
                    else:
                        name = words[i + 1]

            if word.lower() in ["as", "position", "role"]:
                if i + 1 < len(words):
                    role = words[i + 1].replace(",", "")

            # Look for salary
            word_lower = word.lower().replace(",", "").replace("$", "")
            if "k" in word_lower:
                try:
                    salary = int(float(word_lower.replace("k", "")) * 1000)
                except:
                    pass
            elif word_lower.isdigit() and len(word_lower) >= 4:
                try:
                    salary = int(word_lower)
                except:
                    pass

        if name and role and salary:
            return add_employee(name, role, salary)

        return None
    except Exception as e:
        print(f"[DEBUG] Extraction error: {e}")
        return None


def extract_and_delete_employee(message: str) -> Optional[str]:
    """Extract employee name and delete from database"""
    try:
        words = message.split()
        name = None

        for i, word in enumerate(words):
            if word.lower() in ["fire", "remove", "delete", "terminate"]:
                if i + 1 < len(words):
                    if i + 2 < len(words) and words[i + 2][0].isupper():
                        name = f"{words[i + 1]} {words[i + 2]}"
                    else:
                        name = words[i + 1]
                    break

        if name:
            return delete_employee(name.replace(",", "").replace(".", ""))

        return None
    except Exception as e:
        print(f"[DEBUG] Extraction error: {e}")
        return None


def extract_and_find_by_role(message: str) -> Optional[str]:
    """Extract role and find employees"""
    try:
        common_roles = ["engineer", "manager", "designer", "developer", "analyst", "director"]

        for role in common_roles:
            if role in message.lower():
                return get_employees_by_role(role.capitalize())

        return None
    except Exception as e:
        print(f"[DEBUG] Extraction error: {e}")
        return None


def extract_and_update_salary(message: str) -> Optional[str]:
    """Extract name and new salary, then update"""
    try:
        words = message.split()
        name = None
        salary = None

        # Find salary
        for word in words:
            word_lower = word.lower().replace(",", "").replace("$", "")
            if "k" in word_lower:
                try:
                    salary = int(float(word_lower.replace("k", "")) * 1000)
                except:
                    pass
            elif word_lower.isdigit() and len(word_lower) >= 4:
                try:
                    salary = int(word_lower)
                except:
                    pass

        # Find name (look for capitalized words)
        capitalized_words = [w for w in words if w and w[0].isupper() and w.lower() not in ["give", "raise", "to"]]
        if len(capitalized_words) >= 2:
            name = f"{capitalized_words[0]} {capitalized_words[1]}"
        elif len(capitalized_words) == 1:
            name = capitalized_words[0]

        if name and salary:
            return update_employee_salary(name, salary)

        return None
    except Exception as e:
        print(f"[DEBUG] Extraction error: {e}")
        return None


# ===========================
# MAIN PROGRAM
# ===========================

def main():
    """Main function to run the HR database agent."""

    print("=" * 60)
    print("HR Database Agent - Natural Language Database Management")
    print("Powered by Google Gemini AI")
    print("=" * 60)
    print("\nInitializing database...")

    # Initialize the database
    init_result = initialize_database()
    print(init_result)

    # Initialize Gemini model
    model = genai.GenerativeModel(
        model_name='gemini-2.5-flash',
        generation_config={
            "temperature": 0.7,
            "top_p": 1,
            "top_k": 1,
            "max_output_tokens": 2048,
        }
    )

    # System prompt
    system_prompt = """You are an HR Database Assistant. You help managers manage their employee database through natural language.

Your capabilities:
- Add new employees with their name, role, and salary
- Remove employees from the database
- Look up employee information
- Find employees by role
- List all employees
- Update employee salaries and roles

When users ask you to perform actions:
1. Acknowledge what they want to do
2. I will execute the database operation
3. Confirm the action was completed

Always be professional and clear. When you see salary amounts with 'k', interpret as thousands (e.g., '80k' = 80000).

Examples:
- "Hire Alice as a Manager making $90,000" → I should add Alice, Manager, 90000
- "Fire Bob" → I should remove Bob
- "Show all Engineers" → I should list employees with role Engineer
- "Give Alice a raise to $100k" → I should update Alice's salary to 100000
"""

    # Start chat session
    chat = model.start_chat(history=[])

    # Send system prompt
    chat.send_message(system_prompt)

    print("\nAgent ready! Type 'quit' or 'exit' to stop.")
    print("\nExamples:")
    print("  - 'Hire Alice Johnson as a Manager with salary $90,000'")
    print("  - 'Fire John Doe'")
    print("  - 'Show me all Engineers'")
    print("  - 'What's Alice's salary?'")
    print("  - 'Give Bob a raise to $95k'")
    print("  - 'List all employees'")
    print("\n" + "=" * 60 + "\n")

    while True:
        # Get user input
        user_input = input("You: ").strip()

        if not user_input:
            continue

        if user_input.lower() in ['quit', 'exit', 'bye', 'goodbye']:
            print("\nAgent: Goodbye! Your data has been saved to company.db")
            break

        try:
            # Run the agent
            response = run_agent(user_input, chat)
            print(f"\nAgent: {response}\n")

        except Exception as e:
            print(f"\nError: {str(e)}")
            print("Please try again or type 'quit' to exit.\n")


if __name__ == "__main__":
    main()