import json
import logging
from typing import Any, Dict, Optional

import httpx

from log_config import logger
from pipedrive.api.pipedrive_api_error import PipedriveAPIError
from pipedrive.pipedrive_config import get_settings


class BaseClient:
    """Base client for Pipedrive API interactions"""
    
    def __init__(
        self, api_token: str, company_domain: str, http_client: httpx.AsyncClient
    ):
        if not api_token:
            raise ValueError("Pipedrive API token is required.")
        if not company_domain:
            raise ValueError("Pipedrive company domain is required.")
        if not http_client:
            raise ValueError("httpx.AsyncClient is required.")

        self.api_token = api_token
        self.company_domain = company_domain
        # Store the domain for more flexible URL construction
        self.domain = f"https://{company_domain}.pipedrive.com"
        # Default to v2 for backward compatibility
        self.api_version = "v2"
        self.http_client = http_client
        logger.debug("BaseClient initialized.")
    
    def get_url(self, endpoint: str, version: Optional[str] = None) -> str:
        """
        Construct URL with proper version prefix.
        
        Args:
            endpoint: API endpoint (e.g., /deals)
            version: API version to use (v1 or v2), defaults to client's default version
            
        Returns:
            Fully qualified URL
            
        Raises:
            ValueError: If an unsupported API version is specified
        """
        version = version or self.api_version
        
        if version == "v2":
            return f"{self.domain}/api/v2{endpoint}"
        elif version == "v1":
            return f"{self.domain}/v1{endpoint}"
        else:
            raise ValueError(f"Unsupported API version: {version}")

    async def request(
        self,
        method: str,
        endpoint: str,
        query_params: Optional[Dict[str, Any]] = None,
        json_payload: Optional[Dict[str, Any]] = None,
        version: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Make a request to the Pipedrive API with version control
        
        Args:
            method: HTTP method (GET, POST, PATCH, DELETE)
            endpoint: API endpoint (e.g., /persons)
            query_params: URL query parameters
            json_payload: JSON request body
            version: API version to use (v1 or v2), defaults to client's default version
            
        Returns:
            API response data
            
        Raises:
            PipedriveAPIError: If the API request fails
            ValueError: If an unsupported API version is specified
        """
        url = self.get_url(endpoint, version)

        params_to_send = {"api_token": self.api_token}
        if query_params:
            filtered_query_params = {
                k: v for k, v in query_params.items() if v is not None
            }
            params_to_send.update(filtered_query_params)

        settings = get_settings()

        if logger.isEnabledFor(logging.DEBUG):
            logger.debug(f"BaseClient Request: {method} {url}")
            # Redact api_token from logged params
            safe_params = {k: ("[REDACTED]" if k == "api_token" else v) for k, v in params_to_send.items()}
            logger.debug(f"URL Params: {safe_params}")
            if json_payload and settings.log_requests:
                logger.debug(f"JSON Payload: {json.dumps(json_payload, indent=2)}")

        try:
            response = await self.http_client.request(
                method, url, params=params_to_send, json=json_payload
            )
            logger.debug(f"Pipedrive API Response Status: {response.status_code}")

            response.raise_for_status()

            response_data = response.json()

            if settings.log_responses and logger.isEnabledFor(logging.DEBUG):
                logger.debug(f"Pipedrive API Parsed JSON Response: {json.dumps(response_data, indent=2)}")

            if "success" in response_data and not response_data["success"]:
                error_message = response_data.get(
                    "error", "Unknown Pipedrive API error"
                )
                error_info = response_data.get("error_info", "")
                logger.warning(
                    f"Pipedrive API call not successful: {error_message}"
                )
                raise PipedriveAPIError(
                    message=error_message,
                    status_code=response.status_code,
                    error_info=error_info,
                    response_data=response_data,
                )

            return response_data

        except httpx.HTTPStatusError as e:
            error_details_from_response = None
            try:
                error_details_from_response = e.response.json()
                error_message = error_details_from_response.get("error", str(e))
                error_info = error_details_from_response.get("error_info", "")
            except json.JSONDecodeError:
                error_message = str(e)
                error_info = "Response body was not valid JSON."

            logger.error(
                f"HTTPStatusError from Pipedrive: {e.response.status_code} - {error_message}"
            )
            raise PipedriveAPIError(
                message=f"HTTP error {e.response.status_code}: {error_message}",
                status_code=e.response.status_code,
                error_info=error_info,
                response_data=error_details_from_response,
            ) from e
        except httpx.RequestError as e:
            logger.error(f"RequestError during Pipedrive call: {str(e)}")
            raise PipedriveAPIError(message=f"Request failed: {str(e)}") from e
        except PipedriveAPIError:
            raise
        except Exception as e:
            logger.exception(f"Unexpected error in BaseClient.request: {str(e)}")
            raise PipedriveAPIError(
                message="An unexpected error occurred during the API request"
            ) from e