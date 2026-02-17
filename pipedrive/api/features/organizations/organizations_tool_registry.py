from pipedrive.api.features.tool_registry import registry, FeatureMetadata

# Register the feature BEFORE importing tools (decorator needs it registered)
registry.register_feature(
    "organizations",
    FeatureMetadata(
        name="Organizations",
        description="Tools for managing organization entities in Pipedrive",
        version="1.0.0",
    )
)

# Import tools to trigger @tool("organizations") decorator registration
from pipedrive.api.features.organizations.tools.organization_create_tool import create_organization_in_pipedrive
from pipedrive.api.features.organizations.tools.organization_get_tool import get_organization_from_pipedrive
from pipedrive.api.features.organizations.tools.organization_update_tool import update_organization_in_pipedrive
from pipedrive.api.features.organizations.tools.organization_delete_tool import delete_organization_from_pipedrive
from pipedrive.api.features.organizations.tools.organization_search_tool import search_organizations_in_pipedrive
from pipedrive.api.features.organizations.tools.organization_list_tool import list_organizations_from_pipedrive
from pipedrive.api.features.organizations.tools.organization_follower_add_tool import add_follower_to_organization_in_pipedrive
from pipedrive.api.features.organizations.tools.organization_follower_delete_tool import delete_follower_from_organization_in_pipedrive