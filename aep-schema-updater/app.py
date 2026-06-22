"""
Flask Web Application for AEP Schema Updater
Provides a user interface for updating schema fields across sandboxes
"""
from flask import Flask, render_template, request, jsonify
from schema_updater import SchemaUpdater
from aep_connector import AEPConnector
import logging
import traceback

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Initialize schema updater
try:
    schema_updater = SchemaUpdater()
    connector = AEPConnector()
    logger.info("Application initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize application: {str(e)}")
    schema_updater = None
    connector = None

@app.route('/')
def index():
    """Render the main page"""
    sandboxes = []
    if connector:
        try:
            sandboxes = connector.get_all_sandboxes()
        except Exception as e:
            logger.error(f"Failed to get sandboxes: {str(e)}")
    
    return render_template('index.html', sandboxes=sandboxes)

@app.route('/api/update-schema', methods=['POST'])
def update_schema():
    """
    API endpoint to update schema field
    
    Expected JSON payload:
    {
        "schema_id": "string",
        "field_path": "string",
        "data_type": "string",
        "description": "string",
        "sandboxes": ["sandbox1", "sandbox2"],
        "title": "string (optional)",
        "format": "string (optional)",
        "enum": ["value1", "value2"] (optional),
        "default": "value (optional)"
    }
    """
    if not schema_updater:
        return jsonify({
            'success': False,
            'message': 'Schema updater not initialized. Check your configuration.'
        }), 500
    
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['schema_id', 'field_path', 'data_type', 'description']
        missing_fields = [field for field in required_fields if field not in data]
        
        if missing_fields:
            return jsonify({
                'success': False,
                'message': f'Missing required fields: {", ".join(missing_fields)}'
            }), 400
        
        # Extract data
        schema_id = data['schema_id']
        field_path = data['field_path']
        data_type = data['data_type']
        description = data['description']
        sandboxes = data.get('sandboxes', None)
        
        # Build additional properties
        additional_properties = {}
        optional_fields = ['title', 'format', 'enum', 'default', 'minimum', 'maximum', 
                          'minLength', 'maxLength', 'pattern', 'items']
        
        for field in optional_fields:
            if field in data and data[field]:
                additional_properties[field] = data[field]
        
        # Update schema
        results = schema_updater.update_schema_field(
            schema_id=schema_id,
            field_path=field_path,
            data_type=data_type,
            description=description,
            sandboxes=sandboxes,
            additional_properties=additional_properties if additional_properties else None
        )
        
        # Check if all updates were successful
        all_success = all(result['success'] for result in results.values())
        
        return jsonify({
            'success': all_success,
            'message': 'Schema update completed',
            'results': results
        }), 200 if all_success else 207  # 207 Multi-Status for partial success
        
    except Exception as e:
        logger.error(f"Error updating schema: {str(e)}")
        logger.error(traceback.format_exc())
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500

@app.route('/api/get-schema/<sandbox>/<schema_id>', methods=['GET'])
def get_schema(sandbox, schema_id):
    """
    API endpoint to get schema information
    
    Args:
        sandbox (str): Sandbox name
        schema_id (str): Schema ID
    """
    if not schema_updater:
        return jsonify({
            'success': False,
            'message': 'Schema updater not initialized. Check your configuration.'
        }), 500
    
    try:
        result = schema_updater.get_schema_info(schema_id, sandbox)
        return jsonify(result), 200 if result['success'] else 404
    except Exception as e:
        logger.error(f"Error getting schema: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500

@app.route('/api/list-schemas/<sandbox>', methods=['GET'])
def list_schemas(sandbox):
    """
    API endpoint to list schemas in a sandbox
    
    Args:
        sandbox (str): Sandbox name
    """
    if not schema_updater:
        return jsonify({
            'success': False,
            'message': 'Schema updater not initialized. Check your configuration.'
        }), 500
    
    try:
        limit = request.args.get('limit', 50, type=int)
        result = schema_updater.list_schemas(sandbox, limit)
        return jsonify(result), 200 if result['success'] else 500
    except Exception as e:
        logger.error(f"Error listing schemas: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500

@app.route('/api/test-connection/<sandbox>', methods=['GET'])
def test_connection(sandbox):
    """
    API endpoint to test connection to a sandbox
    
    Args:
        sandbox (str): Sandbox name
    """
    if not connector:
        return jsonify({
            'success': False,
            'message': 'Connector not initialized. Check your configuration.'
        }), 500
    
    try:
        success = connector.test_connection(sandbox)
        return jsonify({
            'success': success,
            'message': 'Connection successful' if success else 'Connection failed'
        }), 200
    except Exception as e:
        logger.error(f"Error testing connection: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500

@app.route('/api/sandboxes', methods=['GET'])
def get_sandboxes():
    """API endpoint to get list of configured sandboxes"""
    if not connector:
        return jsonify({
            'success': False,
            'message': 'Connector not initialized. Check your configuration.'
        }), 500
    
    try:
        sandboxes = connector.get_all_sandboxes()
        return jsonify({
            'success': True,
            'sandboxes': sandboxes
        }), 200
    except Exception as e:
        logger.error(f"Error getting sandboxes: {str(e)}")
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

# Made with Bob
