"""
Example Usage Script for AEP Schema Updater

This script demonstrates how to use the SchemaUpdater class programmatically
without the web UI.
"""

from schema_updater import SchemaUpdater
from aep_connector import AEPConnector
import json

def example_basic_update():
    """Example: Basic schema field update"""
    print("=" * 60)
    print("Example 1: Basic Schema Field Update")
    print("=" * 60)
    
    updater = SchemaUpdater()
    
    # Update a simple string field
    results = updater.update_schema_field(
        schema_id="your_schema_id_here",
        field_path="properties/_tenant/emailAddress",
        data_type="string",
        description="Customer email address for communication",
        sandboxes=["dev", "staging"]  # Specify sandboxes or None for all
    )
    
    print(json.dumps(results, indent=2))
    print()

def example_advanced_update():
    """Example: Advanced schema field update with additional properties"""
    print("=" * 60)
    print("Example 2: Advanced Schema Field Update")
    print("=" * 60)
    
    updater = SchemaUpdater()
    
    # Update a field with advanced properties
    results = updater.update_schema_field(
        schema_id="your_schema_id_here",
        field_path="properties/_tenant/age",
        data_type="integer",
        description="Customer age in years",
        sandboxes=["dev"],
        additional_properties={
            "title": "Age",
            "minimum": 0,
            "maximum": 150,
            "default": 0
        }
    )
    
    print(json.dumps(results, indent=2))
    print()

def example_enum_field():
    """Example: Create a field with enum values"""
    print("=" * 60)
    print("Example 3: Field with Enum Values")
    print("=" * 60)
    
    updater = SchemaUpdater()
    
    # Update a field with enum values
    results = updater.update_schema_field(
        schema_id="your_schema_id_here",
        field_path="properties/_tenant/status",
        data_type="string",
        description="Customer status",
        sandboxes=["dev"],
        additional_properties={
            "title": "Status",
            "enum": ["active", "inactive", "pending", "suspended"]
        }
    )
    
    print(json.dumps(results, indent=2))
    print()

def example_array_field():
    """Example: Create an array field"""
    print("=" * 60)
    print("Example 4: Array Field")
    print("=" * 60)
    
    updater = SchemaUpdater()
    
    # Update an array field
    results = updater.update_schema_field(
        schema_id="your_schema_id_here",
        field_path="properties/_tenant/tags",
        data_type="array",
        description="Customer tags for segmentation",
        sandboxes=["dev"],
        additional_properties={
            "title": "Tags",
            "items": {
                "type": "string"
            }
        }
    )
    
    print(json.dumps(results, indent=2))
    print()

def example_email_field():
    """Example: Create an email field with format validation"""
    print("=" * 60)
    print("Example 5: Email Field with Format")
    print("=" * 60)
    
    updater = SchemaUpdater()
    
    # Update an email field with format
    results = updater.update_schema_field(
        schema_id="your_schema_id_here",
        field_path="properties/_tenant/contactEmail",
        data_type="string",
        description="Contact email address",
        sandboxes=["dev"],
        additional_properties={
            "title": "Contact Email",
            "format": "email",
            "minLength": 5,
            "maxLength": 100
        }
    )
    
    print(json.dumps(results, indent=2))
    print()

def example_get_schema():
    """Example: Get schema information"""
    print("=" * 60)
    print("Example 6: Get Schema Information")
    print("=" * 60)
    
    updater = SchemaUpdater()
    
    result = updater.get_schema_info(
        schema_id="your_schema_id_here",
        sandbox="dev"
    )
    
    if result['success']:
        print("Schema retrieved successfully!")
        print(f"Schema Title: {result['data'].get('title', 'N/A')}")
        print(f"Schema Type: {result['data'].get('type', 'N/A')}")
    else:
        print(f"Failed to get schema: {result['message']}")
    print()

def example_list_schemas():
    """Example: List schemas in a sandbox"""
    print("=" * 60)
    print("Example 7: List Schemas")
    print("=" * 60)
    
    updater = SchemaUpdater()
    
    result = updater.list_schemas(
        sandbox="dev",
        limit=10
    )
    
    if result['success']:
        schemas = result['data'].get('results', [])
        print(f"Found {len(schemas)} schemas:")
        for schema in schemas[:5]:  # Show first 5
            print(f"  - {schema.get('title', 'Untitled')}: {schema.get('$id', 'N/A')}")
    else:
        print(f"Failed to list schemas: {result['message']}")
    print()

def example_test_connection():
    """Example: Test connection to sandboxes"""
    print("=" * 60)
    print("Example 8: Test Connections")
    print("=" * 60)
    
    connector = AEPConnector()
    sandboxes = connector.get_all_sandboxes()
    
    print(f"Testing connection to {len(sandboxes)} sandboxes...")
    for sandbox in sandboxes:
        success = connector.test_connection(sandbox)
        status = "✓ Connected" if success else "✗ Failed"
        print(f"  {sandbox}: {status}")
    print()

def main():
    """Run all examples"""
    print("\n" + "=" * 60)
    print("AEP Schema Updater - Example Usage")
    print("=" * 60 + "\n")
    
    print("⚠️  Note: Update the schema_id and sandbox names before running!")
    print()
    
    try:
        # Test connection first
        example_test_connection()
        
        # Uncomment the examples you want to run:
        
        # example_basic_update()
        # example_advanced_update()
        # example_enum_field()
        # example_array_field()
        # example_email_field()
        # example_get_schema()
        # example_list_schemas()
        
        print("=" * 60)
        print("Examples completed!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        print("\nMake sure you have:")
        print("1. Configured your .env file with valid credentials")
        print("2. Updated the schema_id and sandbox names in the examples")
        print("3. Installed all dependencies (pip install -r requirements.txt)")

if __name__ == "__main__":
    main()

# Made with Bob
