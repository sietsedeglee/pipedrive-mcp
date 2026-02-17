from pipedrive.api.features.tool_registry import registry, FeatureMetadata

# Register the feature
registry.register_feature(
    "item_search",
    FeatureMetadata(
        name="Item Search",
        description="Tools for searching across different item types in Pipedrive",
        version="1.0.0",
    )
)

# Import tools to trigger decorator registration
from pipedrive.api.features.item_search.tools.item_search_tool import search_items_in_pipedrive
from pipedrive.api.features.item_search.tools.item_field_search_tool import search_item_field_in_pipedrive