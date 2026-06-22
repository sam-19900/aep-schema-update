# AEP Schema Updater

A web-based application to update schema fields across multiple Adobe Experience Platform (AEP) sandboxes using the AEPP Python library.

## Features

- 🔄 Update schema fields across multiple sandboxes simultaneously
- 🎨 User-friendly web interface
- 🔧 Support for all XDM data types (string, integer, number, boolean, array, object)
- ⚙️ Advanced field properties (format, enum, min/max values, patterns, etc.)
- 📊 Real-time update results for each sandbox
- 🔐 Secure credential management via environment variables

## Prerequisites

- Python 3.8 or higher
- Adobe Experience Platform account with API access
- Private key file for JWT authentication
- Access to AEP sandboxes

## Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd aep-schema-updater
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   
   # On macOS/Linux:
   source venv/bin/activate
   
   # On Windows:
   venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**
   
   Copy the example environment file:
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your AEP credentials:
   ```env
   AEP_ORG_ID=your_org_id@AdobeOrg
   AEP_API_KEY=your_api_key
   AEP_CLIENT_SECRET=your_client_secret
   AEP_TECH_ACCOUNT_ID=your_tech_account_id@techacct.adobe.com
   AEP_PRIVATE_KEY_PATH=path/to/private.key
   AEP_SANDBOXES=sandbox1,sandbox2,sandbox3
   ```

## Getting AEP Credentials

1. **Create a Project in Adobe Developer Console:**
   - Go to https://developer.adobe.com/console
   - Create a new project or select an existing one
   - Add "Experience Platform API" to your project

2. **Generate Service Account (JWT) Credentials:**
   - Select "Service Account (JWT)" authentication
   - Generate a key pair (download the private key)
   - Note down the credentials:
     - Organization ID
     - API Key (Client ID)
     - Client Secret
     - Technical Account ID

3. **Configure Product Profiles:**
   - Assign appropriate product profiles to your service account
   - Ensure it has permissions to read and write schemas

## Usage

### Starting the Application

1. **Run the Flask application:**
   ```bash
   python app.py
   ```

2. **Open your browser and navigate to:**
   ```
   http://localhost:5000
   ```

### Updating a Schema Field

1. **Fill in the required fields:**
   - **Schema ID**: The full schema ID or identifier
     - Example: `https://ns.adobe.com/{TENANT_ID}/schemas/{SCHEMA_ID}`
     - Or just: `{SCHEMA_ID}`
   
   - **Field Path**: The path to the field in the schema
     - Example: `properties/_tenant/fieldName`
     - Example: `properties/fieldName`
     - Use `/` or `.` as separators (will be normalized)
   
   - **Data Type**: Select from string, integer, number, boolean, array, or object
   
   - **Description**: Describe the field's purpose

2. **Optional: Configure advanced options:**
   - Field title
   - Format (e.g., date-time, email, uri)
   - Default value
   - Min/Max values (for numbers)
   - Min/Max length (for strings)
   - Pattern (regex validation)
   - Enum values (comma-separated)
   - Array item type (for array fields)

3. **Select target sandboxes:**
   - Check the sandboxes where you want to apply the update
   - By default, all configured sandboxes are selected

4. **Click "Update Schema"** to apply the changes

5. **Review results:**
   - The application will show the update status for each sandbox
   - Successful updates will be highlighted in green
   - Failed updates will be highlighted in red with error messages

## API Endpoints

The application also provides REST API endpoints:

### Update Schema Field
```http
POST /api/update-schema
Content-Type: application/json

{
  "schema_id": "schema_id_here",
  "field_path": "properties/_tenant/fieldName",
  "data_type": "string",
  "description": "Field description",
  "sandboxes": ["sandbox1", "sandbox2"],
  "title": "Field Title",
  "format": "email"
}
```

### Get Schema Information
```http
GET /api/get-schema/{sandbox}/{schema_id}
```

### List Schemas
```http
GET /api/list-schemas/{sandbox}?limit=50
```

### Test Connection
```http
GET /api/test-connection/{sandbox}
```

### Get Sandboxes
```http
GET /api/sandboxes
```

## Project Structure

```
aep-schema-updater/
├── app.py                  # Flask application
├── aep_connector.py        # AEP connection handler
├── schema_updater.py       # Schema update logic
├── requirements.txt        # Python dependencies
├── .env.example           # Example environment variables
├── .env                   # Your environment variables (not in git)
├── README.md              # This file
├── templates/
│   └── index.html         # Web UI template
└── static/
    ├── css/
    │   └── style.css      # Styles
    └── js/
        └── script.js      # Frontend JavaScript
```

## Troubleshooting

### Connection Issues

1. **Verify credentials:**
   ```bash
   # Check if .env file exists and has correct values
   cat .env
   ```

2. **Test connection from Python console:**
   ```python
   from aep_connector import AEPConnector
   connector = AEPConnector()
   connector.test_connection('your_sandbox_name')
   ```

3. **Check private key file:**
   - Ensure the path in `.env` is correct
   - Verify the file has proper permissions
   - Make sure it's the private key (not the public key)

### Schema Update Failures

1. **Verify schema ID:**
   - Use the full schema ID or just the identifier
   - Check if the schema exists in the sandbox

2. **Check field path:**
   - Ensure the path follows XDM structure
   - Use correct tenant namespace
   - Example: `properties/_tenant/fieldName`

3. **Validate data type:**
   - Ensure the data type is compatible with XDM
   - For arrays, specify the items type

### Common Errors

- **"Missing required credentials"**: Check your `.env` file
- **"Private key file not found"**: Verify the path to your private key
- **"Failed to connect to sandbox"**: Check sandbox name and permissions
- **"Schema not found"**: Verify the schema ID exists in the sandbox

## Browser Console Utilities

The application includes helper functions accessible from the browser console:

```javascript
// Test connection to a sandbox
await testConnection('sandbox_name');

// List schemas in a sandbox
await listSchemas('sandbox_name', 50);

// Get specific schema
await getSchema('sandbox_name', 'schema_id');
```

## Security Notes

- Never commit your `.env` file to version control
- Keep your private key secure
- Use environment-specific credentials
- Rotate credentials regularly
- Limit API access to necessary sandboxes only

## Dependencies

- **aepp**: Adobe Experience Platform Python SDK
- **flask**: Web framework
- **python-dotenv**: Environment variable management
- **requests**: HTTP library

## Support

For issues related to:
- **AEPP library**: https://github.com/adobe/aepp
- **Adobe Experience Platform**: Adobe Support Portal
- **This application**: Create an issue in the project repository

## License

This project is provided as-is for use with Adobe Experience Platform.

## Contributing

Contributions are welcome! Please ensure:
- Code follows PEP 8 style guidelines
- All functions have docstrings
- Changes are tested with multiple sandboxes
- README is updated for new features

## Changelog

### Version 1.0.0
- Initial release
- Support for basic schema field updates
- Web UI with advanced options
- Multi-sandbox support
- REST API endpoints