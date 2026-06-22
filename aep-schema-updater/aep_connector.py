"""
AEP Connector Module
Handles connection and authentication with Adobe Experience Platform
"""
import os
import aepp
from aepp import schema
from dotenv import load_dotenv
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AEPConnector:
    """Class to manage AEP connections and operations"""
    
    def __init__(self):
        """Initialize AEP connector with credentials from environment"""
        load_dotenv()
        
        self.org_id = os.getenv('AEP_ORG_ID')
        self.api_key = os.getenv('AEP_API_KEY')
        self.client_secret = os.getenv('AEP_CLIENT_SECRET')
        self.tech_account_id = os.getenv('AEP_TECH_ACCOUNT_ID')
        self.private_key_path = os.getenv('AEP_PRIVATE_KEY_PATH')
        self.sandboxes = os.getenv('AEP_SANDBOXES', '').split(',')
        
        self._validate_credentials()
        self._configure_aepp()
        
    def _validate_credentials(self):
        """Validate that all required credentials are present"""
        required_fields = {
            'AEP_ORG_ID': self.org_id,
            'AEP_API_KEY': self.api_key,
            'AEP_CLIENT_SECRET': self.client_secret,
            'AEP_TECH_ACCOUNT_ID': self.tech_account_id,
            'AEP_PRIVATE_KEY_PATH': self.private_key_path
        }
        
        missing = [key for key, value in required_fields.items() if not value]
        if missing:
            raise ValueError(f"Missing required credentials: {', '.join(missing)}")
        
        if not os.path.exists(self.private_key_path):
            raise FileNotFoundError(f"Private key file not found: {self.private_key_path}")
    
    def _configure_aepp(self):
        """Configure AEPP library with credentials"""
        config = {
            "org_id": self.org_id,
            "api_key": self.api_key,
            "tech_id": self.tech_account_id,
            "secret": self.client_secret,
            "pathToKey": self.private_key_path,
        }
        
        aepp.importConfigFile(config_object=config)
        logger.info("AEPP configured successfully")
    
    def get_schema_instance(self, sandbox_name):
        """
        Get a Schema instance for a specific sandbox
        
        Args:
            sandbox_name (str): Name of the sandbox
            
        Returns:
            aepp.schema.Schema: Schema instance for the sandbox
        """
        try:
            schema_instance = schema.Schema(sandbox=sandbox_name)
            logger.info(f"Connected to sandbox: {sandbox_name}")
            return schema_instance
        except Exception as e:
            logger.error(f"Failed to connect to sandbox {sandbox_name}: {str(e)}")
            raise
    
    def get_all_sandboxes(self):
        """
        Get list of configured sandboxes
        
        Returns:
            list: List of sandbox names
        """
        return [s.strip() for s in self.sandboxes if s.strip()]
    
    def test_connection(self, sandbox_name):
        """
        Test connection to a sandbox
        
        Args:
            sandbox_name (str): Name of the sandbox to test
            
        Returns:
            bool: True if connection successful, False otherwise
        """
        try:
            schema_instance = self.get_schema_instance(sandbox_name)
            # Try to get schemas to verify connection
            schema_instance.getSchemas(limit=1)
            logger.info(f"Connection test successful for sandbox: {sandbox_name}")
            return True
        except Exception as e:
            logger.error(f"Connection test failed for sandbox {sandbox_name}: {str(e)}")
            return False

# Made with Bob
