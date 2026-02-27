"""Pipeline that ingests NYC taxi trip records from a paginated REST API."""

import dlt
from dlt.sources.rest_api import rest_api_resources
from dlt.sources.rest_api.typing import RESTAPIConfig


@dlt.source
# simple source; the API is public so we don't need any credentials

def taxi_pipeline():
    """Source that fetches all pages of taxi trip data from the cloud function."""

    config: RESTAPIConfig = {
        "client": {
            "base_url": "https://us-central1-dlthub-analytics.cloudfunctions.net/data_engineering_zoomcamp_api",
            # no authentication required for this endpoint
        },
        "resources": [
            {
                # name of the dlt resource / table that will be generated
                "name": "trips",
                "endpoint": {
                    # the base endpoint returns the list directly, so the path
                    # is just an empty string
                    "path": "",
                    # the API returns a raw array of objects, so no
                    # `data_selector` is necessary (it will default to `$`).
                    "paginator": {
                        "type": "page_number",
                        # the service starts at page 1
                        "base_page": 1,
                        "page_param": "page",
                        # stop automatically when the response is an empty list
                        "stop_after_empty_page": True,
                        # no total pages field in API response
                        "total_path": None,
                    },
                },
            }
        ],
    }

    yield from rest_api_resources(config)


# create a pipeline named exactly as requested by the user
pipeline = dlt.pipeline(
    pipeline_name="taxi_pipeline",
    destination="duckdb",
    # drop sources on every run while we are developing
    refresh="drop_sources",
    progress="log",
)


if __name__ == "__main__":
    load_info = pipeline.run(taxi_pipeline())
    print(load_info)
