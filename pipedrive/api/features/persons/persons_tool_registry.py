from pipedrive.api.features.tool_registry import registry, FeatureMetadata

# Register the feature BEFORE importing tools (decorator needs it registered)
registry.register_feature(
    "persons",
    FeatureMetadata(
        name="Persons",
        description="Tools for managing person entities in Pipedrive",
        version="1.0.0",
    )
)

# Import tools to trigger @tool("persons") decorator registration
from pipedrive.api.features.persons.tools.person_create_tool import create_person_in_pipedrive
from pipedrive.api.features.persons.tools.person_get_tool import get_person_from_pipedrive
from pipedrive.api.features.persons.tools.person_update_tool import update_person_in_pipedrive
from pipedrive.api.features.persons.tools.person_delete_tool import delete_person_from_pipedrive
from pipedrive.api.features.persons.tools.person_search_tool import search_persons_in_pipedrive