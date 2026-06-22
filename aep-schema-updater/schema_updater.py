"""
Schema Updater Module
Handles schema field updates across AEP sandboxes
"""
import logging
from typing import Dict, List, Any, Optional
from aep_connector import AEPConnector

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SchemaUpdater:
    """Class to handle schema updates across multiple sandboxes"""
    
    def __init__(self):
        """Initialize schema updater with AEP connector"""
        self.connector = AEPConnector()
    
    def update_schema_field(
        self,
        schema_id: str,
        field_path: str,
        data_type: str,
        description: str,
        sandboxes: Optional[List[str]] = None,
        additional_properties: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Update a schema field across specified sandboxes
        
        Args:
            schema_id (str): The schema ID to update
            field_path (str): The field path (e.g., "_tenant.fieldName" or "properties.fieldName")
            data_type (str): The data type (string, integer, boolean, number, array, object)
            description (str): Field description
            sandboxes (List[str], optional): List of sandboxes to update. If None, uses all configured sandboxes
            additional_properties (Dict[str, Any], optional): Additional field properties (title, format, etc.)
        
        Returns:
            Dict[str, Any]: Results of the update operation for each sandbox
        """
        if sandboxes is None:
            sandboxes = self.connector.get_all_sandboxes()
        
        results = {}
        
        for sandbox in sandboxes:
            try:
                logger.info(f"Updating schema {schema_id} in sandbox {sandbox}")
                result = self._update_field_in_sandbox(
                    sandbox=sandbox,
                    schema_id=schema_id,
                    field_path=field_path,
                    data_type=data_type,
                    description=description,
                    additional_properties=additional_properties
                )
                results[sandbox] = {
                    'success': True,
                    'message': 'Schema updated successfully',
                    'data': result
                }
                logger.info(f"Successfully updated schema in sandbox {sandbox}")
            except Exception as e:
                logger.error(f"Failed to update schema in sandbox {sandbox}: {str(e)}")
                results[sandbox] = {
                    'success': False,
                    'message': str(e),
                    'data': None
                }
        
        return results
    
    def _update_field_in_sandbox(
        self,
        sandbox: str,
        schema_id: str,
        field_path: str,
        data_type: str,
        description: str,
        additional_properties: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Update a field in a specific sandbox
        
        Args:
            sandbox (str): Sandbox name
            schema_id (str): Schema ID
            field_path (str): Field path
            data_type (str): Data type
            description (str): Description
            additional_properties (Dict[str, Any], optional): Additional properties
        
        Returns:
            Dict[str, Any]: Update result
        """
        schema_instance = self.connector.get_schema_instance(sandbox)
        
        # Get the current schema
        current_schema = schema_instance.getSchema(schema_id)
        
        # Build the field definition
        field_definition = self._build_field_definition(
            data_type=data_type,
            description=description,
            additional_properties=additional_properties
        )
        
        # Parse field path and update schema
        path_parts = field_path.split('.')
        
        # Create a patch operation for the schema
        # The AEPP library uses JSON Patch format
        patch_operations = self._create_patch_operations(
            path_parts=path_parts,
            field_definition=field_definition,
            current_schema=current_schema
        )
        
        # Update the schema using patchSchema method
        updated_schema = schema_instance.patchSchema(
            schemaId=schema_id,
            operations=patch_operations
        )
        
        return updated_schema
    
    def _build_field_definition(
        self,
        data_type: str,
        description: str,
        additional_properties: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Build field definition object
        
        Args:
            data_type (str): Data type
            description (str): Description
            additional_properties (Dict[str, Any], optional): Additional properties
        
        Returns:
            Dict[str, Any]: Field definition
        """
        field_def = {
            "type": data_type,
            "description": description
        }
        
        # Add additional properties if provided
        if additional_properties:
            field_def.update(additional_properties)
        
        # Add common XDM properties
        if 'title' not in field_def:
            # Generate title from description or use description
            field_def['title'] = description.split('.')[0].strip()
        
        # Handle array types
        if data_type == "array" and 'items' not in field_def:
            field_def['items'] = {'type': 'string'}  # Default to string array
        
        return field_def
    
    def _create_patch_operations(
        self,
        path_parts: List[str],
        field_definition: Dict[str, Any],
        current_schema: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Create JSON Patch operations for schema update
        
        Args:
            path_parts (List[str]): Field path parts
            field_definition (Dict[str, Any]): Field definition
            current_schema (Dict[str, Any]): Current schema
        
        Returns:
            List[Dict[str, Any]]: JSON Patch operations
        """
        # Build the JSON Pointer path
        json_pointer_path = "/" + "/".join(path_parts)
        
        # Check if field exists
        field_exists = self._check_field_exists(current_schema, path_parts)
        
        if field_exists:
            # Use 'replace' operation for existing fields
            operation = {
                "op": "replace",
                "path": json_pointer_path,
                "value": field_definition
            }
        else:
            # Use 'add' operation for new fields
            operation = {
                "op": "add",
                "path": json_pointer_path,
                "value": field_definition
            }
        
        return [operation]
    
    def _check_field_exists(
        self,
        schema: Dict[str, Any],
        path_parts: List[str]
    ) -> bool:
        """
        Check if a field exists in the schema
        
        Args:
            schema (Dict[str, Any]): Schema object
            path_parts (List[str]): Field path parts
        
        Returns:
            bool: True if field exists, False otherwise
        """
        current = schema
        for part in path_parts:
            if isinstance(current, dict) and part in current:
                current = current[part]
            else:
                return False
        return True
    
    def get_schema_info(self, schema_id: str, sandbox: str) -> Dict[str, Any]:
        """
        Get schema information from a specific sandbox
        
        Args:
            schema_id (str): Schema ID
            sandbox (str): Sandbox name
        
        Returns:
            Dict[str, Any]: Schema information
        """
        try:
            schema_instance = self.connector.get_schema_instance(sandbox)
            schema_data = schema_instance.getSchema(schema_id)
            return {
                'success': True,
                'data': schema_data
            }
        except Exception as e:
            logger.error(f"Failed to get schema info: {str(e)}")
            return {
                'success': False,
                'message': str(e)
            }
    
    def list_schemas(self, sandbox: str, limit: int = 50) -> Dict[str, Any]:
        """
        List schemas in a sandbox
        
        Args:
            sandbox (str): Sandbox name
            limit (int): Maximum number of schemas to return
        
        Returns:
            Dict[str, Any]: List of schemas
        """
        try:
            schema_instance = self.connector.get_schema_instance(sandbox)
            schemas = schema_instance.getSchemas(limit=limit)
            return {
                'success': True,
                'data': schemas
            }
        except Exception as e:
            logger.error(f"Failed to list schemas: {str(e)}")
            return {
                'success': False,
                'message': str(e)
            }

# Made with Bob
